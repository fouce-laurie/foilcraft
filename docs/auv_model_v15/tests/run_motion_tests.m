function results=run_motion_tests(output_dir)
% V14短时开环运动测试：保留当前全部物理参数、零波高与默认5ms积分子步。
% 不是闭环航行/配平验证；输出可复查的状态、载荷、水量、边界及图形。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
if nargin<1,output_dir=fullfile(root,'output','motion_tests_20261107');end
if ~exist(output_dir,'dir'),mkdir(output_dir);end
P0=auv_parameters();c0=auv_command();c0.mode='underwater';
x0=auv_flood_initialize(zeros(12,1),P0);x0(3)=3;
surface=x0;surface(3)=P0.buoy.waterline_depth-P0.flood.vent.position_b(3)-.03;
surface(13)=.4*P0.flood.capacity_m3;surface(14)=P0.flood.capacity_m3-surface(13);
base=struct('name','','label','','duration',2,'P',P0,'command',c0,'state',x0);
cases=repmat(base,12,1);
cases(1).name='release';cases(1).label='水下零输入释放';cases(1).duration=3;
cases(2).name='twin_prop';cases(2).label='双桨同转速直推';cases(2).duration=3;
cases(2).command.fixed_prop_rpm=1200;cases(2).command.folding_prop_rpm=1200;
cases(3).name='upper_prop';cases(3).label='仅上尾推';cases(3).command.fixed_prop_rpm=1200;
cases(4).name='lower_prop';cases(4).label='仅下尾推';cases(4).command.folding_prop_rpm=1200;
cases(5).name='both_pistons';cases(5).label='双活塞满行程';
cases(5).command.piston_front_m=P0.piston.stroke_max_m;cases(5).command.piston_rear_m=P0.piston.stroke_max_m;
cases(6).name='front_piston';cases(6).label='仅前活塞满行程';cases(6).command.piston_front_m=P0.piston.stroke_max_m;
cases(7).name='submerged_pumps';cases(7).label='水下双泵循环';
cases(7).command.pump_front=1;cases(7).command.pump_rear=1;
cases(8).name='surface_release';cases(8).label='近水面部分舱水释放';cases(8).state=surface;
cases(9).name='surface_pumps';cases(9).label='近水面双泵排水';cases(9).state=surface;
cases(9).command.pump_front=1;cases(9).command.pump_rear=1;
cases(10).name='folding';cases(10).label='水下同步展开0至50度';cases(10).duration=3;
cases(10).P=auv_plan_fold_motion(c0,50,2,P0);
cases(11).name='vertical_rudder';cases(11).label='水下垂直舵15度';
cases(11).state(7)=.8;cases(11).command.rudder_deg=15;
cases(12).name='glide_rudder';cases(12).label='水面展开小尾舵10度';
cases(12).state=surface;cases(12).state(7)=.8;
cases(12).command.fold_front_deg=50;cases(12).command.fold_rear_deg=50;
cases(12).command.glide_deploy=1;cases(12).command.glide_rudder_deg=10;
sample=.05;results=cell(numel(cases),1);
for k=1:numel(cases)
 s=cases(k);P=s.P;c=s.command;x=s.state;
 N=round(s.duration/sample)+1;t=(0:N-1)'*sample;X=nan(N,numel(x));
 loads=nan(N,6);acc=nan(N,6);imm=nan(N,1);vent=nan(N,1);Q=nan(N,2);
 fold=nan(N,2);piston=nan(N,2);thrust=nan(N,2);pressure=nan(N,1);
 actual=0;failure='';initial_matrices=[];clock=tic;
 fprintf('START %02d/%02d %s\n',k,numel(cases),s.name);
 for j=1:N
  try
   if j==1
    [~,d]=auv_dynamics_rhs(x,c,P,0);initial_matrices=d.matrices;
   else
    [next,d]=auv_step(x,c,sample,P,t(j-1));
    x=next;c=d.command;P.transition=d.transition_next;
   end
   assert(norm(x(7:9))<30 && norm(x(10:12))<30,'V14:MotionRunaway','速度/角速度超出本次筛查上限。');
   X(j,:)=x';loads(j,:)=d.total_wrench_b';acc(j,:)=d.body_acceleration';
   imm(j)=d.buoyancy.immersion;vent(j)=d.flood.vent_air_fraction;
   Q(j,:)=d.flood.pump_flows_m3_s';pressure(j)=d.flood.air_pressure_Pa;
   fold(j,:)=[c.fold_front_deg,c.fold_rear_deg];
   pd=d.force_detail.terms.pistons.detail;
   piston(j,:)=[pd.front.upward_force_N,pd.rear.upward_force_N];
   pr=d.force_detail.terms.propellers.detail;
   thrust(j,:)=[pr.fixed.thrust_N,pr.folding.thrust_N];actual=j;
  catch err
   failure=sprintf('%s: %s',err.identifier,err.message);break;
  end
  if mod(j-1,20)==0 && j>1,fprintf('PROGRESS %s %.2f/%.2f s\n',s.name,t(j),s.duration);end
 end
 keep=1:actual;
 r=struct('name',s.name,'label',s.label,'requested_duration_s',s.duration,...
  'time_s',t(keep),'state',X(keep,:),'wrench_b',loads(keep,:),'body_acceleration',acc(keep,:),...
  'immersion',imm(keep),'vent_air_fraction',vent(keep),'pump_flows_m3_s',Q(keep,:),...
  'fold_deg',fold(keep,:),'piston_forces_N',piston(keep,:),'prop_thrust_N',thrust(keep,:),...
  'air_pressure_Pa',pressure(keep),'initial_matrices',initial_matrices,...
  'initial_parameters',s.P,'initial_command',s.command,'failure',failure,'wall_seconds',toc(clock));
 results{k}=r;
 save(fullfile(output_dir,[s.name '.mat']),'r');
 names={'time_s','x_m','y_m','z_down_m','roll_rad','pitch_rad','yaw_rad',...
   'u_m_s','v_m_s','w_m_s','p_rad_s','q_rad_s','r_rad_s','water_m3','air_equiv_m3',...
   'hull_wet_fraction','vent_air_fraction','pump_front_m3_s','pump_rear_m3_s',...
   'fold_front_deg','fold_rear_deg','piston_front_N','piston_rear_N','upper_thrust_N','lower_thrust_N','air_pressure_Pa'};
 data=[r.time_s,r.state,r.immersion,r.vent_air_fraction,r.pump_flows_m3_s,...
  r.fold_deg,r.piston_forces_N,r.prop_thrust_N,r.air_pressure_Pa];
 writetable(array2table(data,'VariableNames',names),fullfile(output_dir,[s.name '.csv']));
 if isempty(failure),fprintf('DONE %s %.2f s model / %.1f s wall\n',s.name,r.time_s(end),r.wall_seconds);
 else,fprintf('FAILED %s at %.3f s: %s\n',s.name,max([0;r.time_s]),failure);end
 save(fullfile(output_dir,'motion_results.mat'),'results','cases','sample');
