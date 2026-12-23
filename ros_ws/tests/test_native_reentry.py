"""Recovery authority, sequencing and ballast gates (no simulator truth)."""
import math
from pathlib import Path
import sys
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src/control'))
from control.recovery_control import NativeReentry


def sample(depth=-.7, speed=10., water=.01, folds=(50., 50.), now=0., identity='first', controller=None):
    x = np.zeros(12)
    x[2], x[6] = depth, speed
    return (controller or NativeReentry()).update(identity, x, folds, [.2, .2], now, 1., water)


def test_measured_ballast_reduces_speed_before_full_flood_then_low_speed_folds():
    c = NativeReentry()
    assert sample(controller=c)['phase'] == 'attitude'
    assert sample(now=1., controller=c)['phase'] == 'descent'
    previous=10.
    for i in range(2,100):
        plan=sample(depth=1.,water=.8,now=i*.2,controller=c)
        assert plan['phase']=='flood'
        assert 0 <= previous-plan['speed_mps'] <= .05+1e-12
        assert plan['fold_deg']==50. and plan['paired_thrust']
        previous=plan['speed_mps']
    assert 6.6<previous<6.8
    for i in range(100,210):
        plan=sample(depth=1.,water=.995,now=i*.2,controller=c)
        assert plan['phase']=='slow' and plan['fold_deg']==50.
    assert plan['speed_mps']==1.5
    plan=sample(depth=1.,speed=2.,water=.995,now=43.,controller=c)
    assert plan['phase']=='folding' and 49.<plan['fold_deg']<50.
    assert not plan['glide'] and plan['depth_via_pitch']


def test_early_abort_does_not_accelerate_or_unfold():
    plan = sample(depth=.82, speed=1.3, water=1., folds=(0., 0.))
    assert plan['phase'] == 'folding'
    assert plan['speed_mps'] == 1.5 and plan['down_m'] == 1.
    assert plan['fold_deg'] == 0. and not plan['glide']


def test_shallow_settled_reentry_builds_immersion_before_descent():
    c = NativeReentry()
    x = np.zeros(12)
    x[2], x[6] = -.78, 10.
    def update(depths, now):
        return c.update('shallow', x, [50., 50.], depths, now, 1., .01)
    shallow = update([.14, .20], 0.)
    assert shallow['phase'] == 'attitude'
    assert shallow['down_m'] == pytest.approx(x[2] + .04)
    assert update([0., .2], 1.)['down_m'] == pytest.approx(x[2] + .05)
    assert update([.16, .2], 2.)['phase'] == 'attitude'
    # The original one-second dwell still applies after gaining immersion.
    assert update([.16, .2], 2.9)['phase'] == 'attitude'
    assert update([.18, .2], 3.01)['phase'] == 'descent'
    assert sample(controller=NativeReentry())['down_m'] == -.7


def test_new_identity_and_clock_rollback_discard_latched_phase():
    c = NativeReentry()
    sample(depth=1., water=1., now=10., controller=c)
    assert c.phase == 'slow'
    assert sample(identity='second', now=11., controller=c)['phase'] == 'attitude'
    sample(now=12., identity='second', controller=c)
    assert c.phase == 'descent'
    assert sample(now=1., identity='second', controller=c)['phase'] == 'attitude'


@pytest.mark.parametrize('water', [float('nan'), -.01, 1.01])
def test_bad_ballast_is_rejected(water):
    with pytest.raises(ValueError):sample(water=water)


def test_waterline_depth_jump_cannot_step_pitch_reference():
    c=NativeReentry(pitch_rate_deg_s=.3)
    initial=sample(depth=-.1,now=0.,controller=c)
    following=sample(depth=.4,now=.02,controller=c)
    assert abs(following['pitch_rad']-initial['pitch_rad'])<=math.radians(.3)*.02+1e-12
    assert abs(following['pitch_reference_rate_rad_s'])<=math.radians(.3)+1e-12
    # A different authority starts from its own measured attitude and cannot
    # reuse the negative pitch reference of an earlier recovery.
    fresh=sample(depth=-.7,now=.04,identity='replacement',controller=c)
    assert fresh['pitch_rad']==0.


def test_slower_reentry_setting_decelerates_from_measured_flight_speed_without_step():
    c=NativeReentry(speed_mps=8.)
    first=sample(controller=c)
    assert 9.99<first['speed_mps']<10.
    previous=first['speed_mps']
    for i in range(1,51):
        x=np.zeros(12);x[2]=-.7+.04*i*.2;x[6]=10.;x[8]=.04
        plan=c.update('first',x,[50.,50.],[.2,.2],i*.2,1.,.01)
        assert 0.<=previous-plan['speed_mps']<=.05+1e-10
        assert plan['fold_deg']==50.
        previous=plan['speed_mps']
    assert plan['speed_mps']==8.


