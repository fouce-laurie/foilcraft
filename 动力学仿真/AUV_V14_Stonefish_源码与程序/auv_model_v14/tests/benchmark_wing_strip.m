function T=benchmark_wing_strip()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;c.main_flap_deg=[2;2;1;1];
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=1.2;
cases=struct('name',{'deep','surface','folding','rolled_partial'},...
 'P',{P,P,auv_plan_fold_motion(c,35,2,P),P},'x',{x,x,x,x},'c',{c,c,c,c});
cases(2).x(3)=-.13;cases(2).x(4:5)=[.03;-.06];
cases(2).x(13)=.4*P.flood.capacity_m3;cases(2).x(14)=P.flood.capacity_m3-cases(2).x(13);
cases(2).c.pump_front=1;cases(2).c.pump_rear=1;
cases(4).x(3)=-.12;cases(4).x(4:5)=[.28;-.08];cases(4).x(10:12)=[.03;-.02;.08];
rows=zeros(4,9);traces=cell(4,2);timings=cell(4,1);N=20;dt=.02;
for k=1:4
 times=zeros(3,2);position_error=0;angle_error=0;velocity_error=0;load_error=0;leaf=zeros(2,2);
 for rep=1:3
  order=1:2;if rep==2,order=[2 1];end
  for variant=order
   Q=cases(k).P;Q.main_wings.integration.strip_enable=variant==2;Q.surface.foil_strip_enable=variant==2;
   simulate(Q,cases(k).x,cases(k).c,3,dt);
   timer=tic;[X,L]=simulate(Q,cases(k).x,cases(k).c,N,dt);times(rep,variant)=toc(timer);
   traces{k,variant}=struct('state',X,'load',L);
  end
  a=traces{k,1};b=traces{k,2};D=a.state-b.state;
  position_error=max(position_error,max(vecnorm(D(1:3,:))));
  angle_error=max(angle_error,rad2deg(max(vecnorm(D(4:6,:)))));
  velocity_error=max(velocity_error,max(vecnorm(D(7:9,:))));
  load_error=max(load_error,max(vecnorm(a.load-b.load)./max(1,vecnorm(a.load))));
 end
 for variant=1:2
  Q=cases(k).P;Q.main_wings.integration.strip_enable=variant==2;Q.surface.foil_strip_enable=variant==2;
  xx=cases(k).x;cc=cases(k).c;
  auv_force_main_wings(xx,cc,Q,0);auv_force_side_wings(xx,cc,Q,0);
  timer=tic;for j=1:60,auv_force_main_wings(xx,cc,Q,0);end;leaf(variant,1)=toc(timer);
  timer=tic;for j=1:60,auv_force_side_wings(xx,cc,Q,0);end;leaf(variant,2)=toc(timer);
 end
 med=median(times,1);rows(k,:)=[med,med(1)/med(2),position_error,angle_error,velocity_error,load_error,leaf(1,:)./leaf(2,:)];timings{k}=times;
 fprintf('WING_BENCH %s: dense %.4f / strip %.4f s; %.3fx; position %.4g m, attitude %.4g deg; leaf %.3fx/%.3fx\n',cases(k).name,rows(k,1:5),rows(k,8:9));
end
T=array2table(rows,'VariableNames',{'dense_s','strip_s','speedup','position_error_m','angle_error_deg','velocity_error_m_s','relative_wrench_error','main_leaf_speedup','side_leaf_speedup'});
T=addvars(T,{cases.name}','Before',1,'NewVariableNames','scenario');disp(T);
out=fullfile(root,'output','wing_strip_v14');if ~exist(out,'dir'),mkdir(out);end
save(fullfile(out,'paired_benchmark.mat'),'T','traces','timings','N','dt');writetable(T,fullfile(out,'paired_benchmark.csv'));
assert(all(T.position_error_m<.02) && all(T.angle_error_deg<.5),'V14:StripTrajectory','Sparse wing trajectory error exceeds acceptance bound.');
end
function [X,L]=simulate(P,x,c,N,dt)
X=zeros(numel(x),N);L=zeros(6,N);
for j=1:N
 [x,d]=auv_step(x,c,dt,P,(j-1)*dt);c=d.command;P.transition=d.transition_next;
 X(:,j)=x;L(:,j)=d.total_wrench_b+d.inertial_wrench_b;
end
end
