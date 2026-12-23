function report=run_cabin_momentum_validation()
% Replays actual manual inputs and audits the new physics; never adjusts them.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','cabin_momentum_v14');if ~exist(out,'dir'),mkdir(out);end
raw=load(fullfile(root,'output','当前运动测试.mat'),'session');h=raw.session.history;
P=auv_parameters();Q=P;Q.flood.two_phase.enable=false;Q.flood.internal.enable=false;Q.flood.preserve_dry_cg=true;Q=auv_parameters(Q);
sets={Q,P};labels={'旧准静态模型','纵向舱水与排水惯性'};
t=h.time;N=numel(t);runs=cell(1,2);ratios=zeros(1,2);wall=zeros(1,2);max_modal=zeros(1,2);
for test=1:2
 A=sets{test};x=auv_flood_initialize(h.state(:,1),A);X=zeros(numel(x),N);X(:,1)=x;
 flows=zeros(2,N);water=zeros(1,N);cg=zeros(3,N);moment=zeros(1,N);modal=zeros(1,N);residual=0;
 % Exclude one-time table/DLL setup from the steady compute-speed measure.
 auv_step(x,auv_command(h.command{1}),.02,A,0);started=tic;
 for k=2:N
  c=auv_command(h.command{k-1});[x,d]=auv_step(x,c,t(k)-t(k-1),A,t(k-1));
  A.transition=d.transition_next;X(:,k)=x;flows(:,k)=d.flood.pump_flows_m3_s;
  water(k)=d.flood.water.mass_kg;cg(:,k)=d.flood.water.center_b;
  if isfield(d,'cabin_longitudinal')
   moment(k)=d.cabin_longitudinal.reaction_wrench_b(5);modal(k)=d.cabin_longitudinal.mass_kg;
   residual=max(residual,d.cabin_longitudinal.acceleration_residual);
  end
  assert(all(isfinite(x)) && x(13)>=0 && x(13)<=P.flood.capacity_m3 && x(14)>=0);
 end
 wall(test)=toc(started);ratios(test)=t(end)/wall(test);max_modal(test)=max(modal);
 water(1)=P.env.rho*X(13,1);
 runs{test}=struct('state',X,'flow_m3_s',flows,'water_mass_kg',water,'water_cg_b',cg,...
  'relative_pitch_moment_Nm',moment,'modal_mass_kg',modal,'coupling_residual',residual);
 fprintf('CABIN_REPLAY %d ratio=%.3f pitch=[%.3f,%.3f] z=%.4f u=%.4f maxXi=%.4f residual=%.3g\n',...
  test,ratios(test),min(rad2deg(X(5,:))),max(rad2deg(X(5,:))),x(3),x(7),max(abs(X(min(15,size(X,1)),:))),residual);
end
% Step-size convergence at a state with internal velocity and two active pumps.
y=auv_flood_initialize(zeros(12,1),P);y(3)=.4;y(13)=.5*P.flood.capacity_m3;y(14)=P.flood.capacity_m3-y(13);
y(15)=.12;y(16)=.05;y(7)=1;c=auv_command();c.pump_front=1;c.pump_rear=1;
a=y;b=y;small=P;small.model.maximum_rk4_step=P.model.maximum_rk4_step/2;
for k=1:50
 [a,da]=auv_step(a,c,.02,P,(k-1)*.02);P.transition=da.transition_next;
 [b,db]=auv_step(b,c,.02,small,(k-1)*.02);small.transition=db.transition_next;
end
step_error=norm(a-b,Inf);assert(step_error<1e-3,'V14:CabinConvergence','Step convergence %.6g',step_error);
report=struct('passed',true,'duration_s',t(end),'real_time_ratios',ratios,'wall_seconds',wall,...
 'step_halving_max_state_error',step_error,'max_modal_mass_kg',max_modal,'parameters',P.flood.internal);
save(fullfile(out,'validation.mat'),'report','t','runs','sets');
fig=figure('Visible','off','Position',[30 30 1550 1050],'Color','w');clean=onCleanup(@()close(fig));
tl=tiledlayout(3,2,'TileSpacing','compact','Padding','compact');title(tl,'舱水内部运动与排水惯性：同一组手动输入','FontSize',23,'FontWeight','bold');
nexttile;hold on;for j=1:2,plot(t,rad2deg(runs{j}.state(5,:)),'LineWidth',1.7);end;ylabel('俯仰角 [°]');legend(labels,'Location','best');
nexttile;hold on;for j=1:2,plot(t,-runs{j}.state(3,:),'LineWidth',1.7);end;ylabel('参考点高度 −Z [m]');
nexttile;hold on;for j=1:2,plot(t,runs{j}.state(7,:),'LineWidth',1.7);end;ylabel('纵向速度 [m/s]');
nexttile;plot(t,runs{2}.state(15,:),'LineWidth',1.7);ylabel('舱水纵向偏移 ξ [m]');
nexttile;plot(t,60000*runs{2}.flow_m3_s,'LineWidth',1.7);ylabel('实际流量 [L/min]');legend('前泵','后泵','Location','best');
nexttile;plot(t,runs{2}.relative_pitch_moment_Nm,'LineWidth',1.7);ylabel('内部运动耦合俯仰矩 [N·m]');
axes_all=findall(fig,'Type','axes');for j=1:numel(axes_all),set(axes_all(j),'FontSize',16,'FontName','Microsoft YaHei');grid(axes_all(j),'on');xlabel(axes_all(j),'时间 [s]');end
exportgraphics(fig,fullfile(out,'cabin_momentum_comparison.png'),'Resolution',170);
disp(report);
end
