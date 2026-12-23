function report=analyze_natural_drain()
% Natural pump drainage with no external test disturbance, over 120 model s.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();assert(~P.test.vertical_disturbance.enable);
c=auv_command();c.pump_front=1;c.pump_rear=1;x=auv_flood_initialize(zeros(12,1),P);x(3)=P.model.initial_depth_m;
trace=zeros(1201,17);trace(1,:)=sample(x,c,P,0);X=zeros(numel(x),1201);X(:,1)=x;started=tic;
for k=1:1200
 [x,d]=auv_step(x,c,.1,P,(k-1)*.1);P.transition=d.transition_next;X(:,k+1)=x;trace(k+1,:)=sample(x,c,P,k*.1);
 if mod(k,300)==0,fprintf('NATURAL_DRAIN t %.1f water_L %.4f z %.5f pitch %.4f flow %.4f %.4f priming %.5f %.5f\n',k*.1,trace(k+1,2),x(3),rad2deg(x(5)),trace(k+1,4:5),trace(k+1,10:11));end
end
last=trace(end-299:end,:);
report=struct('duration_s',120,'wall_s',toc(started),'final_water_L',1000*x(13),...
 'last30s_depth_range_m',range(last(:,3)),'last30s_pitch_range_deg',range(last(:,16)),...
 'final_inlet_air_fraction',trace(end,8:9),'final_priming',trace(end,10:11),...
 'final_pickup_wet_fraction',trace(end,6:7),'final_flow_L_min',trace(end,4:5),...
 'last30s_external_disturbance_N',max(abs(last(:,17))));
out=fullfile(root,'output','realtime_v15');if ~exist(out,'dir'),mkdir(out);end
save(fullfile(out,'natural_drain.mat'),'report','trace','X','P');
writetable(array2table(trace,'VariableNames',{'time_s','water_L','origin_depth_m','front_flow_L_min','rear_flow_L_min','front_pickup_wet','rear_pickup_wet','front_inlet_air','rear_inlet_air','front_priming','rear_priming','front_gas_memory','rear_gas_memory','vent_clearance_m','vertical_speed_m_s','pitch_deg','external_disturbance_N'}),fullfile(out,'natural_drain.csv'));
fig=figure('Visible','off');tiledlayout(3,1);nexttile;plot(trace(:,1),trace(:,2));ylabel('Water / L');grid on;
nexttile;plot(trace(:,1),trace(:,3));ylabel('Depth / m');grid on;title('No external vertical disturbance');
nexttile;plot(trace(:,1),trace(:,4:5));ylabel('Pump flow / L min^{-1}');xlabel('Time / s');grid on;legend('Front','Rear');
exportgraphics(fig,fullfile(out,'natural_drain.png'),'Resolution',160);close(fig);disp(report);
end
function row=sample(x,c,P,time)
f=auv_flood_system(x,c,P,time);[~,e]=auv_force_external(x,c,P,time);
row=[time 1000*x(13) x(3) 60000*f.pump_flows_m3_s' f.pickup_wet_fraction' f.pump_air_fraction' ...
 f.pump_priming' f.pump_gas_memory' -f.vent_depth_m x(9) rad2deg(x(5)) e.vertical_force_n_N];
end
