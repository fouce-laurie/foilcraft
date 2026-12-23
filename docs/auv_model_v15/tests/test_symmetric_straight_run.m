function report=test_symmetric_straight_run()
% Real RK4 trajectories: no projection, no yaw controller, no force threshold.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();P=auv_parameters();
c=auv_command();c.fixed_prop_rpm=1738;c.folding_prop_rpm=1738;N=3000;dt=.02;rows=zeros(3,6);traces=cell(3,1);
fractions=[0,.4,1];out=fullfile(root,'output','lateral_onset_v14');
for k=1:3
 Q=P;x=auv_flood_initialize(zeros(12,1),Q);x(13)=fractions(k)*Q.flood.capacity_m3;x(14)=(1-fractions(k))*Q.flood.capacity_m3;
 X=zeros(14,N);W=zeros(6,N);clock=tic;
 for j=1:N
  [x,d]=auv_step(x,c,dt,Q,(j-1)*dt);c=d.command;Q.transition=d.transition_next;X(:,j)=x;W(:,j)=d.total_wrench_b+d.inertial_wrench_b;
  if mod(j,500)==0,fprintf('STRAIGHT_RUN fill %.1f t %.1f lateral_state %.12g YKN %.12g wall %.1f\n',fractions(k),j*dt,max(abs(x([2 4 6 8 10 12]))),max(abs(W([2 4 6],j))),toc(clock));end
 end
 rows(k,:)=[fractions(k),N*dt,toc(clock),max(abs(X([2 4 6 8 10 12],:)),[],'all'),max(abs(W([2 4 6],:)),[],'all'),N*dt/toc(clock)];
 assert(all(isfinite(X),'all') && rows(k,4)<1e-12 && rows(k,5)<1e-10,'V14:StraightRun','Symmetric flow acquired spurious lateral motion.');
 traces{k}=struct('state',X,'wrench',W);
end
T=array2table(rows,'VariableNames',{'initial_water_fraction','simulation_s','wall_s','maximum_lateral_state','maximum_YKN','real_time_ratio'});
% Genuine asymmetric commands remain active; symmetry is not an imposed lock.
Q=P;c=auv_command();x=auv_flood_initialize(zeros(12,1),Q);x(3)=3;x(7)=1;
c.rudder_deg=5;[plus,~]=auv_force_rudders(x,c,Q,0);c.rudder_deg=-5;[minus,~]=auv_force_rudders(x,c,Q,0);
assert(plus(2)*minus(2)<0 && plus(6)*minus(6)<0);
c=auv_command();c.main_flap_deg(1)=2;[wing,~]=auv_force_main_wings(x,c,Q,0);assert(abs(wing(4))>1e-6);
report=struct('passed',true,'timings',T,'asymmetric_controls_preserved',true);disp(T);
save(fullfile(out,'straight_run_checks.mat'),'report','traces');writetable(T,fullfile(out,'straight_run_checks.csv'));
end
