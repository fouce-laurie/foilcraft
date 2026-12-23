function report=test_gui_pump_thrust()
% Verify displayed forces against dynamics, including commands that cannot pump.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
app=auv_maneuvering_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
app.figure.Visible='off';P=app.get_parameters();
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;app.set_state(x);c=auv_command();
summary=findall(app.figure,'Tag','flood_summary');table=findall(app.figure,'Tag','monitor_water');
app.set_command(c);assert(contains(summary.Text,'流量指令为0'));
c.pump_front=1;c.pump_rear=1;app.set_command(c);
f=auv_flood_system(x,c,P,0);expected=P.env.rho*P.flood.pumps.rated_flow_m3_s.^2./(pi*(P.flood.pumps.outlet_diameters_m/2).^2);
assert(expected(1)>50 && expected(1)<60 && expected(2)>0 && expected(2)<expected(1));
assert(contains(summary.Text,sprintf('前 %.2f / 后 %.2f N',expected)));
assert(contains(summary.Text,'水下循环，有推力') && f.volume_rate_m3_s==0);
check_row('前泵艇体Z力（负向上）',-expected(1));check_row('后泵艇体Z力（负向上）',-expected(2));
check_row('双泵惯性系向上合力',sum(expected));
on=auv_dynamics_rhs(x,c,P,0);off=c;off.pump_front=0;off.pump_rear=0;
[base,d]=auv_dynamics_rhs(x,off,P,0);delta=d.matrices.M\f.momentum_wrench_b;
assert(norm(on(7:12)-base(7:12)-delta,Inf)<1e-11 && delta(3)<0 && delta(5)>0);
cg=d.matrices.rigid.center_of_gravity_b;
moment_cg=f.momentum_wrench_b(4:6)-cross(cg,f.momentum_wrench_b(1:3));
assert(moment_cg(2)>0); % Positive body-Y pitch raises the bow with NED axes.
assert(norm(d.total_wrench_b(1:3),Inf)<1e-9); % Hydrostatic forces at rest cancel.
Q=P;Q.model.compiled_kernels_enable=false;
[a,~]=auv_step(x,c,.02,P,0);[b,~]=auv_step(x,c,.02,Q,0);
assert(norm(a-b,Inf)<1e-8 && a(3)<x(3) && a(5)>x(5) && a(11)>0);
c.pump_front=.5;app.set_command(c);check_row('前泵艇体Z力（负向上）',-expected(1)/4);
c.pump_rear_enable=0;app.set_command(c);assert(contains(summary.Text,'后泵：开关关闭'));
x(4)=pi/3;app.set_state(x);f=auv_flood_system(x,c,P,0);
check_row('双泵惯性系向上合力',-cos(x(4))*f.momentum_wrench_b(3));
x(13)=0;x(14)=P.flood.capacity_m3;app.set_state(x);assert(contains(summary.Text,'空舱，无水可抽'));
x(4)=0;x(5)=.2;x(13)=P.flood.capacity_m3/2;x(14)=P.flood.capacity_m3/2;
app.set_state(x);assert(contains(summary.Text,'前泵：吸口未浸水'));
x(4:5)=0;x(13)=P.flood.capacity_m3;x(14)=0;app.set_state(x);
c.pump_rear_enable=1;c.pump_front=1;app.set_command(c);app.step();
report=struct('passed',true,'rated_force_each_N',expected,'full_water_pump_delta_wdot',delta(3),...
 'pump_moment_about_cg_Nm',moment_cg(2),'full_water_pump_delta_qdot',delta(5),...
 'compiled_step_max_error',norm(a-b,Inf));
out=fullfile(root,'output','pump_heave_v14');if ~exist(out,'dir'),mkdir(out);end
app.figure.Visible='on';drawnow;tabs=findall(app.figure,'Tag','monitor_tabs');
tabs.SelectedTab=findall(tabs,'Type','uitab','Title','舱水与双泵');drawnow;
exportapp(app.figure,fullfile(out,'pump_thrust_monitor.png'));
save(fullfile(out,'gui_pump_thrust_checks.mat'),'report');disp(report);
 function check_row(name,expected_value)
  row=find(strcmp(table.Data(:,1),name));assert(isscalar(row));
  assert(abs(str2double(table.Data{row,2})-expected_value)<=5.01e-5);
 end
end
