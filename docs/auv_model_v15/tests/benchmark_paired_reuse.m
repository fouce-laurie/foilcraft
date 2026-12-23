function T=benchmark_paired_reuse()
% 同进程、同模型、同积分、预热后交替测试整段旧/新实现；每轮均逐值核对时程。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
addpath(fullfile(root,'tests','reference'));P=auv_parameters();c=auv_command();
c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.6;
cases=struct('name',{'deep','surface','folding'},'P',{P,P,auv_plan_fold_motion(c,50,2,P)},'x',{x,x,x},'c',{c,c,c});
cases(2).x(3)=-P.flood.vent.position_b(3)-.01;cases(2).x(4:5)=[.03;-.06];
cases(2).x(13)=.4*P.flood.capacity_m3;cases(2).x(14)=P.flood.capacity_m3-cases(2).x(13);
cases(2).c.pump_front=1;cases(2).c.pump_rear=1;
rows=zeros(3,5);traces=cell(3,4,2);N=16;dt=.02;
for k=1:3
 parameters={cases(k).P,cases(k).P};Q=parameters{1};Q.dynamics.matrix_model=@auv_6dof_before_reuse;
 for j=1:numel(Q.dynamics.force_terms)
  switch Q.dynamics.force_terms(j).name
   case 'propellers',Q.dynamics.force_terms(j).model=@auv_force_propellers_before_reuse;
   case 'rudders',Q.dynamics.force_terms(j).model=@auv_force_rudders_before_reuse;
  end
 end
 parameters{1}=Q;steppers={@auv_step_before_reuse,@auv_step};
 % 各自预热一段轨迹，再交替计时；不以一次冷启动比较速度。
 for method=1:2,simulate(steppers{method},parameters{method},cases(k).x,cases(k).c,N,dt);end
 times=zeros(4,2);max_error=0;max_load_error=0;
 for rep=1:4
  order=1:2;if any(rep==[2 3]),order=[2 1];end
  for method=order
   timer=tic;[X,L]=simulate(steppers{method},parameters{method},cases(k).x,cases(k).c,N,dt);
   times(rep,method)=toc(timer);traces{k,rep,method}=struct('state',X,'load',L);
  end
  a=traces{k,rep,1};b=traces{k,rep,2};
  max_error=max(max_error,max(abs(a.state-b.state),[],'all'));max_load_error=max(max_load_error,max(abs(a.load-b.load),[],'all'));
  assert(isequal(a.state,b.state) && isequal(a.load,b.load),'V14:PairedReuse','旧/新整段计算结果不一致。');
 end
 med=median(times,1);rows(k,:)=[med,med(1)/med(2),max_error,max_load_error];
 fprintf('%s: old %.4f / current %.4f s, %.3fx; exact errors %.1g / %.1g\n',cases(k).name,rows(k,:));
end
T=array2table(rows,'VariableNames',{'before_wall_s','after_wall_s','speedup','state_error','wrench_error'});
T=addvars(T,{cases.name}','Before',1,'NewVariableNames','scenario');disp(T);
save(fullfile(root,'output','performance','reuse_paired.mat'),'T','traces');
writetable(T,fullfile(root,'output','performance','reuse_paired.csv'));
end
function [X,L]=simulate(stepper,P,x,c,N,dt)
X=zeros(numel(x),N);L=zeros(6,N);
for j=1:N
 [x,d]=stepper(x,c,dt,P,(j-1)*dt);c=d.command;P.transition=d.transition_next;
 X(:,j)=x;L(:,j)=d.total_wrench_b+d.inertial_wrench_b;
end
end
