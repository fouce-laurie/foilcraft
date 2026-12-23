function d=v14_apply_vertical_disturbance(d,state,time,wave,keep_acceleration)
if ~wave.enabled,return;end
if nargin<5,keep_acceleration=false;end
[tau,value]=v14_disturbance_force(state,time,wave);
d.total_wrench_b=d.total_wrench_b+tau;
d.force_detail.terms.external.wrench_b=d.force_detail.terms.external.wrench_b+tau;
d.force_detail.terms.external.detail.wrench_b=d.force_detail.terms.external.detail.wrench_b+tau;
d.force_detail.terms.external.detail.vertical_sine_NED_N=value;
if ~keep_acceleration,d.body_acceleration=d.body_acceleration+d.matrices.M\tau;end
end
