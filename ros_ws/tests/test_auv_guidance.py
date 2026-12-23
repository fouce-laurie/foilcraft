import math
import random
from navigation.auv_guidance import bounded_turn_path, track_bounded_path, passed_approach


def test_dubins_endpoints_and_curvature_for_all_quadrants():
    rng = random.Random(26)
    for _ in range(40):
        start = [rng.uniform(-100, 100), rng.uniform(-100, 100), 1.]
        end = [rng.uniform(-100, 100), rng.uniform(-100, 100), 3.]
        heading = rng.uniform(-math.pi, math.pi)
        final = rng.uniform(-math.pi, math.pi)
        path = bounded_turn_path(start, heading, end, radius=100., end_heading=final)
        assert math.dist(path[-1][:3], end) < 1e-6
        assert abs(math.remainder(path[-1][3]-final, 2*math.pi)) < 1e-8
        for a, b in zip(path, path[1:]):
            ds = b[4]-a[4]
            if ds > 1e-9:
                assert abs(b[3]-a[3])/ds <= .01000001


def test_short_sideways_target_gets_an_approach_instead_of_point_pursuit():
    path = bounded_turn_path([0., 0., 1.], 0., [0., 25., 2.])
    assert path[1][0] > 0.
    assert path[-1][:3] == (0., 25., 2.)
    assert path[-1][4] > 25.
    cursor, result = track_bounded_path(path, 0, [0., 0., 1.])
    assert cursor < 3
    assert abs(result['course']) < math.radians(6.)


def test_ordered_tracker_cannot_skip_a_loop_at_its_endpoint():
    path = bounded_turn_path([0., 0., 1.], 0., [0., 0., 4.],radius=100.)
    assert path[-1][4] > 600.
    cursor, result = track_bounded_path(path, 0, [0., 0., 1.])
    assert cursor < 3
    assert 1. < result['down'] < 2.
    # A planar request retains an exact straight approach.
    straight = bounded_turn_path([0., 0., 1.], 0., [25., 0., 1.])
    assert abs(straight[-1][4]-25.) < 1e-8


def test_missing_endpoint_triggers_new_approach_without_accepting_arrival():
    path=bounded_turn_path([0.,0.,1.],0.,[25.,0.,1.])
    # Horizontal crossing alone cannot complete a waypoint at a wrong depth.
    assert passed_approach(path,len(path)-1,[27.,0.,5.],[25.,0.,1.],1.)
    assert passed_approach([],0,[27.,0.,5.],[25.,0.,1.],1.,[0.,0.,1.])
    assert not passed_approach(path,0,[27.,0.,5.],[25.,0.,1.],1.)
    assert not passed_approach(path,len(path)-1,[25.5,0.,1.],[25.,0.,1.],1.)


def test_shallow_goal_keeps_bends_wet_then_ascends_along_terminal_straight():
    path=bounded_turn_path([0.,0.,1.],0.,[0.,25.,.3])
    assert path[-1][:3]==(0.,25.,.3)
    for a,b in zip(path,path[1:]):
        if abs(b[3]-a[3])>1e-8:
            assert min(a[2],b[2])>=.8
    ascent=next(i for i,p in enumerate(path) if p[2]<.8)
    assert path[-1][4]-path[ascent-1][4]>=19.
    cursor,result=track_bounded_path(path,ascent-4,path[ascent-4][:3])
    assert cursor<ascent and result['down']>=.8


def test_foil_recovery_finishes_on_a_settled_straight_approach():
    from navigation.foil_guidance import foil_approach_path
    path=foil_approach_path([270.,-300.,-.72],-2.,[200.,-250.,1.],radius=200.)
    assert path[-1][:3] == (200.,-250.,1.)
    count=math.ceil(min(200.,.35*math.hypot(70.,50.)))
    assert path[-1][4]-path[-count-1][4] >= .35*math.hypot(70.,50.)-1e-8
    assert all(abs(p[3]-path[-1][3])<1e-9 for p in path[-count-1:])
    for a,b in zip(path,path[1:]):
        assert abs(b[3]-a[3])/(b[4]-a[4]) <= .0050001


def test_foil_route_tangent_splits_a_reversing_bend_before_arrival():
    from navigation.foil_guidance import foil_approach_path
    path=foil_approach_path([600.,0.,-.72],0.,[1100.,250.,1.],
                            radius=200.,straight=100.,end_heading=0.)
    assert path[-1][:3] == (1100.,250.,1.)
    assert abs(path[-1][3]) < 1e-9
    assert path[-1][4] < 2.*math.hypot(500.,250.)
    assert all(abs(p[3])<1e-9 for p in path[-101:])


