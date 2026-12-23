function collect_equivalent_baseline()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;c.main_flap_deg=[2;2;1;1];
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=1.2;
cases=struct('name',{'deep','surface','folding','large_attitude'},'P',{P,P,auv_plan_fold_motion(c,35,2,P),P},'x',{x,x,x,x},'c',{c,c,c,c});
cases(2).x(3)=-.13;cases(2).x(4:5)=[.03;-.06];cases(2).x(13)=.4*P.flood.capacity_m3;cases(2).x(14)=.6*P.flood.capacity_m3;cases(2).c.pump_front=1;cases(2).c.pump_rear=1;
cases(4).x(3)=.15;cases(4).x(4:5)=deg2rad([28;-32]);cases(4).x(13)=.55*P.flood.capacity_m3;cases(4).x(14)=.45*P.flood.capacity_m3;
traces=cell(4,1);N=100;dt=.02;
for k=1:4
 Q=cases(k).P;xx=cases(k).x;cc=cases(k).c;X=zeros(numel(xx),N);L=zeros(6,N);M=zeros(6,6,N);R=zeros(6,6,N);timer=tic;
 for j=1:N
  [xx,d]=auv_step(xx,cc,dt,Q,(j-1)*dt);cc=d.command;Q.transition=d.transition_next;X(:,j)=xx;L(:,j)=d.total_wrench_b+d.inertial_wrench_b;M(:,:,j)=d.matrices.M;R(:,:,j)=d.matrices.water_mass_configuration_rate;
 end
 traces{k}=struct('state',X,'wrench',L,'mass_matrix',M,'water_rate',R);fprintf('BASELINE %s %.3f s\n',cases(k).name,toc(timer));
end
save(fullfile(root,'output','equivalent_optimization_v14','baseline_trajectory.mat'),'cases','traces','N','dt');disp('BASELINE_SAVED');
end
