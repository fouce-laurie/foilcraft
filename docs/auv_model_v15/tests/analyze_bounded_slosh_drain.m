function reports=analyze_bounded_slosh_drain()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','bounded_slosh_vent80');if ~exist(out,'dir'),mkdir(out);end
P=auv_parameters();assert(~P.test.vertical_disturbance.enable && P.flood.internal.slosh_enable);
c=auv_command();c.pump_front=1;c.pump_rear=1;traces=cell(2,1);states=cell(2,1);reports=cell(2,1);
for scenario=1:2
 Q=P;Q.flood.vent.riser_enable=scenario==2;Q=auv_parameters(Q);
 x=auv_flood_initialize(zeros(12,1),Q);x(3)=Q.model.initial_depth_m;
 trace=zeros(601,12);X=zeros(22,601);X(:,1)=x;trace(1,:)=sample(x,Q,0);started=tic;
 for k=1:600
  [x,d]=auv_step(x,c,.1,Q,(k-1)*.1);Q.transition=d.transition_next;
  X(:,k+1)=x;trace(k+1,:)=sample(x,Q,k*.1);
  if mod(k,100)==0,fprintf('BOUNDED_DRAIN riser %d t %.1f pitch %.4f waterL %.4f vent %.4f shift %.5f limit %.5f\n',scenario==2,k*.1,trace(k+1,[3 4 5 6 7]));end
 end
 assert(all(isfinite(X),'all') && max(abs(trace(:,6))-trace(:,7))<1e-10);
 assert(max(abs(trace(:,3)))<20 && max(abs(trace(end-99:end,3)))<2,...
  'V15:DrainPitchRegression','Specified full-pump drain case developed excessive pitch.');
 reports{scenario}=struct('riser_enabled',scenario==2,'wall_s',toc(started),'max_abs_pitch_deg',max(abs(trace(:,3))),...
  'final_pitch_deg',trace(end,3),'final_water_L',trace(end,4),'final_vent_clearance_m',trace(end,5),...
  'last10_depth_range_m',range(trace(end-99:end,2)),'last10_pitch_range_deg',range(trace(end-99:end,3)),...
  'max_centroid_bound_excess_m',max(abs(trace(:,6))-trace(:,7)),...
  'final_flows_L_min',trace(end,8:9),'final_priming',trace(end,10:11),...
  'max_disturbance_N',max(abs(trace(:,12))));disp(reports{scenario});
 traces{scenario}=trace;states{scenario}=X;
 writetable(array2table(trace,'VariableNames',{'time_s','depth_m','pitch_deg','water_L','vent_clearance_m','water_cg_shift_m','water_cg_limit_m',...
  'front_flow_L_min','rear_flow_L_min','front_priming','rear_priming','external_disturbance_N'}),fullfile(out,sprintf('drain_riser_%d.csv',scenario==2)));
end
save(fullfile(out,'drain_checks.mat'),'reports','traces','states','P');
fig=figure('Visible','off');tiledlayout(3,1);
nexttile;plot(traces{1}(:,1),traces{1}(:,3),traces{2}(:,1),traces{2}(:,3));ylabel('Pitch / deg');grid on;legend('Base vent','Vent +0.8 m');
nexttile;plot(traces{1}(:,1),traces{1}(:,4),traces{2}(:,1),traces{2}(:,4));ylabel('Water / L');grid on;
nexttile;plot(traces{1}(:,1),traces{1}(:,5),traces{2}(:,1),traces{2}(:,5));ylabel('Vent clearance / m');xlabel('Time / s');grid on;
exportgraphics(fig,fullfile(out,'natural_drain_comparison.png'),'Resolution',150);close(fig);
 function row=sample(z,Q,t)
  f=auv_flood_system(z,c,Q,t);s=auv_cabin_longitudinal(z,Q);[~,external]=auv_force_external(z,c,Q,t);
  row=[t z(3) rad2deg(z(5)) 1000*z(13) -f.vent_depth_m f.water.center_b(1)-s.reference_center_b(1) s.centroid_limit_m ...
   60000*f.pump_flows_m3_s' f.pump_priming' external.vertical_force_n_N];
 end
end