def test_foil_curved_los_tracks_the_tangent_without_chord_cutting_bias():
    from navigation.foil_guidance import foil_approach_path,track_foil_path
    path=foil_approach_path([0.,0.,1.],0.,[300.,200.,1.],radius=200.,straight=100.)
    for index in range(10,len(path)-110,17):
        point=path[index]
        cursor,reference=track_foil_path(path,index,point[:3],60.)
        assert abs(math.remainder(reference['course']-point[3],2*math.pi))<1e-9
        normal=(-math.sin(point[3]),math.cos(point[3]))
        right=[point[0]+4*normal[0],point[1]+4*normal[1],1.]
        _,offset=track_foil_path(path,index,right,60.)
        assert math.remainder(offset['course']-point[3],2*math.pi)<0.


def test_bounded_tracker_can_remain_at_the_final_sample_without_crashing():
    path=bounded_turn_path([0.,0.,1.],0.,[25.,0.,1.])
    for position in ([25.,0.,1.],[25.,4.,1.],[26.,4.,1.]):
        cursor,reference=track_bounded_path(path,len(path)-1,position)
        assert cursor==len(path)-1
        assert math.isfinite(reference['course'])


def test_short_forward_foil_leg_does_not_require_an_unnecessary_full_circle():
    from navigation.foil_guidance import foil_approach_path
    path=foil_approach_path([150.,0.,1.],0.,[300.,40.,1.],radius=200.,straight=100.)
    assert path[-1][4]<2.*math.hypot(150.,40.)


def test_foil_short_s_bend_chooses_a_reachable_arrival_instead_of_a_full_circle():
    from navigation.foil_guidance import foil_approach_path
    start=[148.388,1.834,1.]
    heading=math.radians(6.3)
    end=[400.,125.,1.]
    next_end=[800.,0.,1.]
    bisector=.5*(math.atan2(125.,250.)+math.atan2(-125.,400.))
    forced=foil_approach_path(start,heading,end,straight=100.,end_heading=bisector)
    path=foil_approach_path(start,heading,end,straight=100.,next_end=next_end)
    onward=foil_approach_path(path[-1][:3],path[-1][3],next_end,straight=100.)
    assert forced[-1][4]>1500.  # Native regression's previously published loop.
    assert path[-1][4]<300.
    assert path[-1][4]+onward[-1][4]<800.
    assert path[-1][:3]==tuple(end)
    assert all(abs(p[3]-path[-1][3])<1e-9 for p in path[-90:])
    # Do not trade a tiny distance saving for an extra opposing bend before
    # the waypoint. The flying sway/yaw mode cannot reverse instantaneously.
    assert all(b[3]>=a[3]-1e-9 for a,b in zip(path,path[1:]))
    for a,b in zip(path,path[1:]):
        if b[4]>a[4]:assert abs(b[3]-a[3])/(b[4]-a[4])<=.0050001


def test_foil_two_leg_search_preserves_an_explicit_heading_and_rejects_bad_geometry():
    import pytest
    from navigation.foil_guidance import foil_approach_path
    path=foil_approach_path([0.,0.,1.],0.,[500.,250.,1.],straight=100.,
                            end_heading=0.,next_end=[1000.,0.,1.])
    assert abs(math.remainder(path[-1][3],2*math.pi))<1e-8
    for kwargs in ({'radius':0.},{'straight':-1.},{'end_heading':math.nan},
                   {'next_end':[math.inf,0.,1.]}):
        with pytest.raises(ValueError):
            foil_approach_path([0.,0.,1.],0.,[500.,250.,1.],**kwargs)


def test_foil_terminal_straight_tightens_correction_before_a_small_waypoint():
    from navigation.foil_guidance import foil_approach_path,track_foil_path
    path=foil_approach_path([0.,0.,1.],0.,[300.,0.,1.],straight=100.)
    # The same lateral offset must produce a stronger correction near the
    # endpoint, rather than remaining parallel just outside its 3 m sphere.
    far=next(i for i,p in enumerate(path) if p[0]>=150.)
    near=next(i for i,p in enumerate(path) if p[0]>=285.)
    _,early=track_foil_path(path,far,[150.,3.,1.],60.)
    _,late=track_foil_path(path,near,[285.,3.,1.],60.)
    assert abs(late['course'])>3.*abs(early['course'])
    assert late['course']<0.
    _,end=track_foil_path(path,len(path)-1,[300.,0.,1.],60.)
    assert end['course']==0.


def test_foil_terminal_los_brakes_lateral_closing_motion_before_crossing():
    from navigation.foil_guidance import foil_approach_path,track_foil_path
    path=foil_approach_path([0.,0.,1.],0.,[300.,0.,1.],straight=100.)
    index=next(i for i,p in enumerate(path) if p[0]>=280.)
    position=[280.,-3.,1.]
    _,position_only=track_foil_path(path,index,position,60.)
    _,damped=track_foil_path(path,index,position,60.,velocity=[10.,2.])
    assert position_only['course']>0.
    assert damped['course']<0.  # Already closing too fast; brake before xte=0.
    _,settled=track_foil_path(path,index,[280.,0.,1.],60.,velocity=[10.,0.])
    assert settled['course']==0.
