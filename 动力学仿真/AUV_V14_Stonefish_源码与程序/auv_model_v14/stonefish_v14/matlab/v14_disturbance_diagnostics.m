function [f,d]=v14_disturbance_diagnostics(state,command,P,time,wave)
if ~wave.enabled,[f,d]=auv_dynamics_rhs(state,command,P,time);return;end
if v14_slosh_demo_active(P)
 Q=v14_slosh_base_parameters(P);[f,d]=auv_dynamics_rhs(state(1:14),command,Q,time);
 d=v14_apply_vertical_disturbance(d,state,time,wave,false);
 [extra,zdot,row]=v14_slosh_couple(state,v14_slosh_config(P),d.flood.water.center_b,d.matrices.M,d.body_acceleration);
 d.total_wrench_b=d.total_wrench_b+extra;d.body_acceleration=row(21:26);
 d.force_detail.terms.cabin_retained.wrench_b=extra;
 d.force_detail.terms.cabin_retained.detail.cabin_extra_wrench_b=extra;
 d.force_detail.terms.cabin_retained.detail.cabin_dynamic.enabled=true;
 d.force_detail.terms.cabin_retained.detail.cabin_dynamic.status='uncalibrated_demo';
 d.force_detail.terms.cabin_retained.detail.cabin_dynamic.dynamic_state=state(15:16);
 d.cabin_retained=v14_slosh_info(P,row);f=[f;zdot];f(7:12)=d.body_acceleration;
else
 [f,d]=auv_dynamics_rhs(state,command,P,time);d=v14_apply_vertical_disturbance(d,state,time,wave,false);f(7:12)=d.body_acceleration;
end
end
