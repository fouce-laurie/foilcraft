function report=test_gui_v12_alignment()
% 核对V12对应显示口径、完整方程右端、历史曲线、会话兼容及实算时程截图。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','mechanism_validation_20261107');if ~exist(out,'dir'),mkdir(out);end
app=auv_maneuvering_gui();clean=onCleanup(@()app.close());app.figure.Visible='off'; %#ok<NASGU>
P=auv_parameters();x=auv_flood_initialize(zeros(12,1),P);x(3)=3;
x(4:6)=[.07;-.12;.1];x(7:12)=[.7;.03;.08;.01;-.02;.03];
x(13)=.5*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);
c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=900;c.main_flap_deg=[2;2;-1;-1];
app.set_command(c);app.set_state(x);[~,d]=auv_dynamics_rhs(x,c,P,0);
check_display(d,x);
h=app.get_history();assert(norm(h.model_wrench(:,1)-d.total_wrench_b-d.inertial_wrench_b)<1e-10);
assert(norm(h.wrench(:,1)-d.total_wrench_b)<1e-10); % 底层外载荷历史原字段不改义。
for k=1:2,app.step();end
check_curves(app.get_history());
% 新历史存取无损；旧会话缺少惯性等效项时保持未知，不能伪造旧值。
filename=fullfile(out,'gui_alignment_session.mat');app.save_session(filename);a=load(filename,'session');
app.load_session(filename);assert(isequaln(app.get_history(),a.session.history));
session=a.session;session.history=rmfield(session.history,{'model_wrench','acceleration','water_mass_kg','pump_flows_m3_s'});
legacy=fullfile(out,'gui_legacy_session.mat');save(legacy,'session');app.load_session(legacy);
h=app.get_history();assert(all(isnan(h.model_wrench(:,1:end-1)),'all') && all(isfinite(h.model_wrench(:,end))));
% 新参数未出现过的旧会话，恢复其旧物理口径；新会话保持当前重心简化开关。
session.parameters.flood=rmfield(session.parameters.flood,'preserve_dry_cg');
save(legacy,'session');app.load_session(legacy);
cgcheck=fullfile(out,'gui_cg_restore_check.mat');app.save_session(cgcheck);
restored=load(cgcheck,'session');assert(~restored.session.parameters.flood.preserve_dry_cg);
app.load_session(filename);
app.save_session(cgcheck);restored=load(cgcheck,'session');
assert(restored.session.parameters.flood.preserve_dry_cg);
% 关闭舱水后12维状态仍可显示，重新启用恢复14维。
Q=P;Q.flood.enable=false;app.set_parameters(Q);assert(numel(app.get_state())==12);
app.set_parameters(P);assert(numel(app.get_state())==14);
% 使用先前实算的3秒双桨轨迹制作可视复查快照，不重新模拟或人工造曲线。
data=load(fullfile(root,'output','motion_tests_20261107','twin_prop.mat'),'r');r=data.r;
if ~isfield(r.initial_parameters.buoy,'lookup_enable'),r.initial_parameters.buoy.lookup_enable=false;end
r.initial_parameters=auv_parameters(r.initial_parameters);
session=a.session;session.state=r.state(end,:)';session.initial_state=r.state(1,:)';
session.parameters=r.initial_parameters;session.command=r.initial_command;
session.time=r.time_s(end);session.sample_time=.05;
N=numel(r.time_s);history=struct('time',r.time_s','state',r.state',...
 'command',{repmat({r.initial_command},1,N)},'wrench',r.wrench_b',...
 'model_wrench',zeros(6,N),'acceleration',r.body_acceleration',...
 'water_mass_kg',P.env.rho*r.state(:,13)','pump_flows_m3_s',r.pump_flows_m3_s');
for k=1:N
 [~,dk]=auv_dynamics_rhs(r.state(k,:)',r.initial_command,r.initial_parameters,r.time_s(k));
 history.model_wrench(:,k)=dk.total_wrench_b+dk.inertial_wrench_b;
end
session.history=history;tracefile=fullfile(out,'gui_motion_session.mat');save(tracefile,'session');app.load_session(tracefile);
check_curves(app.get_history());
monitor=findall(app.figure,'Tag','monitor_tabs');plots=findall(app.figure,'Tag','history_tabs');
select_tab(monitor,'运动状态');select_tab(plots,'运动曲线');snapshot('gui_v12_aligned_motion.png');
select_tab(monitor,'受力分解');select_tab(plots,'六自由度载荷曲线');snapshot('gui_v12_aligned_loads.png');
select_tab(monitor,'重心与浮力');snapshot('gui_v12_aligned_centers.png');
select_tab(monitor,'舱水与双泵');select_tab(plots,'舱水与双泵曲线');snapshot('gui_v14_water.png');
select_tab(monitor,'推进与水翼');snapshot('gui_v12_aligned_foils.png');
report=struct('passed',true,'state_units_match_v12',true,'complete_rhs_loads',true,...
 'force_breakdown_closes',true,'curves_match_history',true,'legacy_unknowns_preserved',true,...
 'disabled_flood_12_states',true,'real_motion_screenshots',true);
save(fullfile(out,'gui_v12_alignment_checks.mat'),'report');disp(report);
 function check_display(diag,state)
  table=findall(app.figure,'Tag','monitor_six_dof');v=table.UserData;
  assert(norm(v.wrench-diag.total_wrench_b-diag.inertial_wrench_b)<1e-10);
  assert(norm(v.acceleration-diag.body_acceleration)<1e-12);
  pose=findall(app.figure,'Tag','monitor_state');velocity=findall(app.figure,'Tag','monitor_velocity');
  assert(norm(pose.UserData-[state(1:3);rad2deg(state(4:6))])<1e-12);
  assert(norm(velocity.UserData-[state(7:9);rad2deg(state(10:12))])<1e-12);
  force=findall(app.figure,'Tag','monitor_force_breakdown');v=force.UserData;
  row=find(strcmp(v.names,'模型总载荷'));assert(norm(v.wrenches(row,:)'-diag.total_wrench_b-diag.inertial_wrench_b)<1e-10);
  assert(norm(v.residual,Inf)<1e-8);
 end
 function check_curves(history)
  for k=1:6
   line=findall(app.figure,'Tag',sprintf('history_load_%d',k));
   assert(isequal(line.XData,history.time) && isequaln(line.YData,history.model_wrench(k,:)));
  end
  line=findall(app.figure,'Tag','history_pitch');assert(norm(line.YData-rad2deg(history.state(5,:)))<1e-12);
  line=findall(app.figure,'Tag','history_xz');assert(isequal(line.XData,history.state(1,:)) && isequal(line.YData,history.state(3,:)));
  line=findall(app.figure,'Tag','history_water_mass');assert(isequaln(line.YData,history.water_mass_kg));
  line=findall(app.figure,'Tag','history_front_pump');assert(isequaln(line.YData,60000*history.pump_flows_m3_s(1,:)));
 end
 function select_tab(group,title)
  children=group.Children;
  for j=1:numel(children),if strcmp(children(j).Title,title),group.SelectedTab=children(j);break;end,end
 end
 function snapshot(name)
  app.figure.Visible='on';drawnow;exportapp(app.figure,fullfile(out,name));app.figure.Visible='off';
 end
end
