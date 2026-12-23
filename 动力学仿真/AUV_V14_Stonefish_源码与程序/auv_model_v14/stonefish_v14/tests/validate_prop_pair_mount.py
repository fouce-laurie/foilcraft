"""Check the installed switch through the actual local service; restore its session."""
from pathlib import Path
import json
import time
import urllib.request
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
URL = 'http://127.0.0.1:8140'


def get(path):
    return json.load(urllib.request.urlopen(URL + path, timeout=5))


def call(action, **values):
    revision = get('/api/state')['revision']
    req = urllib.request.Request(URL + '/api/action',
        data=json.dumps(dict(action=action, **values)).encode(),
        headers={'Content-Type': 'application/json'})
    json.load(urllib.request.urlopen(req, timeout=5))
    for _ in range(300):
        packet = get('/api/state')
        if packet.get('error'):
            raise AssertionError(packet['error'])
        if packet['revision'] > revision:
            return packet
        time.sleep(.05)
    raise TimeoutError(action)


def restore(session):
    return call('restore', **{k: v for k, v in session.items() if k != 'schema'})


def main():
    saved = get('/api/session')
    report = {}
    try:
        off = call('prop_pair_lower_off')
        baseline = get('/api/session')
        original = off['diagnostics']['geometry']
        epoch, history_count = off['history_epoch'], off['history_count']
        on = call('prop_pair_lower_on')
        actual = on['diagnostics']['geometry']
        shift = np.array([0., 0., .18])
        for key in ('r_prop', 'r_fixed_prop'):
            assert np.max(np.abs(np.array(actual[key])-original[key]-shift)) < 1e-12
        assert np.max(np.abs(np.array(actual['r_fixed_prop'])-original['r_prop'])) < 1e-12
        assert on['state'] == off['state'] and on['time'] == off['time']
        assert on['command'] == off['command'] and on['initial'] == off['initial']
        assert on['history_epoch'] == epoch and on['history_count'] == history_count
        assert get('/api/session')['history'] == baseline['history']
        assert get('/api/ui/state')['prop_pair_mount']['enabled']
        report['translation_m'] = shift.tolist()
        report['switch_preserves_state_time_command_initial_and_history'] = True
        again = call('prop_pair_lower_on')
        assert again['diagnostics']['geometry'] == actual
        lowered = get('/api/session')
        reverted = call('prop_pair_lower_off')
        assert reverted['diagnostics']['geometry'] == original
        roundtrip = restore(lowered)
        assert roundtrip['prop_pair_mount']['enabled']
        assert roundtrip['diagnostics']['geometry'] == actual
        final_off = call('prop_pair_lower_off')
        assert final_off['diagnostics']['geometry'] == original
        assert get('/api/session')['parameters']['geom']['prop']['offset_rear_tip_b'] == baseline['parameters']['geom']['prop']['offset_rear_tip_b']
        report['repeated_on_and_session_roundtrip_exact'] = True
        assert get('/api/session')['parameters']['geom']['main_wing_installation_deg'] == [4.]*4
        assert abs(np.rad2deg(get('/api/session')['parameters']['fold']['delta_max'])-50) < 1e-12
        report['installation_deg'] = [4.]*4
        report['maximum_fold_deg'] = 50
        report['native_rhs_enabled'] = final_off['native_rhs']
        report['surface_quadrature_enabled'] = final_off['surface_quadrature']['enabled']
        assert report['native_rhs_enabled'] and report['surface_quadrature_enabled']
        # Exercise the integration path with the changed installation, then
        # return all user state and history to the saved values.
        call('prop_pair_lower_on')
        step = call('step')
        assert np.isfinite(step['state']).all() and step['native_rhs']
        report['native_step_with_lowered_pair_passed'] = True
    finally:
        restore(saved)
        assert get('/api/session') == saved
    report['user_session_restored_exactly'] = True
    report['passed'] = True
    (ROOT / 'results/prop_pair_service_validation.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