end
write_summary(results,output_dir,P0);
plot_results(results,output_dir);
end

function write_summary(results,out,P)
n=numel(results);name=cell(n,1);label=name;failure=name;elapsed=zeros(n,1);
delta=zeros(n,3);speed=zeros(n,1);pitch=zeros(n,1);yaw=zeros(n,1);water=zeros(n,1);roll=zeros(n,1);
for k=1:n
 r=results{k};name{k}=r.name;label{k}=r.label;failure{k}=r.failure;
 if isempty(r.time_s),continue;end
 elapsed(k)=r.time_s(end);delta(k,:)=r.state(end,1:3)-r.state(1,1:3);
 speed(k)=max(vecnorm(r.state(:,7:9),2,2));
 roll(k)=max(abs(rad2deg(r.state(:,4))));pitch(k)=max(abs(rad2deg(r.state(:,5))));
 yaw(k)=rad2deg(r.state(end,6)-r.state(1,6));water(k)=P.env.rho*(r.state(1,13)-r.state(end,13));
end
T=table(name,label,elapsed,delta(:,1),delta(:,2),delta(:,3),speed,roll,pitch,yaw,water,failure,...
 'VariableNames',{'case_name','label','duration_s','dx_m','dy_m','dz_down_m','max_speed_m_s',...
 'max_abs_roll_deg','max_abs_pitch_deg','delta_yaw_deg','net_water_removed_kg','failure'});
