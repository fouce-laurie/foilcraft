from types import SimpleNamespace as N
import math
from v14_native_bridge.contracts import CommandBank
from ground_station_web.simulation import SimulationClient
import pytest


def header(stamp=1.,frame='base_link'):
    return N(frame_id=frame,stamp=N(sec=int(stamp),nanosec=int((stamp%1)*1e9)))


def actuator(**overrides):
    values=dict(header=header(),enabled=True,propeller_rpm=2000.,fixed_propeller_rpm=1000.,front_fold_deg=30.,rear_fold_deg=30.,foil_deg=[4.,6.,2.,100.],rudder_deg=2.,front_tank_m=.5,rear_tank_m=.05,glide_deploy=1.,glide_rudder_deg=3.)
    values.update(overrides);return N(**values)


def data():
    p={'geom':{'main_wing_installation_deg':[4.]*4},'main_wings':{'flap':{'limit_deg':[20.]*4}},'piston':{'stroke_max_m':.2}}
    packet={'time':0.,'command':{'fold_front_deg':0.,'fold_rear_deg':0.,'piston_front_m':0.,'piston_rear_m':0.}}
    return packet,p


def test_interface_offsets_limits_and_connected_volume():
    bank=CommandBank();bank.receive_actuator(actuator(),1.)
    bank.receive_ballast(N(header=header(),enabled=True,drain_fraction=[.4,.7],inlet_open=[False,False]),1.)
    command=bank.request(*data())['command']
    assert command['main_flap_deg']==[0.,2.,-2.,20.]
    assert command['piston_front_m']==.2
    assert command['pump_front']==.4 and command['pump_rear']==.7
    assert 'glide_deploy' not in command
    assert bank.status()['independent_inlet_valves'] is False


def test_stale_and_invalid_commands_stop_propulsion():
    bank=CommandBank();bank.receive_actuator(actuator(),1.)
    packet,p=data();packet['time']=1.
    assert bank.request(packet,p)['command']['folding_prop_rpm']==0.
    bank.receive_actuator(actuator(header=header(frame='world_ned')),1.)
    assert not bank.status()['command_fresh']
    bank.receive_actuator(actuator(propeller_rpm=math.nan),1.)
    assert bank.request(*data())['command']['folding_prop_rpm']==0.


def test_manual_ownership_and_emergency_are_exclusive():
    bank=CommandBank();bank.receive_actuator(actuator(),1.);bank.set_owner('manual')
    assert bank.request(*data()) is None
    bank.receive_safety(N(header=header(),emergency_stop=True),1.)
    assert bank.request(*data())['command']['folding_prop_rpm']==0.
    bank.receive_safety(N(header=header(),emergency_stop=False),1.)
    assert bank.request(*data()) is None
    bank.set_owner('ros')
    assert bank.request(*data())['command']['folding_prop_rpm']==0.


def test_manual_to_ros_takeover_preserves_fresh_trim_command():
    bank=CommandBank();bank.set_owner('manual')
    bank.receive_actuator(actuator(foil_deg=[-3.,-3.,0.,0.]),1.)
    assert bank.request(*data()) is None
    bank.set_owner('ros')
    applied=bank.request(*data())['command']
    assert applied['folding_prop_rpm']==2000.
    assert applied['main_flap_deg']==[-7.,-7.,-4.,-4.]


def test_mount_command_requires_live_actuator_authority_and_holds_on_loss():
    bank=CommandBank();bank.receive_actuator(actuator(prop_pair_lowered=True),1.)
    assert bank.request(*data())['prop_pair_lowered'] is True
    bank.receive_actuator(actuator(enabled=False,prop_pair_lowered=False),1.)
    assert 'prop_pair_lowered' not in bank.request(*data())
    bank.receive_actuator(actuator(prop_pair_lowered=False),1.)
    assert bank.request(*data())['prop_pair_lowered'] is False
    bank.receive_safety(N(header=header(),emergency_stop=True),1.)
    assert 'prop_pair_lowered' not in bank.request(*data())


def test_paired_pod_travel_matches_controller_and_is_independent_of_motor_gap():
    import importlib.util
    from pathlib import Path
    from auv14.propulsion_mount import update_mount
    path=Path(__file__).resolve().parents[1]/'native/auv_model_v14/stonefish_v14/prop_pair.py'
    spec=importlib.util.spec_from_file_location('verification_prop_pair',path)
    model=importlib.util.module_from_spec(spec);spec.loader.exec_module(model)
    p={'geom':{'prop':{'offset_rear_tip_b':[.1,.2,.3]}},
       'fixed_prop':{'offset_from_folding_b':[0.,0.,-.25]}}
    actual,position=model.set_lowered(p,None,True)
    update_mount(p,True)
    assert position['shift_b']==[0.,0.,.18]
    assert actual['geom']['prop']['offset_rear_tip_b']==p['geom']['prop']['offset_rear_tip_b']
    actual,position=model.set_lowered(actual,position,False)
    update_mount(p,False)
    assert actual['geom']['prop']['offset_rear_tip_b']==p['geom']['prop']['offset_rear_tip_b']


def test_proxy_limits_backend_and_actions():
    for url in ('https://127.0.0.1:8140','http://example.com','http://user@127.0.0.1','http://127.0.0.1/path'):
        with pytest.raises(ValueError):SimulationClient(url)
    client=SimulationClient('http://127.0.0.1:8140')
    with pytest.raises(ValueError):client.action({'action':'advance'})
    with pytest.raises(ValueError):client.action({'action':'command','dt':.5})
    with pytest.raises(ValueError):client.action({'action':'initial','state':[0]*11+[math.nan]})


def test_v11_power_gates_and_emergency_priority():
    bank = CommandBank()
    packet, params = data()
    packet['command'].update(main_flap_deg=[1., 1., 1., 1.], rudder_deg=3.)
    bank.receive_actuator(actuator(), 1.)
    bank.power[2:] = [False, True, True, False, False, True]
    cmd = bank.request(packet, params)['command']
    assert (cmd['fold_front_deg'], cmd['fold_rear_deg']) == (0., 30.)
    assert cmd['main_flap_deg'] == [0., 2., 1., 1.]
    assert cmd['rudder_deg'] == 3.
    assert (cmd['folding_prop_rpm'], cmd['fixed_prop_rpm']) == (0., 1000.)
    bank.power[6] = True
    assert bank.request(packet, params)['command']['folding_prop_rpm'] == 2000.
    bank.receive_safety(N(header=header(), emergency_stop=True), 1.)
    cmd = bank.request(packet, params)['command']
    assert cmd['folding_prop_rpm'] == cmd['fixed_prop_rpm'] == 0.
