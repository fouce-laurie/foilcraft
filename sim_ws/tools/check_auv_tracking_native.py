#!/usr/bin/env python3
"""Offline AUV tracking check against the unchanged original generated V14 RHS.

This checks controller/servo delay/RK4 and exact 3-D waypoint acceptance only.
It does not validate ROS navigation, mode authority, or natural transitions.
"""
import argparse
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from auv14.providers import load_model_parameters
from auv14.drainage import configure, apply_feedback
from auv14.dynamics import state_transition
from auv14.v14_native import runtime
from control.feedback_control import FeedbackControl
from navigation.auv_guidance import bounded_turn_path, track_bounded_path, passed_approach
from navigation.los_guidance import calculate_los, terminal_loiter_course

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--route', type=Path, required=True)
    parser.add_argument('--duration', type=float, default=600.)
    parser.add_argument('--initial-depth', type=float, default=1.)
    parser.add_argument('--current', type=float, nargs=3, default=[0., 0., 0.])
    parser.add_argument('--turn-radius', type=float, default=60.)
    parser.add_argument('--speed', type=float, default=1.5)
    parser.add_argument('--terminal-loiter-duration',type=float,default=0.)
    parser.add_argument('--flow-recovery',action=argparse.BooleanOptionalAction,default=True)
    parser.add_argument('--impulse-time', type=float, default=12.)
    parser.add_argument('--impulse-scale', type=float, default=0.)
    args = parser.parse_args()
    if not all(math.isfinite(v) for v in [args.duration,args.initial_depth,args.impulse_time,args.impulse_scale,args.turn_radius,args.speed,args.terminal_loiter_duration,*args.current]) or min(args.duration,args.turn_radius,args.speed)<=0 or args.impulse_scale<0 or args.terminal_loiter_duration<0:
        raise ValueError('Invalid diagnostic settings')
    route = json.loads(args.route.read_text())
    if not route or any(w.get('required_mode')!='AUV' or w['acceptance_radius_m']<=0 or
        not all(math.isfinite(w[k]) for k in ('north_m','east_m','down_m','acceptance_radius_m')) for w in route):
        raise ValueError('Expected finite AUV waypoints with positive acceptance radii')
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sources = [ROOT/'ros_ws/src/control/control'/n for n in
               ('feedback_control.py','auv_lateral.py')]
    sources += [ROOT/'ros_ws/src/navigation/navigation'/n for n in ('auv_guidance.py','los_guidance.py')]
    sources += [ROOT/'ros_ws/src/auv14_model/auv14'/n for n in
                ('v14_allocation.py','v14_native.py','geometry.py','propulsion_mount.py')]
    sources += [Path(__file__).resolve()]
    (out/'source_manifest.json').write_text(json.dumps({str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sources},indent=2))
    for f in sources:(out/f.name).write_bytes(f.read_bytes())
    (out/'arguments.json').write_text(json.dumps(vars(args),default=str,indent=2))
    (out/'route.json').write_text(json.dumps(route,indent=2))
    p = load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True)
    _, packed, layout = runtime()
    offset, count = layout['flood.capacity_m3']
    capacity = float(packed[offset])
    p['native_v14'].update(control_phase='S2',surface_rate_deg_s=90.,
        measured_fold_deg=[0.,0.], measured_fold_rates_rad_s=[0.,0.],
        measured_fold_accelerations_rad_s2=[0.,0.],dvl_current_valid=True)
    p['env']['current_n'] = list(args.current)  # Ideal underwater DVL in this offline check.
    p['native_v14']['auv_flow_recovery_enable']=args.flow_recovery
    plant = deepcopy(p)
    control = FeedbackControl(p)
    x = np.zeros(14); x[2] = args.initial_depth; x[12] = capacity
    dt, step = .04, .005
    actual = dict(rpm=0.,foils=[4.]*4,rudder=0.)
    queued = deepcopy(actual)
    index, start, path, cursor = 0, x[:3].tolist(), None, 0
    records, reached = [], []
    outcome, impulsed = 'duration_reached', False
    terminal,terminal_since,terminal_center=False,None,None
    terminal_radius=max(args.turn_radius,args.speed/math.radians(1.5))

    def rhs(y):
        apply_feedback(plant,[max(0.,y[12])/2]*2,[0.,0.])
        plant['native_v14']['air_content_m3'] = max(0.,y[13])
        plant['takeoff']['main_foil_total_incidence_deg'] = list(actual['foils'])
        plant['fixed_prop']['rpm'] = actual['rpm']
        u = np.zeros(12); u[2:4] = [actual['rpm'],actual['rudder']];u[10:] = .04
        derivative, diag = state_transition(y[:12],u,dt,plant,None,True)
        return np.r_[derivative,diag['water_air_derivative']]

    with (out/'telemetry.jsonl').open('w') as stream:
        for i in range(round(args.duration/dt)):
            t = i*dt
            if args.impulse_scale and not impulsed and t>=args.impulse_time:
                x[6:12] += args.impulse_scale*np.r_[0.,.25,.15,np.deg2rad([2.,2.,3.])]
                impulsed = True
            end = [route[index][k] for k in ('north_m','east_m','down_m')]
            if not terminal and math.dist(x[:3],end)<=route[index]['acceptance_radius_m']:
                reached.append(dict(index=index,time_s=t,position=x[:3].tolist(),distance_m=math.dist(x[:3],end)))
                print('REACHED',index,t,flush=True)
                index += 1
                if index==len(route):
                    if not args.terminal_loiter_duration:outcome='waypoints_finished';break
                    index-=1;terminal=True;terminal_since=t
                    terminal_center=[x[0]-terminal_radius*math.sin(x[5]),x[1]+terminal_radius*math.cos(x[5])]
                start, path, cursor = end, None, 0
                end = [route[index][k] for k in ('north_m','east_m','down_m')]
            if terminal:
                if t-terminal_since>=args.terminal_loiter_duration:
                    outcome='terminal_orbit_complete';break
                guidance=dict(course=terminal_loiter_course(x[:2],terminal_center,
                    terminal_radius,args.speed,x[5]),down=end[2],
                    cross_track=math.dist(x[:2],terminal_center)-terminal_radius)
            else:
                next_end = ([route[index+1][k] for k in ('north_m','east_m','down_m')] if index+1<len(route) else None)
                guidance = calculate_los(start,end,x[:3],28.,args.speed,1.,route[index]['acceptance_radius_m'],x[5],False,next_end)
                if path is not None and passed_approach(path,cursor,x[:3],end,route[index]['acceptance_radius_m'],start):
                    path=None
                if path is None:
                    bearing=math.atan2(end[1]-x[1],end[0]-x[0])
                    direct=(abs(math.remainder(bearing-x[5],2*math.pi))<=math.radians(30.) and math.dist(x[:2],end[:2])>1.)
                    path=[] if direct else bounded_turn_path(x[:3],x[5],end,args.turn_radius)
                if path:
                    cursor, reference = track_bounded_path(path,cursor,x[:3])
                    guidance.update(reference)
            apply_feedback(control.parameters,[x[12]/2]*2,[0.,0.])
            feedback=SimpleNamespace(front_fold_deg=0.,rear_fold_deg=0.,
                fixed_propeller_rpm=actual['rpm'],propeller_rpm=actual['rpm'],
                rudder_deg=actual['rudder'],glide_deploy=0.,glide_rudder_deg=0.,
                foil_deg=actual['foils'],front_tank_m=.04,rear_tank_m=.04)
            rpm, foils, rudder, diag=control.compute(x[:12],feedback,args.speed,guidance['down'],guidance['course'],dt)
            requested=dict(rpm=rpm,foils=foils,rudder=rudder)
            for key in ('foils','rudder'):
                v=np.asarray(actual[key]);a=v+np.clip(np.asarray(queued[key])-v,-90.*dt,90.*dt)
                actual[key]=a.tolist() if a.ndim else float(a)
            actual['rpm']=queued['rpm'];queued=requested
            for _ in range(round(dt/step)):
                k1=rhs(x);k2=rhs(x+step*k1/2);k3=rhs(x+step*k2/2);k4=rhs(x+step*k3)
                x+=step*(k1+2*k2+2*k3+k4)/6;x[12:]=np.maximum(x[12:],0.)
            row=dict(time=t+dt,state=x.tolist(),command=deepcopy(actual),waypoint_index=index,terminal_orbit=terminal,cross_track_m=guidance['cross_track'])
            stream.write(json.dumps(row)+'\n');records.append(row)
            if i%500==0:print(json.dumps(dict(time_s=t+dt,position=x[:3].tolist(),yaw_deg=math.degrees(x[5]))),flush=True)
            if max(abs(x[3:5]))>math.radians(25.) or not -2.5<x[2]<8.:
                outcome='diagnostic_guard';break
    summary=dict(scope=__doc__,outcome=outcome,reached=reached,time_s=records[-1]['time'],
        max_cross_track_m=max(abs(v['cross_track_m']) for v in records),
        terminal_center_m=terminal_center,terminal_radius_m=terminal_radius,
        max_terminal_radius_error_m=max([abs(v['cross_track_m']) for v in records if v.get('terminal_orbit')],default=None),
        max_roll_deg=max(abs(math.degrees(v['state'][3])) for v in records),
        max_pitch_deg=max(abs(math.degrees(v['state'][4])) for v in records),
        depth_range_m=[min(v['state'][2] for v in records),max(v['state'][2] for v in records)],last_state=x.tolist())
    (out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