writetable(T,fullfile(out,'summary.csv'));disp(T);
fid=fopen(fullfile(out,'运动测试报告.md'),'w','n','UTF-8');closer=onCleanup(@()fclose(fid)); %#ok<NASGU>
fprintf(fid,'# V14 短时开环运动测试\n\n日期：2026-11-07。\n\n');
fprintf(fid,'使用当前默认物理参数、零波高、零海流，内部RK4最大子步%.4g s，输出间隔0.05 s。各场景2—3 s，未使用自动配平或闭环控制；不能据此认定长期稳定性。内部晃荡/内壁冲击模型尚缺数据，保持默认关闭。\n\n',P.model.maximum_rk4_step);
fprintf(fid,'| 工况 | 完成/s | Δx/m | Δz向下/m | 最大速度/(m/s) | 最大俯仰/° | 净排水/kg | 状态 |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n');
for k=1:n
 status='完成';if ~isempty(failure{k}),status=failure{k};end
 fprintf(fid,'| %s | %.2f | %.4f | %.4f | %.4f | %.2f | %.5f | %s |\n',label{k},elapsed(k),delta(k,1),delta(k,3),speed(k),pitch(k),water(k),status);
end
fprintf(fid,'\n当前默认进排水保持干艇重心，初始收起满舱零输入的静水合力与力矩均接近零；进排水仍改变质量和惯量。NED深度向下为正；净排水可因再进水成为负值。上下尾推差动主要改变俯仰力矩，不能当作左右差动转向；执行器响应应与零输入基准对照。\n\n');
fprintf(fid,'每工况提供CSV和MAT原始时程，motion_results.mat保留参数、指令、载荷和初始矩阵。图形见motion_overview.png与boundary_history.png。\n');
end

function plot_results(results,out)
fig=figure('Visible','off','Position',[0 0 1400 850]);clean=onCleanup(@()close(fig)); %#ok<NASGU>
tl=tiledlayout(fig,2,3,'TileSpacing','compact');
for panel=1:6
 ax=nexttile(tl);hold(ax,'on');grid(ax,'on');
 for k=1:numel(results)
  r=results{k};if isempty(r.time_s),continue;end
  switch panel
   case 1,y=r.state(:,1)-r.state(1,1);title_text='Forward displacement / m';
   case 2,y=r.state(:,3)-r.state(1,3);title_text='Depth change (+down) / m';
   case 3,y=rad2deg(r.state(:,5));title_text='Pitch / deg';
   case 4,y=vecnorm(r.state(:,7:9),2,2);title_text='Body speed / (m/s)';
   case 5,y=rad2deg(r.state(:,6));title_text='Yaw / deg';
   case 6,y=r.initial_parameters.env.rho*r.state(:,13);title_text='Cabin water / kg';
  end
  plot(ax,r.time_s,y,'DisplayName',r.name,'LineWidth',1.1);
 end
 title(ax,title_text);xlabel(ax,'Time / s');
end
lg=legend(ax,'Location','eastoutside','Interpreter','none');lg.Layout.Tile='east';
exportgraphics(fig,fullfile(out,'motion_overview.png'),'Resolution',160);
fig2=figure('Visible','off','Position',[0 0 1200 700]);clean2=onCleanup(@()close(fig2)); %#ok<NASGU>
tl2=tiledlayout(fig2,2,2);
for panel=1:4
 ax=nexttile(tl2);hold(ax,'on');grid(ax,'on');
 for k=[7,8,9,10,12]
  r=results{k};if isempty(r.time_s),continue;end
  switch panel
   case 1,y=r.immersion;title_text='Hull wet volume fraction';
   case 2,y=r.vent_air_fraction;title_text='Vent air access fraction';
   case 3,y=60000*sum(r.pump_flows_m3_s,2);title_text='Total pump flow / (L/min)';
   case 4,y=r.fold_deg(:,1);title_text='Common fold angle / deg';
  end
  plot(ax,r.time_s,y,'DisplayName',r.name,'LineWidth',1.3);
 end
 title(ax,title_text);xlabel(ax,'Time / s');
end
lg=legend(ax,'Location','eastoutside','Interpreter','none');lg.Layout.Tile='east';
exportgraphics(fig2,fullfile(out,'boundary_history.png'),'Resolution',160);
end
