function report=run_lateral_motion_tests()
% 检查左右对称工况的横向载荷、矩阵耦合和自由运动；不投影或清零状态。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','lateral_motion_tests_20261107');if ~exist(out,'dir'),mkdir(out);end
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
lat=[2 4 6];lon=[1 3 5];rows=[];term_peak=zeros(numel(P.dynamics.force_terms),3);
for depth=[5 0 -5]
 for angle=[0 27.5 50]
  for pitch=[-.25 0 .25]
   x(3)=depth;x(5)=pitch;x(7:12)=[1;0;.15;0;.1;0];
   c.fold_front_deg=angle;c.fold_rear_deg=angle;
   c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;
   c.pump_front=.7;c.pump_rear=.7;c.piston_front_m=.5*P.piston.stroke_max_m;c.piston_rear_m=.5*P.piston.stroke_max_m;
   c.foil_incidence_deg=[2;2;-1;-1];c.main_flap_deg=[3;3;1;1];
   [~,d]=auv_dynamics_rhs(x,c,P,0);A=d.matrices;
   rows(end+1,:)=[depth angle pitch d.total_wrench_b(lat)' d.body_acceleration(lat)' ...
       max(abs(A.M(lat,lon)),[],'all') max(abs(A.MA_dot(lat,lon)),[],'all') ...
       max(abs(d.inertial_wrench_b(lat)))]; %#ok<AGROW>
   for k=1:numel(P.dynamics.force_terms)
    w=d.force_detail.terms.(P.dynamics.force_terms(k).name).wrench_b;
    term_peak(k,:)=max(term_peak(k,:),abs(w(lat))');
   end
  end
 end
end
T=array2table(rows,'VariableNames',{'depth_m','fold_deg','pitch_rad','Y_N','K_Nm','N_Nm',...
 'v_dot','p_dot','r_dot','M_cross','MA_dot_cross','inertial_lateral'});
writetable(T,fullfile(out,'static_symmetry.csv'));
writetable(table({P.dynamics.force_terms.name}',term_peak(:,1),term_peak(:,2),term_peak(:,3),...
 'VariableNames',{'mechanism','max_Y_N','max_K_Nm','max_N_Nm'}),fullfile(out,'force_sources.csv'));
assert(max(abs(rows(:,4:6)),[],'all')<1e-8,'V14:LateralBias','对称工况存在横向载荷偏置。');
assert(max(abs(rows(:,7:9)),[],'all')<1e-8,'V14:LateralCoupling','对称工况存在横向加速度偏置。');
fprintf('STATIC symmetry: max wrench %.6e, acceleration %.6e\n',max(abs(rows(:,4:6)),[],'all'),max(abs(rows(:,7:9)),[],'all'));
% 非零横向状态的镜像检查，区分真实横向响应与固定方向偏置。
x(3)=3;x(4:6)=[.08;-.15;.12];x(7:12)=[.8;.03;.1;.02;-.04;.05];
c=auv_command();c.fold_front_deg=25;c.fold_rear_deg=25;c.rudder_deg=5;
cm=c;cm.rudder_deg=-c.rudder_deg;xm=x;xm([2 4 6 8 10 12])=-xm([2 4 6 8 10 12]);
[~,a]=auv_dynamics_rhs(x,c,P,0);[~,b]=auv_dynamics_rhs(xm,cm,P,0);
reflection=[1;-1;1;-1;1;-1];mirror_force_error=norm(b.total_wrench_b-reflection.*a.total_wrench_b,Inf);
mirror_acc_error=norm(b.body_acceleration-reflection.*a.body_acceleration,Inf);
fprintf('MIRROR wrench error %.6e, acceleration error %.6e\n',mirror_force_error,mirror_acc_error);
assert(mirror_force_error<1e-7 && mirror_acc_error<1e-7,'V14:MirrorBias','非零横向状态镜像不一致。');
% 已有五组真实积分时程，不重复积分。
old=fullfile(root,'output','motion_tests_20261107');files=dir(fullfile(old,'*.mat'));dynamic={};
allowed={'release','twin_prop','upper_prop','lower_prop','both_pistons'};
for k=1:numel(files)
 data=load(fullfile(old,files(k).name));
 if isfield(data,'r') && ismember(data.r.name,allowed),dynamic{end+1}=data.r;end %#ok<AGROW>
end
% 补充近水面与机构运动，仍采用默认5ms子步。
for k=1:2
 Q=P;cc=auv_command();xx=auv_flood_initialize(zeros(12,1),Q);xx(7)=.5;
 if k==1
  name='surface_symmetric';xx(3)=-P.flood.vent.position_b(3)-.03;
  xx(13)=.4*P.flood.capacity_m3;xx(14)=P.flood.capacity_m3-xx(13);
  cc.pump_front=1;cc.pump_rear=1;
 else
  name='fold_symmetric';xx(3)=3;Q=auv_plan_fold_motion(cc,50,1.5,Q);
 end
 initial_parameters=Q;initial_command=cc;
 duration=2;dt=.05;t=(0:dt:duration)';X=zeros(numel(t),14);W=zeros(numel(t),6);acc=W;
 for j=1:numel(t)
  if j==1,[~,d]=auv_dynamics_rhs(xx,cc,Q,0);
  else,[xx,d]=auv_step(xx,cc,dt,Q,t(j-1));cc=d.command;Q.transition=d.transition_next;end
  X(j,:)=xx';W(j,:)=d.total_wrench_b';acc(j,:)=d.body_acceleration';
  if mod(j-1,20)==0,fprintf('LATERAL %s %.2f/%.2f s\n',name,t(j),duration);end
 end
 r=struct('name',name,'time_s',t,'state',X,'wrench_b',W,'body_acceleration',acc,...
  'initial_parameters',initial_parameters,'initial_command',initial_command);
 dynamic{end+1}=r;save(fullfile(out,[name '.mat']),'r'); %#ok<AGROW>
end
n=numel(dynamic);names=cell(n,1);metrics=zeros(n,10);
fig=figure('Visible','off','Position',[0 0 1100 700]);clean=onCleanup(@()close(fig)); %#ok<NASGU>
tl=tiledlayout(fig,2,2);
for panel=1:4
 ax=nexttile(tl);hold(ax,'on');grid(ax,'on');
 for k=1:n
  r=dynamic{k};names{k}=r.name;X=r.state;W=r.wrench_b;
  metrics(k,:)=[r.time_s(end),max(abs(X(:,2))),max(abs(X(:,8))),max(abs(X(:,10))),max(abs(X(:,12))),...
   max(abs(W(:,2))),max(abs(W(:,4))),max(abs(W(:,6))),abs(trapz(r.time_s,W(:,2))),max(abs(X(:,4)))];
  if panel==1,y=X(:,2);titletext='Lateral displacement / m';
  elseif panel==2,y=X(:,8);titletext='Sway velocity / (m/s)';
  elseif panel==3,y=W(:,2);titletext='Total lateral force / N';
  else,y=X(:,[10 12]);titletext='Roll and yaw body rates / (rad/s)';end
  plot(ax,r.time_s,y,'DisplayName',r.name,'LineWidth',1.1);
 end
 title(ax,titletext);xlabel(ax,'Time / s');
end
legend(ax,'Location','eastoutside','Interpreter','none');exportgraphics(fig,fullfile(out,'lateral_history.png'),'Resolution',150);
summary=array2table(metrics,'VariableNames',{'duration_s','max_y_m','max_v_m_s','max_p_rad_s','max_r_rad_s',...
 'max_Y_N','max_K_Nm','max_N_Nm','abs_lateral_impulse_Ns','max_roll_rad'});summary=addvars(summary,names,'Before',1);
writetable(summary,fullfile(out,'dynamic_summary.csv'));disp(summary);
assert(max(metrics(:,2:8),[],'all')<1e-7,'V14:LateralDrift','对称运动出现超出舍入误差的横向响应。');
report=struct('passed',true,'static',T,'term_peak',term_peak,'mirror_force_error',mirror_force_error,...
 'mirror_acceleration_error',mirror_acc_error,'dynamic',summary);
save(fullfile(out,'lateral_results.mat'),'report','dynamic');
fid=fopen(fullfile(out,'横向累积测试报告.md'),'w','n','UTF-8');closer=onCleanup(@()fclose(fid)); %#ok<NASGU>
fprintf(fid,'# V14 横向累积测试\n\n27组左右对称静态工况：深度5/0/-5 m、折叠0/27.5/50°、俯仰-0.25/0/0.25 rad，并组合对称水翼、双桨、双泵和活塞输入。\n\n');
fprintf(fid,'最大侧向载荷分量(Y/K/N)：%.6e；最大横向加速度分量：%.6e。非零横向状态镜像载荷误差%.6e，加速度误差%.6e。\n\n',max(abs(rows(:,4:6)),[],'all'),max(abs(rows(:,7:9)),[],'all'),mirror_force_error,mirror_acc_error);
fprintf(fid,'| 工况 | 时长/s | 最大横移/m | 最大侧向速度/(m/s) | 最大Y/N | 侧向冲量绝对值/(N s) |\n|---|---|---|---|---|---|\n');
for k=1:n,fprintf(fid,'| %s | %.2f | %.6e | %.6e | %.6e | %.6e |\n',names{k},metrics(k,1:3),metrics(k,6),metrics(k,9));end
fprintf(fid,'\n上述工况未发现超出浮点舍入误差的固定横向偏置或横向累积。未清零横向状态或横向载荷。验证时长2—3 s，仅能说明本次筛查范围；不代表任意扰动下的长期横向稳定性，偏舵/不对称翼角产生横向力属于预期物理响应。\n');
end
