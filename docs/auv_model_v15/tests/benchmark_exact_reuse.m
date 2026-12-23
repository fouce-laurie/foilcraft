function T=benchmark_exact_reuse()
% 同一进程预热后交替测量独立旧实现和当前实现，减少JIT/系统负载偏差。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
addpath(fullfile(root,'tests','reference'));P=auv_parameters();N=240;rows=zeros(6,3);names=cell(6,1);
old={@auv_added_mass_before_reuse,@auv_force_propellers_before_reuse,@auv_force_rudders_before_reuse};
new={@auv_added_mass,@auv_force_propellers,@auv_force_rudders};
labels={'added_mass','propellers','rudders'};
for scenario=1:2
 if scenario==2,P.transition.fold_rate_f=.1;P.transition.fold_rate_r=.1;end
 G=cell(N,1);C=cell(N,1);X=zeros(14,N);
 for i=1:N
  c=auv_command();if scenario==2,c.fold_front_deg=mod(i,50);c.fold_rear_deg=c.fold_front_deg;end
  c.fixed_prop_rpm=1200;c.folding_prop_rpm=900;c.rudder_deg=5;
  C{i}=c;G{i}=auv_geometry(c,P);x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.6;x(5)=i*1e-5;X(:,i)=x;
 end
 for kind=1:3
  for i=1:5,evaluate(old{kind},kind,X(:,i),C{i},G{i},P);evaluate(new{kind},kind,X(:,i),C{i},G{i},P);end
  times=zeros(3,2);
  for rep=1:3
   order=1:2;if mod(rep,2)==0,order=[2 1];end
   for method=order
    if method==1,h=old{kind};else,h=new{kind};end
    timer=tic;for i=1:N,evaluate(h,kind,X(:,i),C{i},G{i},P);end;times(rep,method)=toc(timer);
   end
  end
  row=(scenario-1)*3+kind;names{row}=sprintf('%s_scenario%d',labels{kind},scenario);
  med=median(times,1);rows(row,:)=[med,med(1)/med(2)];
 end
end
T=array2table(rows,'VariableNames',{'before_wall_s','after_wall_s','speedup'});
T=addvars(T,names,'Before',1,'NewVariableNames','kernel');disp(T);
writetable(T,fullfile(root,'output','performance','reuse_kernel_timings.csv'));
end
function evaluate(h,kind,x,c,g,P)
switch kind
 case 1,h(x(1:6),g,P);
 otherwise,h(x,c,P,.1);
end
end
