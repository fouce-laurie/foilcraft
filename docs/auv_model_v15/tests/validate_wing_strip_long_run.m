function T=validate_wing_strip_long_run()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;c.main_flap_deg=[2;2;1;1];
x=auv_flood_initialize(zeros(12,1),P);x(7)=1.2;x(3)=3;
rows=zeros(3,4);traces=cell(3,2);names={'deep','surface','rolled_partial'};N=100;dt=.02;
for k=1:3
 xx=x;cc=c;
 if k>1
  xx(3)=-.13;xx(4:5)=[.03;-.06];xx(13)=.4*P.flood.capacity_m3;xx(14)=P.flood.capacity_m3-xx(13);
  cc.pump_front=1;cc.pump_rear=1;
 end
 if k==3,xx(4:5)=[.28;-.08];xx(10:12)=[.03;-.02;.08];end
 for variant=1:2
  Q=P;Q.main_wings.integration.strip_enable=variant==2;Q.surface.foil_strip_enable=variant==2;
  state=xx;command=cc;X=zeros(numel(xx),N);L=zeros(6,N);
  for j=1:N
   [state,d]=auv_step(state,command,dt,Q,(j-1)*dt);command=d.command;Q.transition=d.transition_next;
   X(:,j)=state;L(:,j)=d.total_wrench_b+d.inertial_wrench_b;
  end
  traces{k,variant}=struct('state',X,'load',L);
 end
 a=traces{k,1};b=traces{k,2};D=a.state-b.state;
 rows(k,:)=[max(vecnorm(D(1:3,:))),rad2deg(max(vecnorm(D(4:6,:)))),max(vecnorm(D(7:9,:))),max(abs(D(13:14,:)),[],'all')];
 fprintf('LONG_RUN %s: position %.6g m, attitude %.6g deg, velocity %.6g m/s, volume %.6g m3\n',names{k},rows(k,:));
end
T=array2table(rows,'VariableNames',{'position_error_m','angle_error_deg','velocity_error_m_s','volume_error_m3'});
T=addvars(T,names','Before',1,'NewVariableNames','scenario');disp(T);
out=fullfile(root,'output','wing_strip_v14');save(fullfile(out,'long_run.mat'),'T','traces','N','dt');writetable(T,fullfile(out,'long_run.csv'));
assert(all(T.position_error_m<.05) && all(T.angle_error_deg<1),'V14:StripLongRun','Two-second trajectory error exceeds acceptance bound.');
end
