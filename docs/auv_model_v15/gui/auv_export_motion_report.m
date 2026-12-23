function report=auv_export_motion_report(source,output_dir)
% Export an actual GUI session snapshot; no resimulation, smoothing or decimation.
root=fileparts(fileparts(mfilename('fullpath')));
if nargin<1,source=fullfile(root,'output','当前运动测试.mat');end
if nargin<2,output_dir=fullfile(root,'output',['motion_report_' char(datetime('now','Format','yyyyMMdd_HHmmss'))]);end
assert(exist(source,'file')==2,'V15:MotionSource','Session file not found.');
loaded=load(source,'session');assert(isfield(loaded,'session'),'V15:MotionSource','No session in source file.');
session=loaded.session;h=session.history;t=h.time(:);X=h.state;P=session.parameters;N=numel(t);
assert(N>2 && size(X,2)==N && size(X,1)>=12 && all(isfinite(t)) && all(diff(t)>0),'V15:MotionSource','Invalid history time/state layout.');
if ~exist(output_dir,'dir'),mkdir(output_dir);end
snapshot=fullfile(output_dir,'original_session.mat');copyfile(source,snapshot);
% Exact recorded values, with explicit SI and degree columns for convenience.
T=table(t,'VariableNames',{'time_s'});dictionary={'time_s','仿真绝对时间','s','会话原始记录'};
state_keys={'x_m','y_m','z_m','roll_rad','pitch_rad','yaw_rad','u_m_s','v_m_s','w_m_s','p_rad_s','q_rad_s','r_rad_s','water_volume_m3','air_equivalent_volume_m3'};
state_labels={'位置X','位置Y','深度Z（NED向下）','横滚角','俯仰角','偏航角','艇体纵向速度u','艇体横向速度v','艇体垂向速度w','横滚角速度p','俯仰角速度q','偏航角速度r','舱水体积','气量等效体积（内部状态）'};
state_units={'m','m','m','rad','rad','rad','m/s','m/s','m/s','rad/s','rad/s','rad/s','m^3','m^3'};
if isfield(P.flood,'internal') && P.flood.internal.enable && size(X,1)>=18
 state_keys=[state_keys,{'cabin_displacement_m','cabin_relative_velocity_m_s','front_pump_flow_memory_m3_s','rear_pump_flow_memory_m3_s'}];
 state_labels=[state_labels,{'舱水纵向模态坐标','舱水模态坐标速度','前泵流量状态','后泵流量状态'}];
 state_units=[state_units,{'m','m/s','m^3/s','m^3/s'}];
