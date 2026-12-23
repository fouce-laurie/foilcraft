function report=test_vertical_disturbance()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
assert(~P.test.vertical_disturbance.enable,'V15:DisturbanceDefault','Natural-drain runs must start without the test disturbance.');
for time=[.25 .7 1.25 115.22]
 [tau,detail]=auv_force_external(x,c,P,time);
 assert(isequal(tau,zeros(6,1)) && detail.vertical_force_n_N==0);
end
P.test.vertical_disturbance.enable=true; % Explicit opt-in still exercises the retained test waveform.
d=P.test.vertical_disturbance;Q=P;Q.test.vertical_disturbance.enable=false;
Q.test.external_wrench_b=(1:6)';
assert(isequal(auv_force_external(x,c,Q,.7),(1:6)'));
assert(isequal(auv_force_external(x,c,P,0),zeros(6,1)));
maxerr=0;
for angles=[0 0 0;.4 -.3 .8;-.5 1.2 -1;pi/2 pi/2 0]'
 x(4:6)=angles;a=auv_force_context(x,c,P);
 for time=[0 d.period_s/4 d.period_s/2 3*d.period_s/4 10*d.period_s+d.period_s/4]
  [tau,detail]=auv_force_external(x,c,P,time);target=d.amplitude_N*sin(2*pi*time/d.period_s);
  maxerr=max(maxerr,norm(a.R*tau(1:3)-[0;0;target]));
  assert(norm(tau(4:6)-cross(detail.position_b,tau(1:3)))<1e-12);
  assert(abs(norm(tau(1:3))-abs(target))<1e-12);
 end
end
assert(maxerr<1e-12);forces=zeros(1,400);
for k=1:400
 [~,detail]=auv_force_external(x,c,P,(k-1)*d.period_s/400);forces(k)=detail.vertical_force_n_N;
end
assert(abs(mean(forces))<1e-12);
x(4:6)=0;x(3)=3;x(13)=0;x(14)=P.flood.capacity_m3;
[PP,e]=auv_prepare_step_parameters(P);assert(~isempty(e.rhs_parameters));PP.execution=e;
for time=[.02 .7 1 1.99 4.25 41]
 actual=auv_dynamics_rhs(x,c,PP,time);[expected,~]=auv_dynamics_rhs(x,c,P,time);
 assert_model_equivalent(actual,expected,1e-9,1e-10,'disturbance_rhs');
end
% Absolute phase is independent of sampling chunk boundaries.
a=auv_step(x,c,.04,P,.9);b=auv_step(x,c,.02,P,.9);b=auv_step(b,c,.02,P,.92);
assert(norm(a-b)<1e-9,'V14:DisturbancePhase','Disturbance phase reset at a step boundary.');
report=struct('passed',true,'amplitude_N',d.amplitude_N,'period_s',d.period_s,...
 'max_vertical_direction_error_N',maxerr,'period_mean_force_N',mean(forces),'compiled_and_matlab_match',true);disp(report);
end
