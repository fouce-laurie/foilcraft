function report=run_cabin_sensitivity()
% Independent one-parameter changes around a common half-filled manual case.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.pump_front=1;c.pump_rear=1;
x=auv_flood_initialize(zeros(12,1),P);x(3)=.4;x(13)=.5*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);
x(15)=.12;x(16)=.05;x(7)=1;
names={'baseline','damping_low','damping_high','response_fast','response_slow','head_low','head_high'};
rows=cell(numel(names),9);
for test=1:numel(names)
 Q=P;
 switch test
  case 2,Q.flood.internal.damping_ratio=.15;
  case 3,Q.flood.internal.damping_ratio=.60;
  case 4,Q.flood.internal.pump_response_s=[.125;.125];
  case 5,Q.flood.internal.pump_response_s=[.5;.5];
  case 6,Q.flood.internal.pump_head_m=[4;4];
  case 7,Q.flood.internal.pump_head_m=[12;12];
 end
 y=x;peak=abs(y(15));pitch=abs(rad2deg(y(5)));Q=auv_parameters(Q);
 for k=1:100
  [y,d]=auv_step(y,c,.02,Q,(k-1)*.02);Q.transition=d.transition_next;
  assert(all(isfinite(y)));peak=max(peak,abs(y(15)));pitch=max(pitch,abs(rad2deg(y(5))));
 end
 rows(test,:)={names{test},Q.flood.internal.damping_ratio,Q.flood.internal.pump_response_s(1),...
  Q.flood.internal.pump_head_m(1),peak,pitch,y(3),60000*d.flood.pump_flows_m3_s(1),60000*d.flood.pump_flows_m3_s(2)};
end
T=cell2table(rows,'VariableNames',{'case_name','damping_ratio','pump_response_s','pump_head_m',...
 'max_abs_xi_m','max_abs_pitch_deg','final_depth_m','front_flow_L_min','rear_flow_L_min'});
writetable(T,fullfile(root,'output','cabin_momentum_v14','sensitivity.csv'),'Encoding','UTF-8');
report=struct('passed',true,'cases',T);save(fullfile(root,'output','cabin_momentum_v14','sensitivity.mat'),'report');disp(T);
end