def test_recovery_arrests_descent_at_target_depth_instead_of_continuing_to_dive():
    c=NativeReentry()
    x=np.zeros(12);x[2]=1.;x[6]=8.;x[8]=.2
    plan=c.update('arrest',x,[50.,50.],[1.,1.],0.,1.,1.)
    assert plan['phase']=='slow'
    assert plan['pitch_rad']>0.  # Nose-up opposes measured downward motion.
    c=NativeReentry();x[2]=1.3;x[8]=0.
    plan=c.update('overshoot',x,[50.,50.],[1.,1.],0.,1.,1.)
    assert plan['pitch_rad']>0.


def test_reentry_restores_flow_if_deceleration_strands_hull_above_target():
    c=NativeReentry(speed_mps=8.)
    x=np.zeros(12);x[2]=.25;x[6]=7.65
    previous=7.65
    for i in range(41):
        plan=c.update('reserve',x,[50.,50.],[1.,1.],i*.2,1.,.17,heave_residual_mps2=-.08)
        assert abs(plan['speed_mps']-previous)<=.05+1e-10
        assert plan['fold_deg']==50.
        previous=plan['speed_mps']
    assert 9.<plan['speed_mps']<=10.
    # Full ballast and target depth permit deceleration again, independently
    # of the old reserve floor. Folding still needs measured low speed.
    x[2]=1.
    plan=c.update('reserve',x,[50.,50.],[1.,1.],8.4,1.,1.)
    assert plan['phase']=='slow' and plan['fold_deg']==50.
    assert plan['speed_mps']<previous


def test_low_speed_alone_cannot_fold_while_banked_or_still_sinking():
    c=NativeReentry();x=np.zeros(12);x[2]=1.;x[6]=2.;x[3]=math.radians(8.)
    def update(now):return c.update('fold',x,[50.,50.],[1.,1.],now,1.,1.)
    assert update(0.)['phase']=='slow'
    x[3]=0.;x[8]=.2
    assert update(.2)['phase']=='slow'
    x[8]=0.
    assert update(.4)['phase']=='folding'


def test_restored_ballast_can_slow_near_target_without_relaxing_fold_depth():
    c=NativeReentry();x=np.zeros(12);x[2]=.8;x[6]=10.
    for i in range(200):
        plan=c.update('near_target',x,[50.,50.],[1.,1.],i*.2,1.,1.,heave_residual_mps2=-.08)
        assert plan['phase']=='slow'
        assert plan['fold_deg']==50. and plan['glide']
    assert plan['speed_mps']==1.5
    x[6]=1.5
    assert c.update('near_target',x,[50.,50.],[1.,1.],40.,1.,1.)['phase']=='slow'
    x[2]=.86
    assert c.update('near_target',x,[50.,50.],[1.,1.],40.2,1.,1.)['phase']=='folding'


def test_folding_reference_slews_and_pauses_when_attitude_is_disturbed():
    c=NativeReentry();x=np.zeros(12);x[2]=1.;x[6]=1.5
    previous=50.
    for i in range(20):
        p=c.update('slew',x,[previous,previous],[1.,1.],i*.1,1.,1.)
        assert 0.<previous-p['fold_deg']<=.3+1e-10
        previous=p['fold_deg']
    x[3]=math.radians(8.)
    p=c.update('slew',x,[previous,previous],[1.,1.],2.,1.,1.)
    assert p['fold_deg']==previous


def v15_step(c, now, speed=.16, sway=0., depth=.23, water=1., immersed=True, roll=0.):
    x=np.zeros(12)
    x[2],x[3],x[6],x[7]=depth,roll,speed,sway
    return c.update('coast',x,[50.,50.],[.2,.2],now,1.,water,cg_immersed=immersed)


def test_v15_coasts_without_a_powered_speed_schedule():
    c=NativeReentry(v15_flooding=True)
    for i,speed in enumerate([5.5,4.1,2.1,.4,.01,-.02]):
        plan=v15_step(c,i*.1,speed=speed,water=.3)
        assert plan['phase']=='flood'
        assert plan['speed_mps']==speed
        assert plan['authority_speed_floor_mps']==0.
        assert abs(plan['pitch_rad'])<=math.radians(2.)
        assert plan['fold_deg']==50.


@pytest.mark.parametrize('invalid', [dict(immersed=False,depth=1.),dict(water=.98),
                                     dict(sway=2.2),dict(roll=math.radians(6.))])
def test_v15_shallow_fold_requires_all_gates_and_pauses_on_loss(invalid):
    c=NativeReentry(v15_flooding=True)
    assert v15_step(c,0.,**invalid)['fold_deg']==50.
    folded=v15_step(c,.1)
    assert folded['phase']=='folding'
    assert folded['fold_deg']==pytest.approx(49.7)
    assert v15_step(c,.2,**invalid)['fold_deg']==folded['fold_deg']


def test_v15_does_not_fall_back_to_depth_gate_without_cg():
    with pytest.raises(ValueError,match='CG immersion'):
        v15_step(NativeReentry(v15_flooding=True),0.,depth=1.,immersed=None)