end
for j=1:size(X,1)
 if j<=numel(state_keys),key=state_keys{j};label=state_labels{j};unit=state_units{j};else,key=sprintf('internal_state_%d',j);label=key;unit='internal';end
 add_column(key,X(j,:)',label,unit,'会话原始记录');
end
A=rad2deg(X(4:6,:));Omega=rad2deg(X(10:12,:));
for j=1:3
 key={'roll_deg','pitch_deg','yaw_deg'};add_column(key{j},A(j,:)',state_labels{j+3},'deg','原弧度记录换算');
 key={'p_deg_s','q_deg_s','r_deg_s'};add_column(key{j},Omega(j,:)',state_labels{j+9},'deg/s','原弧度记录换算');
end
waterline=P.buoy.waterline_depth;height=waterline-X(3,:);
% NED dz/dt from recorded attitude and body velocity; rise is positive upwards.
vertical=-sin(X(5,:)).*X(7,:)+cos(X(5,:)).*sin(X(4,:)).*X(8,:)+cos(X(5,:)).*cos(X(4,:)).*X(9,:);
add_column('height_above_water_m',height','参考点相对静水面高度（向上正）','m','水面高度减去原始Z');
add_column('rise_velocity_m_s',-vertical','惯性系上升速度（向上正）','m/s','原始姿态与艇体速度坐标变换');
add_column('body_speed_m_s',vecnorm(X(7:9,:))','艇体平移速度模','m/s','原始u/v/w合成');
command_keys={'fold_front_deg','fold_rear_deg','folding_prop_rpm','fixed_prop_rpm','rudder_deg','glide_rudder_deg','piston_front_m','piston_rear_m','main_flap_deg','side_wing_rotation_deg','pump_front','pump_rear','pump_front_enable','pump_rear_enable'};
command_labels={'前折叠角','后折叠角','下尾推转速','上尾推转速','垂直尾舵角','小尾舵角','前活塞行程','后活塞行程','襟翼角','侧翼转角','前泵流量指令','后泵流量指令','前泵启停','后泵启停'};
C=struct();
for j=1:numel(command_keys)
 key=command_keys{j};count=1;if strcmp(key,'main_flap_deg'),count=4;elseif strcmp(key,'side_wing_rotation_deg'),count=2;end
 values=nan(count,N);
 for k=1:min(N,numel(h.command))
  c=h.command{k};if isfield(c,key) && numel(c.(key))==count,values(:,k)=c.(key)(:);end
 end
 C.(key)=values;
 unit='1';if endsWith(key,'_deg'),unit='deg';elseif endsWith(key,'_rpm'),unit='rpm';elseif endsWith(key,'_m'),unit='m';end
 for k=1:count
  label=command_labels{j};suffix='';if count>1,suffix=sprintf('_%d',k);label=[label num2str(k)];end
  add_column(['cmd_' key suffix],values(k,:)',label,unit,'会话逐采样操纵记录');
 end
end
optional={'wrench','model_wrench','acceleration','water_mass_kg','pump_flows_m3_s','cabin_relative_wrench','cabin_modal_mass_kg','water_cg_b','hull_cg_b','prop_pair_lowered_enable',...
 'pump_air_fraction','pump_gas_memory','pump_priming','pump_air_flows_m3_s','vent_riser_enable'};
for j=1:numel(optional)
 key=optional{j};if ~isfield(h,key),continue;end
 values=h.(key);assert(size(values,2)==N,'V15:MotionSource','History field size mismatch.');
 for k=1:size(values,1)
  if strcmp(key,'water_mass_kg'),name=key;label='舱水质量';unit='kg';
  elseif strcmp(key,'pump_flows_m3_s'),name=sprintf('actual_pump_%d_L_min',k);label=sprintf('泵%d实际流量',k);unit='L/min';
  elseif strcmp(key,'cabin_modal_mass_kg'),name=key;label='纵向模态质量（原舱水内）';unit='kg';
  elseif strcmp(key,'water_cg_b'),name=sprintf('water_cg_%d_m',k);label=sprintf('水重心分量%d',k);unit='m';
  elseif strcmp(key,'hull_cg_b'),name=sprintf('hull_cg_%d_m',k);label=sprintf('艇身重心分量%d',k);unit='m';
  elseif strcmp(key,'prop_pair_lowered_enable'),name=key;label='双推进器整体下移开关';unit='0/1';
  elseif strcmp(key,'vent_riser_enable'),name=key;label='顶部通气孔升高80cm开关';unit='0/1';
  elseif any(strcmp(key,{'pump_air_fraction','pump_gas_memory','pump_priming'})),name=sprintf('%s_%d',key,k);label=sprintf('泵%d %s',k,key);unit='0~1';
  elseif strcmp(key,'pump_air_flows_m3_s'),name=sprintf('pump_%d_air_out_m3_s',k);label=sprintf('泵%d排气量（出口压力）',k);unit='m^3/s';
  elseif strcmp(key,'acceleration'),name=sprintf('acceleration_%d',k);label=sprintf('艇体加速度分量%d',k);unit='m/s^2';if k>3,unit='rad/s^2';end
  else,name=sprintf('%s_%d',key,k);label=sprintf('%s分量%d',key,k);unit='N';if k>3,unit='N*m';end;end
  v=values(k,:)';if strcmp(key,'pump_flows_m3_s'),v=60000*v;end
  add_column(name,v,label,unit,'会话原始记录（流量换算为L/min）');
 end
end
writetable(T,fullfile(output_dir,'motion_data.csv'),'Encoding','UTF-8');
D=cell2table(dictionary,'VariableNames',{'column','meaning','unit','source'});writetable(D,fullfile(output_dir,'column_dictionary.csv'),'Encoding','UTF-8');
rows=cell(width(T)-1,9);
for j=2:width(T)
 v=T{:,j};valid=v(isfinite(v));if isempty(valid),stats=nan(1,6);else,stats=[valid(1),valid(end),min(valid),max(valid),mean(valid),sqrt(mean(valid.^2))];end
 rows(j-1,:)=[{T.Properties.VariableNames{j},dictionary{j,3},numel(valid)},num2cell(stats)];
end
stats=cell2table(rows,'VariableNames',{'variable','unit','valid_samples','initial','final','min','max','mean','rms'});writetable(stats,fullfile(output_dir,'motion_statistics.csv'),'Encoding','UTF-8');
font='Microsoft YaHei';colors=[.05 .36 .54;.90 .37 .16;.04 .56 .49;.52 .35 .70;.63 .49 .12;.28 .45 .72];
files={};pdf=fullfile(output_dir,'全部运动曲线.pdf');if exist(pdf,'file'),delete(pdf);end
plot_count=0;window=max(t(1),t(end)-min(8,.4*(t(end)-t(1))));mask=t>=window;
plot_page('01_运动总览','本次测试 · 运动总览',...
 {X(7,:),height,A(2,:),[A(1,:);A(3,:)],-vertical,height},...
 {'前向速度','参考点离水面高度','俯仰角','横滚与偏航','惯性系上升速度','末段高度波动'},...
 {'m/s','m','°','°','m/s','m'},{{'u'},{'高度'},{'俯仰角'},{'横滚角','偏航角'},{'向上为正'},{'原始高度'}},6,mask);
plot_page('02_位置与轨迹状态','位置与高度 · 全采样记录',{X(1,:),X(2,:),X(3,:),height},...
 {'位置X','位置Y','NED深度Z','参考点相对水面高度'},{'m','m','m','m'},{{'X'},{'Y'},{'Z（向下正）'},{'高度（向上正）'}});
plot_page('03_姿态角','姿态角 · 大字号完整曲线',{A(1,:),A(2,:),A(3,:)},{'横滚角','俯仰角','偏航角'},{'°','°','°'},{{'横滚角'},{'俯仰角'},{'偏航角'}});
plot_page('04_平移速度','艇体系平移速度',{X(7,:),X(8,:),X(9,:),vecnorm(X(7:9,:))},{'纵向速度u','横向速度v','垂向速度w','平移速度模'},{'m/s','m/s','m/s','m/s'},{{'u'},{'v'},{'w（艇体向下正）'},{'速度模'}});
plot_page('05_转动速度','艇体系角速度',{Omega(1,:),Omega(2,:),Omega(3,:)},{'横滚角速度p','俯仰角速度q','偏航角速度r'},{'°/s','°/s','°/s'},{{'p'},{'q'},{'r'}});
load_titles={'纵向力Fx','横向力Fy','垂向力Fz','横滚力矩K','俯仰力矩M','偏航力矩N'};load_units={'N','N','N','N·m','N·m','N·m'};
for key={'wrench','model_wrench'}
 if isfield(h,key{1})
  if strcmp(key{1},'wrench'),base='06_外载荷';heading='六自由度外载荷 · 关于固定原点O';else,base='07_含惯性项总载荷';heading='六自由度总载荷 · 含惯性等效项';end
  plot_page(base,heading,num2cell(h.(key{1}),2)',load_titles,load_units,repmat({{}},1,6));
 end
end
if isfield(h,'acceleration')
 values=h.acceleration;values(4:6,:)=rad2deg(values(4:6,:));
 plot_page('08_六自由度加速度','艇体系瞬时加速度',num2cell(values,2)',{'纵向加速度','横向加速度','垂向加速度','横滚角加速度','俯仰角加速度','偏航角加速度'},...
 {'m/s²','m/s²','m/s²','°/s²','°/s²','°/s²'},repmat({{}},1,6));
end
plot_page('09_机构操纵记录','机构操纵 · 实际保存的逐采样输入',...
 {[C.fold_front_deg;C.fold_rear_deg],[C.folding_prop_rpm;C.fixed_prop_rpm],[C.rudder_deg;C.glide_rudder_deg],[C.piston_front_m;C.piston_rear_m],C.main_flap_deg,C.side_wing_rotation_deg},...
 {'前后折叠角','上下尾推进器转速','两种尾舵指令','前后活塞行程','四片主翼襟翼角','左右侧翼整翼转角'},...
 {'°','rpm','°','m','°','°'},{{'前机构','后机构'},{'下尾推','上尾推'},{'垂直尾舵','小尾舵'},{'前活塞','后活塞'},{'左前','右前','左后','右后'},{'左侧翼','右侧翼'}});
pump_values={[C.pump_front;C.pump_rear],[C.pump_front_enable;C.pump_rear_enable]};
pump_titles={'前后泵流量指令','前后泵启停'};pump_units={'0–1','0 / 1'};pump_legends={{'前泵','后泵'},{'前泵','后泵'}};
if isfield(h,'pump_flows_m3_s'),pump_values{end+1}=60000*h.pump_flows_m3_s;pump_titles{end+1}='前后泵实际流量';pump_units{end+1}='L/min';pump_legends{end+1}={'前泵','后泵'};end
if isfield(h,'water_mass_kg'),pump_values{end+1}=h.water_mass_kg;pump_titles{end+1}='舱水质量';pump_units{end+1}='kg';pump_legends{end+1}={'舱水'};end
if size(X,1)>=13,pump_values{end+1}=X(13,:)*1000;pump_titles{end+1}='舱水体积';pump_units{end+1}='L';pump_legends{end+1}={'舱水'};end
if size(X,1)>=14,pump_values{end+1}=X(14,:)*1000;pump_titles{end+1}='气量等效体积（内部状态）';pump_units{end+1}='L';pump_legends{end+1}={'内部气量状态'};end
plot_page('10_舱水与双泵','舱水与双泵 · 指令及实际响应',pump_values,pump_titles,pump_units,pump_legends);
% Spatial trajectories have their own axes; they are not mislabeled as time series.
f=new_figure('空间运动轨迹',4);tl=tiledlayout(f,1,2,'TileSpacing','compact','Padding','loose');
a=nexttile(tl);plot(a,X(1,:),X(3,:),'Color',colors(1,:),'LineWidth',2);style(a,'纵向轨迹X–Z','X [m]','Z [m]（向下正）');a.YDir='reverse';hold(a,'on');yline(a,waterline,'--','静水面','FontSize',16,'Color',colors(3,:));
a=nexttile(tl);plot(a,X(1,:),X(2,:),'Color',colors(3,:),'LineWidth',2);style(a,'水平轨迹X–Y','X [m]','Y [m]');
finish(f,tl,'11_空间轨迹','空间运动轨迹（坐标比例由各轴范围确定）');plot_count=plot_count+2;
report=struct('source',source,'samples',N,'start_time_s',t(1),'end_time_s',t(end),'median_sample_s',median(diff(t)),...
 'data_columns',width(T),'plot_panels',plot_count,'figure_pages',numel(files),'files',{files},'output_dir',output_dir,...
 'final_x_m',X(1,end),'final_z_m',X(3,end),'final_forward_m_s',X(7,end),'max_abs_pitch_deg',max(abs(A(2,:))));
save(fullfile(output_dir,'export_report.mat'),'report');
fid=fopen(fullfile(output_dir,'数据说明.md'),'w','n','UTF-8');closer=onCleanup(@()fclose(fid));
fprintf(fid,'# 本次运动测试数据与曲线\n\n来源：%s\n\n记录区间：%.3f–%.3f s；%d个采样，采样间隔中位数%.5f s。\n\n',source,t(1),t(end),N,median(diff(t)));
fprintf(fid,'共%d列数据、%d组曲线图、%d个子图。原始数据未平滑、未降采样，恒零曲线也保留。角度另提供度单位列，原弧度列保留；深度Z向下为正，高度为静水面Z减原始Z。\n\n',width(T),numel(files),plot_count);
fprintf(fid,'motion_data.csv为完整数据，column_dictionary.csv为列名/单位/来源对照，motion_statistics.csv为统计值；original_session.mat保留会话快照。全部运动曲线.pdf为矢量合订版，各图另有高清PNG与单页PDF。\n\n');
fprintf(fid,'外载荷与含惯性等效项总载荷分别绘图，不混用。原记录若缺值则CSV保留空缺、图中断线，不填零。泵指令与实际流量分别显示；内部气量等效体积按原状态记录，不等于额外可操纵输入。旧命令中的安装角、伸出开关和场景标签为兼容字段，不当作有效控制接口绘图。\n\n');
fprintf(fid,'这是用户保存时刻的会话快照，之后仍运行的新增采样不在本报告内。当前源会话的最后时间为%.3f s。\n',t(end));
disp(report);
    function add_column(key,value,label,unit,origin)
        T.(key)=value;dictionary(end+1,:)={key,label,unit,origin};
    end
    function f=new_figure(heading,n)
        rows=ceil(n/2);height_px=max(820,rows*350+160);
        f=figure('Visible','off','Color','white','Position',[30 30 1680 height_px],'Name',heading);
    end
    function plot_page(base,heading,values,titles,units,legends,zoom_index,zoom_mask)
        if nargin<7,zoom_index=0;zoom_mask=true(size(t));end
        keep=cellfun(@(v)any(isfinite(v),'all'),values);values=values(keep);titles=titles(keep);units=units(keep);legends=legends(keep);
        n=numel(values);if n==0,return;end
        f=new_figure(heading,n);clean=onCleanup(@()close(f));tl=tiledlayout(f,ceil(n/2),2,'TileSpacing','compact','Padding','loose');
        for ii=1:n
            a=nexttile(tl);hold(a,'on');v=values{ii};if isvector(v),v=reshape(v,1,[]);end
            idx=true(size(t));if ii==zoom_index,idx=zoom_mask;end
            for jj=1:size(v,1)
                color=colors(mod(jj-1,size(colors,1))+1,:);lines={'-','--',':','-.'};
                if startsWith(base,'09_') || (startsWith(base,'10_') && ii<=2)
                    stairs(a,t(idx),v(jj,idx),'LineWidth',1.9,'Color',color,'LineStyle',lines{1+mod(jj-1,4)});
                else
                    plot(a,t(idx),v(jj,idx),'LineWidth',1.9,'Color',color,'LineStyle',lines{1+mod(jj-1,4)});
                end
            end
            style(a,titles{ii},'时间 [s]',units{ii});xlim(a,[t(find(idx,1)),t(find(idx,1,'last'))]);
            if numel(legends{ii})>1,legend(a,legends{ii},'FontName',font,'FontSize',15,'Location','best','Box','off','NumColumns',min(2,numel(legends{ii})));end
            finite=v(:,idx);finite=finite(isfinite(finite));
            if ~isempty(finite) && max(finite)==min(finite),padding=max(.01,.05*abs(finite(1)));ylim(a,finite(1)+[-padding padding]);end
        end
        finish(f,tl,base,heading);plot_count=plot_count+n;
    end
    function style(a,heading,xlabel_text,ylabel_text)
        a.FontName=font;a.FontSize=18;a.LineWidth=.9;a.Box='off';a.TickDir='out';a.XColor=[.22 .27 .32];a.YColor=a.XColor;
        a.GridColor=[.65 .70 .74];a.GridAlpha=.18;grid(a,'on');a.Color='white';
        title(a,heading,'FontName',font,'FontSize',21,'FontWeight','bold','Color',[.08 .16 .23]);
        xlabel(a,xlabel_text,'FontName',font,'FontSize',18);ylabel(a,ylabel_text,'FontName',font,'FontSize',18);
    end
    function finish(f,tl,base,heading)
        title(tl,heading,'FontName',font,'FontSize',27,'FontWeight','bold','Color',[.06 .16 .24]);
        subtitle(tl,sprintf('仿真会话记录  |  %.2f–%.2f s  |  %d个完整采样  |  未平滑',t(1),t(end),N),'FontName',font,'FontSize',16,'Color',[.4 .45 .49]);
        drawnow;
        png=fullfile(output_dir,[base '.png']);single_pdf=fullfile(output_dir,[base '.pdf']);
        exportgraphics(f,png,'Resolution',190);exportgraphics(f,single_pdf,'ContentType','vector','BackgroundColor','white');
        exportgraphics(f,pdf,'ContentType','vector','BackgroundColor','white','Append',exist(pdf,'file')==2);
        files{end+1}=base;
        fprintf('MOTION_EXPORT %02d %s\n',numel(files),base);
        if strcmp(base,'11_空间轨迹'),close(f);end
    end
end
