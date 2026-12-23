function report=test_vent_surfacing()
% Reproduce full pumps / all other commands zero, including deep-water start.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.pump_front=1;c.pump_rear=1;
out=fullfile(root,'output','vent_surfacing');if ~exist(out,'dir'),mkdir(out);end
old=P;old.flood.vent.hull_top_enable=false;old=auv_parameters(old);
assert(norm(P.flood.vent.position_b(1:2)-old.flood.vent.position_b(1:2))==0);
assert(P.flood.vent.position_b(3)<old.flood.vent.position_b(3)-.05);
assert(isequal(P.flood.pumps,old.flood.pumps) && P.flood.capacity_m3==old.flood.capacity_m3);
manual=P;manual.flood.positions_user_override=true;manual.flood.vent.position_b=[-.4;.02;-.27];
manual=auv_parameters(manual);assert(isequal(manual.flood.vent.position_b,[-.4;.02;-.27]));
assert(abs(rad2deg(P.fold.delta_max)-50)<1e-10 && isequal(P.geom.main_wing_installation_deg,[4;4;4;4]));
[B,e]=auv_prepare_step_parameters(P);assert(~isempty(e.rhs_parameters),'New vent numeric ABI unavailable.');
native_error=0;
for pitch=[-.2 0 .2]
 x=auv_flood_initialize(zeros(12,1),P);x(5)=pitch;
 a=auv_force_context(x,c,P);x(3)=-a.normal'*P.flood.vent.position_b;
 x(13)=.8*P.flood.capacity_m3;x(14)=.2*P.flood.capacity_m3;x(17:18)=.004;
 ref=auv_dynamics_rhs(x,c,B,.2);Q=B;Q.execution=e;fast=auv_dynamics_rhs(x,c,Q,.2);
 native_error=max(native_error,norm(ref-fast,Inf));
 assert_model_equivalent(ref,fast,1e-7,1e-9,'vent_surfacing_native');
end
traces=cell(2,1);
for scenario=1:2
 Q=P;x=auv_flood_initialize(zeros(12,1),P);x(3)=P.model.initial_depth_m;if scenario==2,x(3)=.5;end
 trace=zeros(1201,10);trace(1,:)=sample(x,c,Q,0);
 for k=1:1200
  [x,d]=auv_step(x,c,.05,Q,(k-1)*.05);Q.transition=d.transition_next;
  trace(k+1,:)=sample(x,c,Q,k*.05);
  if mod(k,200)==0,fprintf('VENT_FIXED CASE %d T %.1f DEPTH %.5f AIR %.3f FILL %.4f PITCH %.3f\n',scenario,k*.05,trace(k+1,2),trace(k+1,3),trace(k+1,4),trace(k+1,7));end
 end
 assert(all(isfinite(trace),'all'));
 assert(all(trace(end-200:end,2)<0) && all(trace(end-200:end,3)>.9),...
  'V15:VentSurfacing','Opening did not remain exposed during the last 10 s.');
 assert(trace(end,4)<.9,'V15:VentDrain','Vent did not allow sustained net drainage.');
 traces{scenario}=trace;
 writetable(array2table(trace,'VariableNames',{'time_s','vent_depth_m','vent_air_fraction','fill_fraction','front_flow_L_min','rear_flow_L_min','pitch_deg','origin_depth_m','front_priming','rear_priming'}),fullfile(out,sprintf('fixed_case%d.csv',scenario)));
end
fig=figure('Visible','off');tiledlayout(2,1);nexttile;
baseline=readtable(fullfile(out,'baseline_case1.csv'));
plot(baseline.time_s,-100*baseline.vent_depth_m,'--','LineWidth',1.2);hold on;
plot(traces{1}(:,1),-100*traces{1}(:,2),'LineWidth',1.5);plot(traces{2}(:,1),-100*traces{2}(:,2),'LineWidth',1.2);
yline(0);grid on;ylabel('Opening above water / cm');legend('Previous geometry and initial state','Hull-top opening, 1 m start','Hull-top opening, 0.5 m start','Location','best');
title('Both pumps full; propellers, fold, pistons and flaps zero');
nexttile;plot(baseline.time_s,baseline.fill_fraction,'--','LineWidth',1.2);hold on;
plot(traces{1}(:,1),traces{1}(:,4),'LineWidth',1.5);plot(traces{2}(:,1),traces{2}(:,4),'LineWidth',1.2);
grid on;ylabel('Cabin water fraction');xlabel('Time / s');
exportgraphics(fig,fullfile(out,'vent_surfacing_comparison.png'),'Resolution',160);close(fig);
report=struct('passed',true,'old_vent_z_m',old.flood.vent.position_b(3),'new_vent_z_m',P.flood.vent.position_b(3),...
 'pump_parameters_unchanged',true,'manual_positions_preserved',true,'native_max_error',native_error,...
 'final_opening_height_m',[-traces{1}(end,2);-traces{2}(end,2)],'final_fill_fraction',[traces{1}(end,4);traces{2}(end,4)]);
save(fullfile(out,'checks.mat'),'report','traces');disp(report);
end
function row=sample(x,c,P,t)
f=auv_flood_system(x,c,P,t);
row=[t f.vent_depth_m f.vent_air_fraction x(13)/P.flood.capacity_m3 60000*f.pump_flows_m3_s' rad2deg(x(5)) x(3) f.pump_priming'];
end
