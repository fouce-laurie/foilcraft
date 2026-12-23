function report=test_gui_parameters()
% 实例化真实GUI：核对输入/滑块双向接线、状态表、诊断、几何与会话恢复。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','mechanism_validation_20261107');if ~exist(out,'dir'),mkdir(out);end
app=auv_maneuvering_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
app.figure.Visible='off';checks={};issues={};P=auv_parameters();
tags={'fold_front_deg','fold_rear_deg','folding_prop_rpm','fixed_prop_rpm',...
 'rudder_deg','piston_front_m','piston_rear_m',...
 'glide_rudder_deg','flap_1','flap_2','flap_3','flap_4',...
 'pump_front','pump_rear','side_wing_1','side_wing_2','pump_front_enable','pump_rear_enable'};
values=[22 22 1250 -850 8 .12 .18 -7 2 -3 4 -5 .6 .8 6 -7 1 0];
c=auv_command();
for k=1:numel(tags)
 if k>=9 && k<=12,c.main_flap_deg(k-8)=values(k);
 elseif k>=15 && k<=16,c.side_wing_rotation_deg(k-14)=values(k);
 else,c.(tags{k})=values(k);end
end
c.mode='underwater';app.set_command(c);
for k=1:numel(tags)
 h=findall(app.figure,'Tag',tags{k});check(numel(h)==1 && h.Value==values(k),['输入显示 ' tags{k}]);
 s=findall(app.figure,'Tag',[tags{k} '_slider']);
 check(numel(s)==1 && s.Value==values(k),['滑块显示 ' tags{k}]);
end
check(isequal(app.get_command(),auv_command(c)),'输入结构往返');
% 真实滑动事件：ValueChanging时源控件的Value尚未提交，应采用event.Value。
slide_values=[16 27 1420 -960 9 .15 .1 -8 3 -4 5 -6 .55 .75 7 -8 0 1];
for k=1:numel(tags)
 s=findall(app.figure,'Tag',[tags{k} '_slider']);event=struct('Value',slide_values(k));
 feval(s.ValueChangingFcn,s,event);cc=app.get_command();
 if k>=9 && k<=12,value=cc.main_flap_deg(k-8);
 elseif k>=15 && k<=16,value=cc.side_wing_rotation_deg(k-14);
 else,value=cc.(tags{k});end
 h=findall(app.figure,'Tag',tags{k});
 check(value==slide_values(k) && h.Value==value,['滑动实时接线 ' tags{k}]);
 if k<=2
  check(cc.fold_front_deg==slide_values(k) && cc.fold_rear_deg==slide_values(k),'折叠滑块前后同步');
 end
 feval(s.ValueChangedFcn,s,event);
 check(s.Value==slide_values(k),['滑动松开同步 ' tags{k}]);
end
s=findall(app.figure,'Tag','pump_front_enable_slider');
feval(s.ValueChangingFcn,s,struct('Value',.8));cc=app.get_command();
check(cc.pump_front_enable==1 && s.Value==1,'泵开关滑块取整');
s=findall(app.figure,'Tag','sample_period_slider');sample=findall(app.figure,'Tag','sample_period');
feval(s.ValueChangingFcn,s,struct('Value',.015));check(sample.Value==.015,'采样滑块实时同步');
sample.Value=.025;feval(sample.ValueChangedFcn,sample,[]);check(s.Value==.025,'采样数值反向同步');
% Removed controls must also stay absent when a legacy command is loaded.
app.set_command(c);
for removed={'foil_1','foil_2','foil_3','foil_4','glide_deploy','operating_mode'}
 check(isempty(findall(app.figure,'Tag',removed{1})),['已移除 ' removed{1}]);
 check(isempty(findall(app.figure,'Tag',[removed{1} '_slider'])),['已移除滑块 ' removed{1}]);
