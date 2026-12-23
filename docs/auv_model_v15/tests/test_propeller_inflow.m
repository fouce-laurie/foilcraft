function report=test_propeller_inflow()
% Physical boundaries and full MATLAB/native equivalence, not only formulas.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();
% Exercise the explicit legacy fitting option separately from the defaults.
for prop_name={'prop','fixed_prop'}
    P.(prop_name{1}).KT0=.36;
    P.(prop_name{1}).thrust_scale=2.6;
    P.(prop_name{1}).lmodel.normalize_bollard_enable=true;
    P.(prop_name{1}).advance_fit.enable=true;
end
p=P.prop;D=P.geom.prop.diameter;rho=P.env.rho;
out=fullfile(root,'output','propeller_inflow');if ~exist(out,'dir'),mkdir(out);end
for n=[-25 25 50]
 f=auv_propeller_empirical(0,0,n,D,rho,p);factor=1;if n<0,factor=p.reverse_efficiency;end
 expected=p.thrust_scale*rho*D^4*p.KT0*n*abs(n)*factor;
 assert(abs(f.thrust_N-expected)<1e-10);
 expected=p.torque_scale*rho*D^5*p.KQ0*n*abs(n)*factor;
 assert(abs(f.shaft_torque_Nm-expected)<1e-10);
end
% Normal ahead thrust unloads; at high advance the propeller becomes a drag.
speeds=linspace(0,12,121);trace=zeros(numel(speeds),5);
for k=1:numel(speeds)
 f=auv_propeller_empirical(speeds(k),0,50,D,rho,p);
 trace(k,:)=[speeds(k),f.thrust_N,f.shaft_torque_Nm,f.KT,f.KQ];
end
assert(all(diff(trace(:,2))<=0) && all(diff(trace(1:31,2))<0) && trace(end,2)<0 && trace(end,3)<0);
assert(range(trace(:,5))>.01);
% Verify the fitted interval and both ends of the transition to L-model.
lmodel=p;lmodel.advance_fit.enable=false;
for n=[25 50 100]
 for J=[0 1/3 .8]
  f=auv_propeller_empirical(J*n*D,0,n,D,rho,p);
  expected=p.thrust_scale*rho*D^4*p.KT0*n^2*(1-.9388*J-.0631*J^2);
  assert(f.advance_fit_used && abs(f.thrust_N-expected)<1e-9);
 end
end
for J=[.8 .9]
 left=auv_propeller_empirical((J-1e-8)*50*D,0,50,D,rho,p);
 right=auv_propeller_empirical((J+1e-8)*50*D,0,50,D,rho,p);
 assert(abs(left.thrust_N-right.thrust_N)<1e-4);
end
for conditions=[-2 2 2 6;50 -50 0 50]
 f=auv_propeller_empirical(conditions(1),0,conditions(2),D,rho,p);
 reference=auv_propeller_empirical(conditions(1),0,conditions(2),D,rho,lmodel);
 assert(isequaln(f,reference));
end
% All four quadrants, zero rpm, actuator saturation and passive work balance.
minimum_loss=Inf;
for n=linspace(-120,120,25)
 for va=linspace(-25,25,51)
  f=auv_propeller_empirical(va,2,n,D,rho,p);
  assert(all(isfinite([f.thrust_N f.shaft_torque_Nm])));
  loss=2*pi*n*f.shaft_torque_Nm-f.thrust_N*va;
  assert(loss>=-1e-8);minimum_loss=min(minimum_loss,loss);
 end
end
for va=[-3 3]
 f=auv_propeller_empirical(va,1,0,D,rho,p);assert(f.thrust_N*va<0);
 a=auv_propeller_empirical(va,1,-1e-7,D,rho,p);
 b=auv_propeller_empirical(va,1,1e-7,D,rho,p);
 assert(abs(a.thrust_N-b.thrust_N)<1e-5 && abs(a.shaft_torque_Nm-b.shaft_torque_Nm)<1e-6);
