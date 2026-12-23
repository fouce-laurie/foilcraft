function report=run_vertical_disturbance_test(duration)
% Paired manual open-loop surface acceleration, identical inputs and initial state.
if nargin<1,duration=20;end
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','vertical_disturbance_v14');if ~exist(out,'dir'),mkdir(out);end
P=auv_parameters();c=auv_command();c.fold_front_deg=50;c.fold_rear_deg=50;
c.fixed_prop_rpm=1738;c.folding_prop_rpm=1738;
x0=auv_flood_initialize(zeros(12,1),P);x0(13)=0;x0(14)=P.flood.capacity_m3;x0(3)=0;
dt=.02;time=0:dt:duration;X=zeros(numel(x0),numel(time),2);force=zeros(numel(time),2);imm=zeros(numel(time),2);ratios=zeros(1,2);
for test=1:2
 Q=P;Q.test.vertical_disturbance.enable=(test==2);x=x0;X(:,1,test)=x;started=tic;
 for k=2:numel(time)
  [x,d]=auv_step(x,c,dt,Q,time(k-1));X(:,k,test)=x;
  force(k,test)=d.force_detail.terms.external.detail.vertical_force_n_N;imm(k,test)=d.buoyancy.immersion;
  assert(all(isfinite(x)));
 end
 ratios(test)=duration/toc(started);
 fprintf('VERTICAL_SURFACE_CASE %d finalZ %.6f minZ %.6f maxPitch %.4f maxU %.4f ratio %.3f\n',test,x(3),min(X(3,:,test)),max(abs(rad2deg(X(5,:,test)))),max(X(7,:,test)),ratios(test));
end
z_difference=X(3,:,2)-X(3,:,1);pitch_difference=rad2deg(X(5,:,2)-X(5,:,1));
assert(min(X(3,:,1))<x0(3)-.005 && min(X(3,:,2))<x0(3)-.005,'V14:DisturbanceRise','No initial surface rise in the paired test.');
assert(max(abs(z_difference))>1e-6 && max(force(:,2))>.99*P.test.vertical_disturbance.amplitude_N && min(force(:,2))<-.99*P.test.vertical_disturbance.amplitude_N);
fig=figure('Visible','off','Position',[40 40 1200 850]);clean=onCleanup(@()close(fig));
tiledlayout(3,2);
nexttile;plot(time,-X(3,:,1),time,-X(3,:,2));grid on;xlabel('Time [s]');ylabel('Height -Z [m]');legend('No disturbance','Vertical disturbance','Location','best');
nexttile;plot(time,force(:,2));grid on;xlabel('Time [s]');ylabel('Vertical force, down + [N]');
nexttile;plot(time,rad2deg(X(5,:,1)),time,rad2deg(X(5,:,2)));grid on;xlabel('Time [s]');ylabel('Pitch [deg]');
nexttile;plot(time,1000*z_difference);grid on;xlabel('Time [s]');ylabel('Z difference [mm]');
nexttile;plot(time,X(7,:,1),time,X(7,:,2));grid on;xlabel('Time [s]');ylabel('Forward speed [m/s]');
nexttile;plot(time,pitch_difference);grid on;xlabel('Time [s]');ylabel('Pitch difference [deg]');
exportgraphics(fig,fullfile(out,'surface_disturbance_comparison.png'),'Resolution',150);
report=struct('passed',true,'duration_s',duration,'amplitude_N',P.test.vertical_disturbance.amplitude_N,'period_s',P.test.vertical_disturbance.period_s,'max_depth_difference_m',max(abs(z_difference)),...
 'max_pitch_difference_deg',max(abs(pitch_difference)),'minimum_depth_m',squeeze(min(X(3,:,:),[],2)),...
 'final_depth_m',squeeze(X(3,end,:)),'real_time_ratios',ratios,'command',c,'initial_state',x0);disp(report);
save(fullfile(out,'surface_disturbance_comparison.mat'),'report','time','X','force','imm','P','c');
end
