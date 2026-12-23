function report=test_dispatch_execution()
% 在同一进程内切换修改前独立源码；完整单步诊断/轨迹逐值核对并交替计时。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
reference=fullfile(root,'tests','reference','dispatch_before');
cleanup=onCleanup(@()restore_dispatch_path(reference)); %#ok<NASGU>
select_variant(false);rng(71);inputs=cell(24,1);
for k=1:24
 P=auv_parameters();P.model.exact_acceleration_enable=mod(k,4)~=0;
 P.flood.preserve_dry_cg=mod(k,3)~=0;P.env.rho=990+k;
 P.geom.front.wing.chord=.18+.001*k;P.added_mass.strip_count=7+mod(k,3);
 P.fixed_prop.offset_from_folding_b=[.002*k;0;-.18];
 P.hydro.foil_CL=P.hydro.foil_CL*(1+.002*k);P=auv_parameters(P);
 c=auv_command();c.fold_front_deg=50*rand;c.fold_rear_deg=c.fold_front_deg;
 c.foil_incidence_deg=6*(rand(4,1)-.5);c.side_wing_rotation_deg=8*(rand(2,1)-.5);
 c.fixed_prop_rpm=1500*(2*rand-1);c.folding_prop_rpm=1200*(2*rand-1);
 c.pump_front=.7;c.pump_rear=.4;c.rudder_deg=4;c.main_flap_deg=[1;-2;3;-1];
 P.transition.fold_rate_f=.07*mod(k,2);P.transition.fold_rate_r=.04*mod(k,3);
 x=auv_flood_initialize(zeros(12,1),P);x(3)=3*(mod(k,3)-1);
 x(4:6)=[.7;.7;2].*(rand(3,1)-.5);x(7:12)=[.7;.05;.1;.03;.04;.02].*randn(6,1);
 x(13)=P.flood.capacity_m3*mod(k,3)/2;x(14)=P.flood.capacity_m3-x(13);
 inputs{k}={x,c,.01,P,.1*k};
end
outputs=cell(24,2);
for variant=1:2
 select_variant(variant==1);
 for k=1:24
  args=inputs{k};args{4}=bind_models(args{4});
  [x,d]=auv_step(args{:});outputs{k,variant}={x,d};
 end
end
for k=1:24
 assert(isequaln(outputs{k,1},outputs{k,2}),'V14:DispatchEquivalence','第%d组状态或完整诊断不同。',k);
end
% 自定义回调不携带内部执行凭证、清空准备缓存后的凭证不重用。
[~,e1]=auv_prepare_step_parameters(auv_parameters());clear auv_prepare_step_parameters
[~,e2]=auv_prepare_step_parameters(auv_parameters());assert(~strcmp(e1.id,e2.id));
P=auv_parameters();P.dynamics.force_terms(end+1)=struct('name','custom_zero','model',@zero_force);
[actual,execution]=auv_prepare_step_parameters(P);assert(isempty(execution) && ~isfield(actual,'execution'));
P=auv_parameters();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.6;
cases=struct('name',{'deep','surface','folding','large_attitude'},'P',{P,P,auv_plan_fold_motion(c,50,2,P),P},...
 'x',{x,x,x,x},'c',{c,c,c,c});
cases(2).x(3)=-P.flood.vent.position_b(3)-.01;cases(2).x(4:5)=[.03;-.06];
cases(2).x(13)=.4*P.flood.capacity_m3;cases(2).x(14)=P.flood.capacity_m3-cases(2).x(13);
cases(2).c.pump_front=1;cases(2).c.pump_rear=1;
cases(4).x(3)=.15;cases(4).x(4:5)=deg2rad([28;-32]);
N=16;dt=.02;rows=zeros(numel(cases),5);traces=cell(numel(cases),4,2);timings=cell(numel(cases),1);
for k=1:numel(cases)
 times=zeros(4,2);
 for rep=1:4
  order=1:2;if any(rep==[2 3]),order=[2 1];end
  for variant=order
   select_variant(variant==1);Q=bind_models(cases(k).P);cc=cases(k).c;
   simulate(Q,cases(k).x,cc,N,dt); % 每次切换均同等预热，不计编译/启动。
   timer=tic;[X,L]=simulate(Q,cases(k).x,cc,N,dt);times(rep,variant)=toc(timer);
   traces{k,rep,variant}=struct('state',X,'load',L);
  end
  assert(isequaln(traces{k,rep,1},traces{k,rep,2}),'V14:DispatchTrajectory','%s整段时程不同。',cases(k).name);
 end
 med=median(times,1);rows(k,:)=[med,med(1)/med(2),0,0];timings{k}=times;
 fprintf('DISPATCH %s: before %.4f / after %.4f s, %.3fx; exact state/load\n',cases(k).name,rows(k,1:3));
end
select_variant(false);
T=array2table(rows,'VariableNames',{'before_wall_s','after_wall_s','speedup','state_error','wrench_error'});
T=addvars(T,{cases.name}','Before',1,'NewVariableNames','scenario');
report=struct('passed',true,'single_step_cases',24,'trajectory_samples',N,'simulation_s',N*dt,'timings',T);
save(fullfile(root,'output','performance','dispatch_paired.mat'),'report','timings','traces');
writetable(T,fullfile(root,'output','performance','dispatch_paired.csv'));disp(report);
 function select_variant(before)
  if contains([path pathsep],[reference pathsep]),rmpath(reference);end
  if before,addpath(reference,'-begin');end
   names={'auv_step','auv_prepare_step_parameters','auv_geometry','auv_added_mass','auv_flood_system','auv_force_side_wings',...
    'auv_6dof_matrices','auv_added_mass_rate','auv_rigid_body_matrix','auv_dynamics_rhs','auv_parameters'};
  clear(names{:});
  expected=fullfile(root,'model','auv_step.m');if before,expected=fullfile(reference,'auv_step.m');end
  assert(strcmpi(which('auv_step'),expected),'V14:DispatchPath','对照源码路径错误。');
 end
end
function [X,L]=simulate(P,x,c,N,dt)
X=zeros(numel(x),N);L=zeros(6,N);
for j=1:N
 [x,d]=auv_step(x,c,dt,P,(j-1)*dt);c=d.command;P.transition=d.transition_next;
 X(:,j)=x;L(:,j)=d.total_wrench_b+d.inertial_wrench_b;
end
end
function tau=zero_force(~,~,~,~),tau=zeros(6,1);end
function restore_dispatch_path(reference)
% onCleanup在父函数退出时仍能独立清理路径，不引用已退出的嵌套工作区。
if contains([path pathsep],[reference pathsep]),rmpath(reference);end
names={'auv_step','auv_prepare_step_parameters','auv_geometry','auv_added_mass','auv_flood_system','auv_force_side_wings',...
 'auv_6dof_matrices','auv_added_mass_rate','auv_rigid_body_matrix','auv_dynamics_rhs','auv_parameters'};
clear(names{:});
end
function P=bind_models(P)
% 同名函数在不同文件中的句柄不相等；切换源码后显式绑定当前路径。
P.dynamics.matrix_model=str2func('auv_6dof_matrices');
for j=1:numel(P.dynamics.force_terms)
 if strcmp(P.dynamics.force_terms(j).name,'side_wings')
  P.dynamics.force_terms(j).model=str2func('auv_force_side_wings');
 end
end
end