end
f=auv_propeller_empirical(0,0,0,D,rho,p);assert(f.thrust_N==0 && f.shaft_torque_Nm==0);
% Actual force path: current-relative local speed, different installation
% velocities, independent curves, no rpm threshold or positive-KT floor.
c=auv_command();c.folding_prop_rpm=3000;c.fixed_prop_rpm=3000;
x=auv_flood_initialize(zeros(12,1),P);x(3)=9;
[~,still]=auv_force_propellers(x,c,P,0);x(7)=3;
[~,moving]=auv_force_propellers(x,c,P,0);
assert(moving.folding.thrust_N<still.folding.thrust_N);
assert(moving.fixed.shaft_torque_Nm~=0 && moving.fixed.torque_Nm==0);
assert(abs(moving.fixed.shaft_power_W-100*pi*moving.fixed.shaft_torque_Nm)<1e-10);
Q=P;Q.env.current_n=[3;0;0];[~,with_current]=auv_force_propellers(x,c,Q,0);
assert(abs(with_current.fixed.thrust_N-still.fixed.thrust_N)<1e-10);
x(11)=.2;[~,turn]=auv_force_propellers(x,c,P,0);
assert(abs(turn.fixed.axial_inflow_m_s-turn.folding.axial_inflow_m_s)>.01);
Q=P;Q.fixed_prop.advance_fit.linear_loss=.8;[~,independent]=auv_force_propellers(x,c,Q,0);
assert(independent.folding.thrust_N==turn.folding.thrust_N && independent.fixed.thrust_N~=turn.fixed.thrust_N);
Q=P;Q.prop.wake_fraction=.2;[~,wake]=auv_force_propellers(x,c,Q,0);
assert(abs(wake.folding.axial_inflow_m_s-.8*turn.folding.axial_inflow_m_s)<1e-12);
x(10:12)=0;x(7)=3;c.folding_prop_rpm=0;c.fixed_prop_rpm=0;
[~,stopped]=auv_force_propellers(x,c,P,0);assert(stopped.fixed.thrust_N<0);
Q=P;Q.fixed_prop.enable=false;[~,disabled]=auv_force_propellers(x,c,Q,0);assert(disabled.fixed.thrust_N==0);
Q=P;Q.fixed_prop.direct_thrust_enable=true;Q.fixed_prop.direct_thrust_N=123;
[~,direct]=auv_force_propellers(x,c,Q,0);assert(direct.fixed.thrust_N==123 && direct.fixed.shaft_power_W==0);
Q=P;Q.prop.empirical_enable=false;Q.fixed_prop.empirical_enable=false;
[~,legacy]=auv_force_propellers(x,c,Q,0);assert(legacy.fixed.thrust_N==0);
Q.prop.empirical_pitch_deg=0;rejected=false;
try,auv_parameters(Q);catch,rejected=true;end;assert(rejected);
% The force path applies immersion once to each fitted thrust, then sums forces.
x(3)=9;x(7)=2;c.folding_prop_rpm=3000;c.fixed_prop_rpm=3000;
[~,deep]=auv_force_propellers(x,c,P,0);
x(3)=x(3)+.03-deep.fixed.shaft_depth_m;
[~,shallow]=auv_force_propellers(x,c,P,0);
expected=346.47709824;
assert(shallow.fixed.model_code==5 && shallow.folding.model_code==5);
assert(abs(shallow.fixed.unreduced_thrust_N-expected)<1e-9);
assert(abs(shallow.fixed.thrust_N-219.47023142242)<1e-9);
assert(abs(shallow.folding.thrust_N-expected)<1e-9);
[B,e]=auv_prepare_step_parameters(P);assert(~isempty(e.rhs_parameters),'Compiled fitted-thrust RHS unavailable.');
ref=auv_dynamics_rhs(x,c,B,0);B.execution=e;fast=auv_dynamics_rhs(x,c,B,0);
assert_model_equivalent(ref,fast,1e-7,1e-9,'advance_fit_submergence_native');
% Exercise both empirical/legacy runtime branches and direct thrust in the
% numeric ABI at random flow/rotation, fold, water, gas and immersion states.
rng(1113);native_error=0;
for k=1:20
 Q=P;Q.prop.empirical_enable=mod(k,4)~=0;Q.fixed_prop.empirical_enable=mod(k,3)~=0;
 Q.prop.lmodel.enable=mod(k,5)~=0;Q.fixed_prop.lmodel.enable=mod(k,4)~=0;
 Q.fixed_prop.lmodel.pitch_deg=22+10*rand;
 Q.fixed_prop.empirical_pitch_deg=28+10*rand;Q.prop.wake_fraction=.2*rand;
 Q.prop.direct_thrust_enable=mod(k,7)==0;Q.prop.direct_thrust_N=80;
 c=auv_command();c.fold_front_deg=50*rand;c.fold_rear_deg=50*rand;
 c.folding_prop_rpm=6000*(2*rand-1);c.fixed_prop_rpm=6000*(2*rand-1);
 if mod(k,5)==0,c.folding_prop_rpm=0;end
 x=auv_flood_initialize(zeros(12,1),Q);x(3)=-.1+2*rand;
 x(4:6)=.2*randn(3,1);x(7:12)=randn(6,1);x(13)=Q.flood.capacity_m3*rand;
 x(14)=Q.flood.capacity_m3-x(13);x(19:22)=rand(4,1);
 [B,e]=auv_prepare_step_parameters(Q);assert(~isempty(e.rhs_parameters),'Compiled inflow RHS unavailable.');
 ref=auv_dynamics_rhs(x,c,B,.2);B.execution=e;fast=auv_dynamics_rhs(x,c,B,.2);
 native_error=max(native_error,norm(ref-fast,Inf));
 assert_model_equivalent(ref,fast,1e-7,1e-9,'propeller_inflow_native');
end
writetable(array2table(trace,'VariableNames',{'inflow_m_s','thrust_N','shaft_torque_Nm','KT','KQ'}),fullfile(out,'curve_3000rpm.csv'));
fig=figure('Visible','off');tiledlayout(2,1);
nexttile;plot(trace(:,1),trace(:,2),'LineWidth',1.5);yline(0);grid on;ylabel('Thrust / N');title('Empirical propeller, 3000 rpm, fully submerged');
nexttile;plot(trace(:,1),trace(:,3),'LineWidth',1.5);yline(0);grid on;ylabel('Shaft torque / N m');xlabel('Axial inflow / m s^{-1}');
exportgraphics(fig,fullfile(out,'curve_3000rpm.png'),'Resolution',160);close(fig);
report=struct('passed',true,'bollard_preserved',true,'speed_unloading',true,'four_quadrants_and_zero_rpm',true,...
 'minimum_dissipation_W',minimum_loss,'local_flow_and_independent_parameters',true,'native_max_error',native_error);
save(fullfile(out,'checks.mat'),'report');disp(report);
end