end
% 实际编辑回调及前后同步，不只验证API赋值。
h=findall(app.figure,'Tag','fold_rear_deg');h.Value=31;feval(h.ValueChangedFcn,h,[]);
cc=app.get_command();check(cc.fold_front_deg==31 && cc.fold_rear_deg==31,'后角编辑同步');
s=findall(app.figure,'Tag','fold_front_deg_slider');check(s.Value==31,'折叠数值反向同步滑块');
h=findall(app.figure,'Tag','flap_2');h.Value=4.5;feval(h.ValueChangedFcn,h,[]);
cc=app.get_command();check(cc.main_flap_deg(2)==4.5,'襟翼角编辑回调');
% 深水态：数据表与诊断必须来自同一当前模型。
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.4;app.set_state(x);
check_state(x);[~,d]=auv_force_moment(x,cc,P,0);
check_labels(d,P);snapshot('gui_submerged.png');
% 总参数更新同步到采样、质量、几何和水面。仅测试会话，不改默认参数。
Q=P;Q.geom.main_wing_installation_deg=[2;2;-1;-1];Q.model.sample_time=.01;Q.mass.hull=Q.mass.hull+2;
Q.fixed_prop.offset_from_folding_b=[0;0;-.22];Q.buoy.waterline_depth=.12;Q=auv_parameters(Q);
% 增大干质量会重算满舱中性容量；先设合法部分舱水，不能拿旧满舱体积越界测试显示。
x(13)=.4*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);app.set_state(x);
app.set_parameters(Q);sample=findall(app.figure,'Tag','sample_period');check(sample.Value==.01,'采样周期同步');
s=findall(app.figure,'Tag','sample_period_slider');check(s.Value==.01,'参数更新同步采样滑块');
x(3)=Q.buoy.waterline_depth-Q.flood.vent.position_b(3)-.03;
x(13)=.4*Q.flood.capacity_m3;x(14)=Q.flood.capacity_m3-x(13);app.set_state(x);
cc=app.get_command();[~,d]=auv_force_moment(x,cc,Q,0);check_labels(d,Q);
g=auv_geometry(cc,Q);upper=findall(app.figure,'Tag','fixed_tail_propeller');
check(norm([upper.XData;upper.YData;upper.ZData]-g.r_fixed_prop)<1e-12,'上尾推位置显示');
water=findall(app.figure,'Tag','water_surface');
check(~isempty(water) && max(abs(water.ZData-Q.buoy.waterline_depth))<1e-12,'水面高度随总参数显示');
snapshot('gui_surface.png');
% 保存/恢复包括当前状态、输入、参数和采样时间。
sessionfile=fullfile(out,'gui_test_session.mat');app.save_session(sessionfile);
saved=load(sessionfile,'session');app.set_command(auv_command());app.set_state(zeros(12,1));
app.load_session(sessionfile);check(isequal(app.get_command(),saved.session.command),'会话指令恢复');
check(norm(app.get_state()-saved.session.state)<1e-12,'会话状态恢复');
restoredP=app.get_parameters();check(isequal(restoredP.geom.main_wing_installation_deg,Q.geom.main_wing_installation_deg),'固定安装角会话恢复');
check(sample.Value==saved.session.sample_time,'会话采样时间恢复');check_state(saved.session.state);
s=findall(app.figure,'Tag','sample_period_slider');check(s.Value==sample.Value,'会话采样滑块恢复');
for k=1:numel(tags)
 h=findall(app.figure,'Tag',tags{k});s=findall(app.figure,'Tag',[tags{k} '_slider']);
 check(s.Value==h.Value,['会话滑块恢复 ' tags{k}]);
