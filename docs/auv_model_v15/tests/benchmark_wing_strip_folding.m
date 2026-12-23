function T=benchmark_wing_strip_folding()
% Focused follow-up of the inconclusive folding timing, with ABBA order.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;c.main_flap_deg=[2;2;1;1];
P=auv_plan_fold_motion(c,35,2,P);x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=1.2;
times=zeros(4,2);traces=cell(4,2);N=20;dt=.02;
for rep=1:4
 order=1:2;if any(rep==[2 3]),order=[2 1];end
 for variant=order
  Q=P;Q.main_wings.integration.strip_enable=variant==2;Q.surface.foil_strip_enable=variant==2;
  simulate(Q,x,c,3,dt);timer=tic;traces{rep,variant}=simulate(Q,x,c,N,dt);times(rep,variant)=toc(timer);
 end
end
m=median(times,1);T=table(m(1),m(2),m(1)/m(2),'VariableNames',{'dense_s','strip_s','speedup'});disp(times);disp(T);
out=fullfile(root,'output','wing_strip_v14');save(fullfile(out,'folding_recheck.mat'),'T','times','traces','N','dt');writetable(T,fullfile(out,'folding_recheck.csv'));
end
function X=simulate(P,x,c,N,dt)
X=zeros(numel(x),N);
for j=1:N
 [x,d]=auv_step(x,c,dt,P,(j-1)*dt);c=d.command;P.transition=d.transition_next;X(:,j)=x;
end
end
