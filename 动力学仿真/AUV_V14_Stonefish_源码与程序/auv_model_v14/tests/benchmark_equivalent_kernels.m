function T=benchmark_equivalent_kernels()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v14_prepare_paths();out=fullfile(root,'output','equivalent_optimization_v14');
B=load(fullfile(out,'baseline_trajectory.mat'),'cases');rows=zeros(4,6);timings=cell(4,1);traces=cell(4,2);N=20;dt=.02;
for k=1:4
 % Warm both complete execution paths before timing; a few steps did not
 % remove startup/JIT drift in the first exploratory measurement.
 for variant=1:2
  Q=auv_parameters(B.cases(k).P);Q.model.geometry_acceleration_enable=variant==2;Q.model.flood_geometry_acceleration_enable=variant==2;
  simulate(Q,B.cases(k).x,B.cases(k).c,N,dt);
 end
 times=zeros(4,2);max_state=0;max_load=0;
 for rep=1:4
  order=1:2;if any(rep==[2 3]),order=[2 1];end
  for variant=order
   Q=auv_parameters(B.cases(k).P);Q.model.geometry_acceleration_enable=variant==2;Q.model.flood_geometry_acceleration_enable=variant==2;
   simulate(Q,B.cases(k).x,B.cases(k).c,N,dt);
   timer=tic;[X,L]=simulate(Q,B.cases(k).x,B.cases(k).c,N,dt);times(rep,variant)=toc(timer);
   traces{k,variant}=struct('state',X,'wrench',L);
  end
  a=traces{k,1};b=traces{k,2};max_state=max(max_state,max(abs(a.state-b.state),[],'all'));max_load=max(max_load,max(abs(a.wrench-b.wrench),[],'all'));
 end
 med=median(times,1);rows(k,:)=[med,med(1)/med(2),1-med(2)/med(1),max_state,max_load];timings{k}=times;
 fprintf('EQUIVALENT_BENCH %s: old %.4f / new %.4f s; %.3fx; state %.4g / wrench %.4g\n',B.cases(k).name,rows(k,1:3),rows(k,5:6));
end
T=array2table(rows,'VariableNames',{'original_s','optimized_s','speedup','wall_reduction','state_error','wrench_error'});T=addvars(T,{B.cases.name}','Before',1,'NewVariableNames','scenario');disp(T);
save(fullfile(out,'paired_benchmark.mat'),'T','timings','traces','N','dt');writetable(T,fullfile(out,'paired_benchmark.csv'));
assert(all(T.state_error<1e-7) && all(T.wrench_error<1e-5),'V14:EquivalentBenchmark','Equivalent short trajectory mismatch');
end
function [X,L]=simulate(P,x,c,N,dt)
X=zeros(numel(x),N);L=zeros(6,N);
for j=1:N
 [x,d]=auv_step(x,c,dt,P,(j-1)*dt);c=d.command;P.transition=d.transition_next;X(:,j)=x;L(:,j)=d.total_wrench_b+d.inertial_wrench_b;
end
end