end
% A pre-change session has no fixed parameter; old live angles cannot restore it.
session=saved.session;session.parameters.geom=rmfield(session.parameters.geom,'main_wing_installation_deg');
session.command.foil_incidence_deg=[12;-9;7;-5];session.command.glide_deploy=0;
legacyfile=fullfile(out,'gui_test_legacy_controls.mat');save(legacyfile,'session');app.load_session(legacyfile);
legacyP=app.get_parameters();legacyC=app.get_command();legacyG=auv_geometry(legacyC,legacyP);
defaultP=auv_parameters();defaultG=auv_geometry(legacyC,defaultP);
check(isequal(legacyP.geom.main_wing_installation_deg,defaultP.geom.main_wing_installation_deg) && norm(legacyG.R_wfl-defaultG.R_wfl,'fro')<1e-12,'旧会话不恢复动态安装角');
app.load_session(sessionfile);
app.step();check(all(isfinite(app.get_state())) && abs(app.get_time()-.01)<1e-12,'GUI实际单步');
check_state(app.get_state());
% 追加内部状态的显示及关闭后的还原；合成零力模型只测试接线。
Q.cabin_retained.enable=true;Q.cabin_retained.model=@zero_model;Q.cabin_retained.state_count=1;
base_count=14+4*double(Q.flood.internal.enable)+4*double(Q.flood.two_phase.enable);
Q.cabin_retained.initial_state=.25;app.set_parameters(Q);check(numel(app.get_state())==base_count+1,'扩展剩余载荷状态');check_state(app.get_state());
Q.cabin_retained.enable=false;app.set_parameters(Q);check(numel(app.get_state())==base_count,'恢复物理状态维数');check_state(app.get_state());
report=struct('passed',isempty(issues),'checks',{checks},'issues',{issues});
save(fullfile(out,'gui_checks.mat'),'report');
fid=fopen(fullfile(out,'GUI参数显示检查.md'),'w','n','UTF-8');closer=onCleanup(@()fclose(fid)); %#ok<NASGU>
fprintf(fid,'# V14 GUI参数显示验证\n\n核对真实GUI控件、编辑回调、当前模型诊断、参数更新、会话恢复与实际单步。\n\n');
for k=1:numel(checks),fprintf(fid,'- %s\n',checks{k});end
if isempty(issues),fprintf(fid,'\n所有自动核对通过。图像见gui_submerged.png及gui_surface.png；物理总参数仍在auv_parameters.m，GUI现有18项是操纵输入，不是完整物理参数编辑器。\n');
else,fprintf(fid,'\n尚有问题：\n');for k=1:numel(issues),fprintf(fid,'- %s\n',issues{k});end,end
disp(report);assert(report.passed,'V14:GUIDisplay','GUI显示检查存在问题，见报告。');
 function check(ok,label)
  if ok,checks{end+1}=['PASS ' label];else,checks{end+1}=['FAIL ' label];issues{end+1}=label;end
 end
 function check_state(expected)
  initial=findall(app.figure,'Tag','initial_state');current=findall(app.figure,'Tag','current_state');
  visible=expected;if numel(visible)>=14,visible(14)=[];end
  check(~isempty(current) && isequal(current.Data,visible) && numel(current.RowName)==numel(visible),'当前状态表数值/行名');
  check(numel(initial.Data)==numel(initial.RowName),'初态表维数/行名');
 end
 function check_labels(detail,param)
  pi=detail.terms.pistons.detail;b=detail.buoyancy;f=detail.terms.internal_pump.detail;
  h=findall(app.figure,'Tag','piston_loads');
  check(contains(h.Text,sprintf('前 %.2f / 后 %.2f N',pi.front.upward_force_N,pi.rear.upward_force_N)),'活塞力显示');
  h=findall(app.figure,'Tag','buoyancy_summary');
  check(contains(h.Text,sprintf('%.2f',b.base_buoyancy_N)) && contains(h.Text,sprintf('%.1f%%',100*b.immersion)),'STL浮力与浸没率显示');
  check(contains(h.Text,sprintf('%.2f',b.effective_base_buoyancy_N)) && contains(h.Text,'有效'),'有效浮力显示');
  h=findall(app.figure,'Tag','flood_summary');
  check(contains(h.Text,sprintf('舱水 %.2f kg',f.water.mass_kg)) && ...
   contains(h.Text,sprintf('总重 %.2f kg',param.mass.declared_total+f.water.mass_kg)),'舱水与总质量显示');
  check(contains(h.Text,sprintf('%.1f / %.1f L/min',60000*f.pump_flows_m3_s)),'双泵流量显示');
 end
 function snapshot(name)
  app.figure.Visible='on';drawnow;exportapp(app.figure,fullfile(out,name));app.figure.Visible='off';
 end
end
function [tau,zdot]=zero_model(~,~,~,~,z,~)
tau=zeros(6,1);zdot=zeros(size(z));
end
