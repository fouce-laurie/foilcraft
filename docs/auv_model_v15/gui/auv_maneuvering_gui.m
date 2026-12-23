function app=auv_maneuvering_gui()
% V15 操纵输入、六自由度运行与构型/载荷诊断。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root,'-begin');auv_v15_prepare_paths();
P=auv_parameters();
command=auv_command();body_initial=zeros(12,1);body_initial(3)=P.model.initial_depth_m;
state=auv_flood_initialize(body_initial,P);elapsed=0;
applied_initial_state=state;applied_transition=P.transition;
history=struct('time',0,'state',state,'command',{{command}},'wrench',zeros(6,1));
cached_diagnostics=[];cached_key={};
fig=uifigure('Name','折叠水翼航行器 V15 仿真','Position',[35 40 1700 960],'CloseRequestFcn',@close_app);
layout=uigridlayout(fig,[3 3]);layout.RowHeight={62,'2x','1x'};layout.ColumnWidth={330,'1x',600};
layout.Padding=[8 8 8 8];layout.RowSpacing=8;layout.ColumnSpacing=8;
header=uigridlayout(layout,[1 5],'Padding',[0 0 0 0]);header.Layout.Row=1;header.Layout.Column=[1 3];
panel=uipanel(layout,'Title','参数与仿真控制');panel.Layout.Row=2;panel.Layout.Column=1;
left_grid=uigridlayout(panel,[4 1],'RowHeight',{30,30,'1x',158},'Padding',[0 0 0 0]);
prop_pair_switch=uicheckbox(left_grid,'Text','双推进器整体下移（上推到原下推位）',...
    'Value',P.layout.prop_pair_lowered_enable,'Tag','prop_pair_lowered_enable',...
    'ValueChangedFcn',@(source,event)set_prop_pair_lowered(source.Value));
prop_pair_switch.Layout.Row=1;
prop_pair_switch.Tooltip='沿艇体向下整体平移一组间距，保持相对位置和推力轴方向；关闭恢复原位。';
vent_riser_switch=uicheckbox(left_grid,'Text','顶部通气孔升高80 cm',...
    'Value',P.flood.vent.riser_enable,'Tag','vent_riser_enable',...
    'ValueChangedFcn',@(source,event)set_vent_riser(source.Value));
vent_riser_switch.Layout.Row=2;
vent_riser_switch.Tooltip='沿艇体向上抬高通气孔0.8 m，前后位置不变；运行中可切换，关闭恢复基准口位。';
controls=uigridlayout(left_grid,[38 2]);controls.RowHeight=[repmat({28,24},1,18),{28,24}];
controls.Layout.Row=3;
controls.ColumnWidth={175,'1x'};controls.Scrollable='on';controls.RowSpacing=3;
labels={'前折叠角 [°]','后折叠角 [°]','下尾推转速 [rpm]','上尾推转速 [rpm]',...
    '尾舵指令 [°]','前活塞行程 [m]','后活塞行程 [m]','小尾舵角 [°]',...
    '左前襟翼/均值 [°]','右前襟翼/均值 [°]','左后襟翼/均值 [°]','右后襟翼/均值 [°]',...
    '前泵流量指令 [0~1]','后泵流量指令 [0~1]','左侧翼整翼转角 [°]','右侧翼整翼转角 [°]',...
    '前泵启停 [0/1]','后泵启停 [0/1]'};
fields={'fold_front_deg','fold_rear_deg','folding_prop_rpm','fixed_prop_rpm',...
    'rudder_deg','piston_front_m','piston_rear_m','glide_rudder_deg',...
    'flap_1','flap_2','flap_3','flap_4','pump_front','pump_rear','side_wing_1','side_wing_2',...
    'pump_front_enable','pump_rear_enable'};
edits=gobjects(numel(labels),1);sliders=gobjects(numel(labels),1);
for j=1:numel(labels)
    label=uilabel(controls,'Text',labels{j});label.Layout.Row=2*j-1;label.Layout.Column=1;
    limits=[-Inf Inf];
    if j<=2,limits=rad2deg([P.fold.delta_min P.fold.delta_max]);elseif j==6 || j==7,limits=[0 P.piston.stroke_max_m];end
    if j==13 || j==14 || j>=17,limits=[0 1];end
    initial_value=0;if j>=17,initial_value=1;end
    edits(j)=uieditfield(controls,'numeric','Value',initial_value,'Limits',limits,...
        'Tag',fields{j},'ValueChangedFcn',@change_command);
    edits(j).Layout.Row=2*j-1;edits(j).Layout.Column=2;
    sliders(j)=uislider(controls,'Limits',slider_limits(j),'Value',initial_value,...
        'MajorTicks',[],'MinorTicks',[],'Tag',[fields{j} '_slider'],...
        'ValueChangingFcn',@(source,event)change_slider(source,event,j,false),...
        'ValueChangedFcn',@(source,event)change_slider(source,event,j,true));
    sliders(j).Layout.Row=2*j;sliders(j).Layout.Column=[1 2];
    sliders(j).Tooltip=[labels{j} '；与上方数值输入同步。'];
    if j==8
        edits(j).Tooltip='前后机构同步完全展开至50°且艇体部分浸水时可操舵；无独立伸出开关。';
        sliders(j).Tooltip=edits(j).Tooltip;
    end
    if j==13 || j==14
        edits(j).Tooltip='0无流量、1为额定有效流量；启停须为1且吸口有水。喷流推力随实际流量的平方变化，0.5流量约为0.25推力。';
        sliders(j).Tooltip=edits(j).Tooltip;
    end
    if j==15 || j==16
        edits(j).Tooltip='相对原安装角的准静态整翼转角增量；正角前缘抬起，与总参数配平增量相加后限幅，默认±15°。';
    end
    if j>=17
        edits(j).RoundFractionalValues='on';
        edits(j).Tooltip='0关闭、1允许运行；实际排水还要求该吸口有水，空舱自动无流量。';
    end
end
label=uilabel(controls,'Text','采样周期 [s]');label.Layout.Row=37;label.Layout.Column=1;
sample=uieditfield(controls,'numeric','Value',P.model.sample_time,'Limits',[.001 1],...
    'Tag','sample_period','ValueChangedFcn',@(~,~)sync_sample_slider());
sample.Layout.Row=37;sample.Layout.Column=2;
sample_slider=uislider(controls,'Limits',sample.Limits,'Value',sample.Value,...
    'MajorTicks',[],'MinorTicks',[],'Tag','sample_period_slider',...
    'ValueChangingFcn',@change_sample_slider,'ValueChangedFcn',@change_sample_slider);
sample_slider.Layout.Row=38;sample_slider.Layout.Column=[1 2];
sample_slider.Tooltip='采样周期 [s]；与数值输入同步，内部5 ms RK4设置不变。';
fixed_controls=uigridlayout(left_grid,[4 1],'RowHeight',{32,32,32,34},'Padding',[5 4 5 4],'RowSpacing',5);
fixed_controls.Layout.Row=4;
buttons=uigridlayout(fixed_controls,[1 3]);buttons.Padding=[0 0 0 0];
run_button=uibutton(buttons,'Text','运行','Tag','run_simulation','ButtonPushedFcn',@(~,~) perform_action('run'));
uibutton(buttons,'Text','暂停','Tag','pause_simulation','ButtonPushedFcn',@(~,~) perform_action('pause'));
uibutton(buttons,'Text','单步','Tag','step_simulation','ButtonPushedFcn',@(~,~) perform_action('step'));
initial_buttons=uigridlayout(fixed_controls,[1 3],'Padding',[0 0 0 0]);
uibutton(initial_buttons,'Text','编辑初态','Tag','edit_initial','ButtonPushedFcn',@(~,~) show_initial());
apply_button=uibutton(initial_buttons,'Text','应用初态','Tag','apply_initial','ButtonPushedFcn',@(~,~) perform_action('apply'));
apply_button.Tooltip='采用初态表中的新值，停止仿真并从t=0重新开始；随后复位回到这组初态。';
reset_button=uibutton(initial_buttons,'Text','复位','Tag','reset_simulation','ButtonPushedFcn',@(~,~) perform_action('reset'));
reset_button.Tooltip='停止仿真，回到上次已应用的初态并清空曲线；不采用未应用的表格编辑，保留当前操纵指令。';
storage=uigridlayout(fixed_controls,[1 2]);storage.Padding=[0 0 0 0];
uibutton(storage,'Text','保存会话','ButtonPushedFcn',@(~,~) save_dialog());
uibutton(storage,'Text','恢复会话','ButtonPushedFcn',@(~,~) load_dialog());
feedback=uilabel(fixed_controls,'Text','就绪','WordWrap','on','FontSize',11,'Tag','control_feedback');
viewpanel=uipanel(layout,'Title','V15 排水几何、浮心与机构');viewpanel.Layout.Row=2;viewpanel.Layout.Column=2;
viewgrid=uigridlayout(viewpanel,[3 1]);viewgrid.RowHeight={38,'1x',24};
status=uilabel(viewgrid,'Text','六自由度模型','FontWeight','bold','WordWrap','on','FontSize',11,'Tag','simulation_status');
ax=uiaxes(viewgrid,'Tag','vehicle_view');view(ax,35,20);axis(ax,'equal');grid(ax,'on');ax.ZDir='reverse';ax.YDir='reverse';
xlabel(ax,'X 北 [m]');ylabel(ax,'Y 东 [m]');zlabel(ax,'Z 深度 [m]');
xlim(ax,[-3 2]);ylim(ax,[-1.5 1.5]);zlim(ax,[-1.5 1.5]);
renderer=auv_gui_renderer('init',ax,P);renderer=auv_gui_renderer('update',renderer,state,command);
uilabel(viewgrid,'Text','蓝 浸没面 · 绿 STL浮心 · 紫 含活塞浮心 · 橙环 顶部口位置','FontSize',10);
right=uipanel(layout,'Title','整艇实时监测');right.Layout.Row=2;right.Layout.Column=3;
monitor=auv_gui_monitor('init',right,header);plots=auv_gui_history('init',layout);
cg_tab=uitab(monitor.tabs,'Title','干艇重心调节','Tag','cg_tuning_tab');
cg_grid=uigridlayout(cg_tab,[9 2],'RowHeight',{34,24,18,24,18,24,18,26,56},...
    'ColumnWidth',{140,'1x'},'Padding',[8 8 8 8],'RowSpacing',3,'Scrollable','on');
cg_note=uilabel(cg_grid,'Text','调整当前干艇整体重心（不含舱水），底层只调整艇身重心。X向前、Y向右、Z向下。','WordWrap','on');
cg_note.Layout.Row=1;cg_note.Layout.Column=[1 2];
cg_edits=gobjects(3,1);cg_sliders=gobjects(3,1);cg_axes={'X','Y','Z'};
for k=1:3
    label=uilabel(cg_grid,'Text',['干艇整体重心 ' cg_axes{k} ' [m]']);label.Layout.Row=2*k;label.Layout.Column=1;
    cg_edits(k)=uieditfield(cg_grid,'numeric','Tag',['dry_cg_' lower(cg_axes{k})],...
        'ValueChangedFcn',@(source,event)change_cg(k,source.Value,true));
    cg_edits(k).Layout.Row=2*k;cg_edits(k).Layout.Column=2;
    cg_sliders(k)=uislider(cg_grid,'Limits',[-2 2],'MajorTicks',[],'MinorTicks',[],...
        'Tag',['dry_cg_' lower(cg_axes{k}) '_slider'],...
        'ValueChangingFcn',@(source,event)change_cg(k,event.Value,false),...
        'ValueChangedFcn',@(source,event)change_cg(k,event.Value,true));
    cg_sliders(k).Layout.Row=2*k+1;cg_sliders(k).Layout.Column=[1 2];
    cg_sliders(k).Tooltip='按当前构型调整该轴干艇整体重心；其他两轴保持当前值。数值输入可扩展滑动范围。';
end
cg_feedback=uilabel(cg_grid,'Text','','WordWrap','on','Tag','cg_tuning_feedback');
cg_feedback.Layout.Row=8;cg_feedback.Layout.Column=[1 2];
cg_hull=uilabel(cg_grid,'Text','','WordWrap','on','VerticalAlignment','top','Tag','hull_cg_readout');
cg_hull.Layout.Row=9;cg_hull.Layout.Column=[1 2];
tables=uigridlayout(plots.initial_tab,[1 2]);tables.ColumnWidth={'1x','1x'};
names={'x [m]','y [m]','z [m]','φ [rad]','θ [rad]','ψ [rad]','u [m/s]','v [m/s]','w [m/s]','p [rad/s]','q [rad/s]','r [rad/s]',...
    '舱水体积 [m³]','气量等效体积 [m³]'};
initial=uitable(tables,'Data',display_state(state),'RowName',display_names(numel(state)),'ColumnName',{'初始状态（可编辑）'},'ColumnEditable',true,'Tag','initial_state');
initial.Tooltip='舱水之外的剩余舱容自动初始化为空气，无需填写气量。';
initial.CellEditCallback=@(~,~)show_feedback('初态表已修改；点击“应用初态”后生效。');
current=uitable(tables,'Data',display_state(state),'RowName',display_names(numel(state)),'ColumnName',{'当前状态（内部SI单位）'},'ColumnEditable',false,'Tag','current_state');
clock_anchor=[];simulation_anchor=0;last_render=tic;last_animation=tic;
animation_frames=0;animation_started=[];last_animation_time=NaN;
compute_pool=[];pending=[];background=false;run_requested=false;
command_revision=0;stream_session='';stream_out=[];stream_listener=[];stream_in=[];stream_packets={};
sent_revision=-1;sent_dt=NaN;
worker_context=tempname;last_control_send=[];dragging_index=0;in_tick=false;refresh_busy=false;
startup_started=[];startup_wall_s=0;worker_cache_reused=false;
run_phase='idle';generation=0;refresh_requested=false;
cg_revision=0;cg_pending=false;cg_target=zeros(3,1);cg_dragging=0;cg_mask=false(3,1);
tick=timer('ExecutionMode','fixedSpacing','StartDelay',.1,'Period',.01,'BusyMode','drop','TimerFcn',@on_tick);
fig.UserData=struct('timer',tick);
app=struct('figure',fig,'timer',tick,'step',@single_step,'reset',@reset_run,'apply_initial',@apply_initial,...
    'get_state',@get_state,'set_state',@set_state,'get_command',@get_command,...
    'set_command',@set_command,'get_history',@get_history,'get_time',@get_time,...
    'set_parameters',@set_parameters,'get_parameters',@get_parameters,'set_dry_cg',@set_dry_cg,'start',@start_run,'pause',@pause_and_refresh,...
    'save_session',@save_session,'load_session',@load_session,'set_prop_pair_lowered',@set_prop_pair_lowered,...
    'set_vent_riser',@set_vent_riser,'get_display_stats',@get_display_stats,...
    'get_applied_initial_state',@get_applied_initial_state,'get_run_phase',@get_run_phase,'close',@() close_app([],[]));
monitor.tabs.SelectionChangedFcn=@(~,~)refresh();plots.tabs.SelectionChangedFcn=@(~,~)refresh();
refresh();

    function value=get_state(),value=state;end
    function value=get_command(),value=command;end
    function value=get_history(),value=history;end
    function value=get_time(),value=elapsed;end
    function value=get_parameters(),value=P;end
    function value=get_applied_initial_state(),value=applied_initial_state;end
    function value=get_run_phase(),value=run_phase;end
    function set_prop_pair_lowered(enabled)
        previous_tick_guard=in_tick;in_tick=true;
        release=onCleanup(@()restore_tick_guard(previous_tick_guard)); %#ok<NASGU>
        validateattributes(enabled,{'logical','numeric'},{'scalar','binary'});
        candidate=P;candidate.layout.prop_pair_lowered_enable=logical(enabled);
        candidate=auv_parameters(candidate);P=candidate;command_revision=command_revision+1;
        prop_pair_switch.Value=P.layout.prop_pair_lowered_enable;
        cached_diagnostics=[];cached_key={};
        renderer=auv_gui_renderer('init',ax,P);
        renderer=auv_gui_renderer('update',renderer,state,command);last_animation_time=NaN;
        send_controls(true);sync_cg_controls();
        if ~run_requested,refresh();end
    end
    function restore_tick_guard(value),in_tick=value;end
    function set_vent_riser(enabled)
        previous_tick_guard=in_tick;in_tick=true;
        release=onCleanup(@()restore_tick_guard(previous_tick_guard)); %#ok<NASGU>
        validateattributes(enabled,{'logical','numeric'},{'scalar','binary'});
        candidate=P;candidate.flood.vent.riser_enable=logical(enabled);
        P=auv_parameters(candidate);command_revision=command_revision+1;
        vent_riser_switch.Value=P.flood.vent.riser_enable;
        cached_diagnostics=[];cached_key={};renderer.parameters=P;
        renderer=auv_gui_renderer('update',renderer,state,command);last_animation_time=NaN;
        send_controls(true);
        if ~run_requested,refresh();end
    end
    function info=current_cg()
        [~,info]=auv_rigid_body_matrix(auv_geometry(command,P),P);
    end
    function set_dry_cg(target,axis_index)
        if nargin<2,axis_index=0;end
        [candidate,info]=auv_set_dry_cg(P,command,target);
        if ~cg_pending,cg_mask=false(3,1);end
        if axis_index==0,cg_mask(:)=true;else,cg_mask(axis_index)=true;end
        P=candidate;cg_target=target(:);cg_revision=cg_revision+1;
        cg_pending=run_requested;command_revision=command_revision+1;
        cached_diagnostics=[];cached_key={};
        renderer.parameters=P;
        send_controls(true);sync_cg_controls(info);
        if ~run_requested,refresh();end
    end
    function change_cg(index,value,commit)
        if commit,cg_dragging=0;else,cg_dragging=index;end
        try
            cg_edits(index).Value=value;
            info=current_cg();target=info.center_of_gravity_b;target(index)=value;
            set_dry_cg(target,index);
        catch err
            cg_feedback.Text=['调整失败：' err.message];
        end
    end
    function sync_cg_controls(info)
        if nargin<1,info=current_cg();end
        for axis_index=1:3
            value=info.center_of_gravity_b(axis_index);
            if cg_pending && cg_mask(axis_index),value=cg_target(axis_index);end
            if cg_dragging==axis_index,continue;end
            if cg_edits(axis_index).Value~=value,cg_edits(axis_index).Value=value;end
            bounds=[min(-2,value-.1),max(2,value+.1)];
            if ~isequal(cg_sliders(axis_index).Limits,bounds),cg_sliders(axis_index).Limits=bounds;end
            if cg_sliders(axis_index).Value~=value,cg_sliders(axis_index).Value=value;end
        end
        cg_hull.Text=sprintf('实际艇身重心 [m]：X = %.6f，Y = %.6f，Z = %.6f\n调节后，收放运动仍会自然改变干艇整体重心。',P.mass.hull_cg_b);
        if cg_pending,cg_feedback.Text='干艇重心调整已提交，等待下一计算步生效。';
        else,cg_feedback.Text='当前干艇整体重心；输入或拖动即生效。';end
    end
    function value=get_display_stats()
        seconds=0;if ~isempty(animation_started),seconds=toc(animation_started);end
        value=struct('frames',animation_frames,'wall_s',seconds,'submitted_fps',animation_frames/max(seconds,eps),'display_time',last_animation_time,...
            'startup_wall_s',startup_wall_s,'worker_cache_reused',worker_cache_reused);
    end
    function show_initial(),plots.tabs.SelectedTab=plots.initial_tab;end
    function show_feedback(message)
        if isvalid(feedback),feedback.Text=message;end
        drawnow limitrate nocallbacks;
    end
    function perform_action(action)
        try
            switch action
                case 'run',start_run();
                case 'pause',pause_and_refresh();
                case 'step',single_step();
                case 'apply',apply_initial();
                case 'reset',reset_run();
            end
        catch err
            pause_run();log_runtime_error(err);show_feedback(['操作失败：' err.message]);
        end
    end
    function change_command(source,~,redraw)
        if nargin<3,redraw=true;end
        c=command;
        selected=find(arrayfun(@(h)isequal(h,source),edits));
        for k=selected(:)'
            if k>=9 && k<=12
                c.main_flap_deg(k-8)=edits(k).Value;
            elseif k>=15 && k<=16
                c.side_wing_rotation_deg(k-14)=edits(k).Value;
            else
                c.(fields{k})=edits(k).Value;
            end
        end
        if P.fold.synchronized && any(selected<=2)
            if isequal(source,edits(2)),c.fold_front_deg=c.fold_rear_deg;else,c.fold_rear_deg=c.fold_front_deg;end
            edits(1).Value=c.fold_front_deg;edits(2).Value=c.fold_rear_deg;
        end
        command=auv_command(c);command_revision=command_revision+1;
        send_controls(redraw);
        if strcmp(tick.Running,'on')
            % Input callbacks never re-enter telemetry/rendering while running.
            sync_command_controls(selected);
        elseif redraw,refresh();else,sync_command_controls(selected);end
    end
    function set_command(c)
        command=auv_command(c);command_revision=command_revision+1;
        if P.fold.synchronized,command.fold_rear_deg=command.fold_front_deg;end
        send_controls(true);
        if strcmp(tick.Running,'off'),refresh();end
    end
    function sync_command_controls(indices)
        if nargin<1,indices=1:numel(edits);end
        if P.fold.synchronized && any(indices<=2),indices=unique([indices(:);1;2]);end
        for k=indices(:)'
            if k<=2
                bounds=rad2deg([P.fold.delta_min P.fold.delta_max]);
                value=min(max(command.(fields{k}),bounds(1)),bounds(2));command.(fields{k})=value;
                edits(k).Value=value;edits(k).Limits=bounds;
            end
            if k==6 || k==7
                if edits(k).Value>P.piston.stroke_max_m,edits(k).Value=P.piston.stroke_max_m;end
                if ~isequal(edits(k).Limits,[0 P.piston.stroke_max_m]),edits(k).Limits=[0 P.piston.stroke_max_m];end
                if sliders(k).Value>P.piston.stroke_max_m,sliders(k).Value=P.piston.stroke_max_m;end
            end
            if k>=9 && k<=12
                value=command.main_flap_deg(k-8);
            elseif k>=15 && k<=16
                value=command.side_wing_rotation_deg(k-14);
            else
                value=command.(fields{k});
            end
            % 不向浏览器反复提交相同值，避免运行/拖动时刷新全部输入框。
            if edits(k).Value~=value,edits(k).Value=value;end
            % 有限滑动区间只服务交互，不给原本无界的数值输入增加物理限幅。
            bounds=slider_limits(k);
            bounds=[min(bounds(1),value),max(bounds(2),value)];
            if ~isequal(sliders(k).Limits,bounds),sliders(k).Limits=bounds;end
            if (dragging_index~=k || k>=17) && sliders(k).Value~=value,sliders(k).Value=value;end
        end
    end
    function change_slider(~,event,index,commit)
        if commit,dragging_index=0;else,dragging_index=index;end
        value=event.Value;
        if index>=17,value=round(value);end
        edits(index).Value=value;
        change_command(edits(index),[],commit);
    end
    function change_sample_slider(~,event)
        sample.Value=event.Value;
        sync_sample_slider();
    end
    function sync_sample_slider()
        if sample_slider.Value~=sample.Value,sample_slider.Value=sample.Value;end
        send_controls();
    end
    function bounds=slider_limits(index)
        % 滑动范围沿用总参数中的机构限位。
        if index<=2,bounds=rad2deg([P.fold.delta_min P.fold.delta_max]);
        elseif index==3,bounds=[P.prop.rpm_min P.prop.rpm_max];
        elseif index==4,bounds=[P.fixed_prop.rpm_min P.fixed_prop.rpm_max];
        elseif index==5,bounds=rad2deg(P.rudder.delta_limit)*[-1 1];
        elseif index==6 || index==7,bounds=[0 P.piston.stroke_max_m];
        elseif index==8,bounds=rad2deg(P.glide_tail.delta_limit)*[-1 1];
        elseif index<=12,bounds=P.main_wings.flap.limit_deg(index-8)*[-1 1];
        elseif index<=14 || index>=17,bounds=[0 1];
        else
            wing=index-14;
            bounds=[P.midwing.rotation.min_deg(wing),P.midwing.rotation.max_deg(wing)]-P.midwing.rotation.trim_deg(wing);
        end
        % 零范围机构仍保留可显示的滑块区间，实际限位由原模型处理。
        if bounds(1)==bounds(2),bounds=bounds+[-1 1];end
    end
    function set_state(x)
        x=auv_gui_initial_state(x,P);
        pause_run();applied_initial_state=x;applied_transition=P.transition;applied_transition.fold_trajectory_time=0;
        initial.Data=display_state(x);initial.RowName=display_names(numel(x));
        restore_initial();show_feedback('初态已设置，t = 0 s。');
    end
    function apply_initial()
        % Validate before stopping or changing the current run.
        candidate=read_initial();pause_run();applied_initial_state=candidate;
        applied_transition=P.transition;applied_transition.fold_trajectory_time=0;
        show_feedback('正在应用初态…');restore_initial();show_feedback('初态已应用，t = 0 s；可点击“运行”。');
    end
    function reset_run()
        pause_run();show_feedback('正在复位…');restore_initial();
        show_feedback('已复位至上次应用的初态，t = 0 s；曲线已清空。');
    end
    function restore_initial()
        state=applied_initial_state;P.transition=applied_transition;elapsed=0;
        clock_anchor=[];simulation_anchor=0;last_animation_time=NaN;animation_frames=0;animation_started=[];
        dragging_index=0;cached_diagnostics=[];cached_key={};
        history=struct('time',0,'state',state,'command',{{command}},'wrench',zeros(6,1));
        % Publish the reset pose/time immediately, even if a telemetry refresh
        % was interrupted by an earlier UI event. Full diagnostics follow.
        current.Data=display_state(state);current.RowName=display_names(numel(state));
        renderer=auv_gui_renderer('update',renderer,state,command);
        monitor.summary(1).Text='0.00';status.Text='已停止 | t = 0.000 s';
        refresh_requested=true;refresh();
    end
    function x=read_initial()
        x=initial.Data(:);
        if P.flood.enable
            air=max(P.flood.capacity_m3-x(13),0)*P.flood.initial_air_pressure_Pa/P.flood.atmosphere_pressure_Pa;
            x=[x(1:13);air;x(14:end)];
        end
        x=auv_gui_initial_state(x,P);
    end
    function set_parameters(parameters)
        pause_run();candidate=auv_parameters(parameters);candidate_state=auv_flood_initialize(state,candidate);
        candidate.dynamics.force_model(candidate_state,command,candidate,elapsed);
        if ~isempty(candidate.dynamics.mass_matrix) || ~isempty(candidate.dynamics.matrix_model),auv_dynamics_rhs(candidate_state,command,candidate,elapsed);end
        if numel(candidate_state)~=numel(state)
            history=struct('time',elapsed,'state',candidate_state,'command',{{command}},'wrench',zeros(6,1));
        end
        initial_state=auv_gui_initial_state(read_initial(),candidate);
        applied_initial_state=auv_gui_initial_state(applied_initial_state,candidate);
        applied_transition=candidate.transition;applied_transition.fold_trajectory_time=0;
        P=candidate;state=candidate_state;sample.Value=P.model.sample_time;cg_pending=false;
        initial.Data=display_state(initial_state);initial.RowName=display_names(numel(initial_state));
        renderer=auv_gui_renderer('init',ax,P);refresh();
    end
    function advance()
        cg_pending=false;
        [next,d]=auv_step(state,command,sample.Value,P,elapsed);
        state=next;elapsed=elapsed+sample.Value;
        history.time(end+1)=elapsed;history.state(:,end+1)=state;
        history.command{end+1}=d.command;history.wrench(:,end+1)=d.total_wrench_b;
        command=d.command;P.transition=d.transition_next;
        record_diagnostics(d);cached_diagnostics=d;cached_key={state,command,P,elapsed};
    end
    function single_step()
        pause_run();show_feedback('正在单步计算…');advance();refresh();
        show_feedback(sprintf('单步完成，t = %.3f s。',elapsed));
    end
    function start_run()
        if run_requested,return;end
        startup_started=tic;startup_wall_s=0;
        generation=generation+1;run_requested=true;run_phase='queued';run_button.Enable='off';
        show_feedback('已收到运行指令，正在准备计算；可点击暂停或复位。');
        start(tick);
    end
    function prepare_run()
        request=generation;run_phase='preparing';
        background=false;
        [~,execution]=auv_prepare_step_parameters(P);
        if ~isempty(execution) && license('test','Distrib_Computing_Toolbox')
            % 进程池支持当前MEX；线程池不支持这些内核，保留同步兼容路径。
            try
                compute_pool=gcp('nocreate');
                if isempty(compute_pool)
                    status.Text='首次启动计算进程…';show_feedback('首次启动计算进程，请稍候；可暂停或复位取消本次运行。');
                    if ~isvalid(fig) || ~run_requested || request~=generation,return;end
                    compute_pool=parpool('Processes',1);
                end
                background=~isa(compute_pool,'parallel.ThreadPool');
            catch
                compute_pool=[]; % 无可用进程池时仍可沿原入口运行。
            end
        end
        if ~isvalid(fig) || ~run_requested || request~=generation,return;end
        clock_anchor=tic;simulation_anchor=elapsed;animation_frames=0;animation_started=tic;last_animation=tic;
        if background
            stream_session=tempname;stream_packets={};stream_in=[];sent_revision=-1;sent_dt=NaN;last_control_send=[];
            stream_out=parallel.pool.DataQueue;stream_listener=afterEach(stream_out,@receive_stream);
            pending=parfeval(compute_pool,@auv_gui_compute_stream_v15,1,state,command,sample.Value,P,elapsed,stream_session,stream_out,command_revision,worker_context);
            status.Text='正在准备后台模型，首次需加载浮力表…';
            run_phase='loading';show_feedback('正在加载后台模型；首次运行需要几秒，可暂停或复位。');
        else
            run_phase='running';show_feedback('正在运行。');
        end
    end
    function pause_run()
        cg_pending=false;
        generation=generation+1;run_requested=false;run_phase='idle';
        if isvalid(run_button),run_button.Enable='on';end
        if exist('tick','var') && isvalid(tick),stop(tick);end
        if ~isempty(pending)
            cancel(pending);pending=[];
        end
        stream_session='';stream_in=[];stream_packets={};
        if ~isempty(stream_listener),delete(stream_listener);stream_listener=[];end
        stream_out=[];
        background=false;
    end
    function pause_and_refresh()
        pause_run();refresh();show_feedback(sprintf('已暂停，t = %.3f s。',elapsed));
    end
    function on_tick(~,~)
        if in_tick || ~isvalid(fig) || ~strcmp(tick.Running,'on'),return;end
        in_tick=true;release=onCleanup(@release_tick); %#ok<NASGU>
        try
            if strcmp(run_phase,'queued'),prepare_run();return;end
            if ~run_requested,return;end
            this_generation=generation;
            target=simulation_anchor+toc(clock_anchor);
            if background
                if ~isempty(pending) && strcmp(pending.State,'finished')
                    fetchOutputs(pending);pending=[];
                    error('V15:ComputeStopped','后台计算已停止。');
                end
                if isempty(stream_in),drawnow limitrate nocallbacks;return;end
                % Bound each UI turn; a backlog must not starve reset/pause.
                take=min(4,numel(stream_packets));packets=stream_packets(1:take);stream_packets(1:take)=[];
                for packet=1:numel(packets)
                    if this_generation~=generation || ~run_requested,return;end
                    result=packets{packet};requested=command;changed=command_revision~=result.revision;
                    if cg_pending && isfield(result,'cg_revision') && result.cg_revision==cg_revision
                        P.mass.hull_cg_b=result.hull_cg_b;cg_pending=false;renderer.parameters=P;
                    end
                    for k=1:numel(result.times)
                        d=result.diagnostics{k};state=result.states(:,k);elapsed=result.times(k);
                        command=d.command;P.transition=d.transition_next;
                        history.time(end+1)=elapsed;history.state(:,end+1)=state;record_diagnostics(d);
                        if isfield(result,'hull_cg_b'),history.hull_cg_b(:,numel(history.time))=result.hull_cg_b;end
                        if isfield(result,'prop_pair_lowered_enable'),history.prop_pair_lowered_enable(numel(history.time))=result.prop_pair_lowered_enable;end
                        if isfield(result,'vent_riser_enable'),history.vent_riser_enable(numel(history.time))=result.vent_riser_enable;end
                    end
                    cached_diagnostics=d;cached_key={state,command,P,elapsed};
                    if changed,command=requested;end
                end
                send_controls();
            else
                budget=tic;
                while elapsed+sample.Value<=target && toc(budget)<.04,advance();end
            end
            % Pose animation and heavy telemetry have independent clocks.
            if toc(last_animation)>=P.model.gui_animation_period_s,animate();end
            if toc(last_render)>=P.model.gui_refresh_period_s,refresh();end
            if this_generation~=generation || ~run_requested,return;end
            drawnow limitrate nocallbacks;
        catch err
            pause_run();log_runtime_error(err);
            if isvalid(fig),status.Text=['运行停止：' err.message];show_feedback(['运行已停止：' err.message]);end
        end
    end
    function release_tick(),in_tick=false;end
    function receive_stream(item)
        if ~isvalid(fig) || ~strcmp(item.session,stream_session),return;end
        if strcmp(item.kind,'ready')
            stream_in=item.inbox;clock_anchor=tic;simulation_anchor=elapsed;
            animation_started=tic;animation_frames=0;
            startup_wall_s=toc(startup_started);worker_cache_reused=item.cache_reused;
            run_phase='running';show_feedback('正在运行。');
        else
            stream_packets{end+1}=item;
        end
    end
    function send_controls(force)
        if nargin<1,force=false;end
        if background && ~isempty(stream_in) && (sent_revision~=command_revision || sent_dt~=sample.Value)
            if ~force && ~isempty(last_control_send) && toc(last_control_send)<.02,return;end
            message=struct('command_values',auv_gui_command_values('pack',command),'revision',command_revision,'dt',sample.Value);
            message.prop_pair_lowered_enable=P.layout.prop_pair_lowered_enable;
            message.vent_riser_enable=P.flood.vent.riser_enable;
            if cg_pending,message.cg_target_b=cg_target;message.cg_revision=cg_revision;message.cg_mask=cg_mask;end
            send(stream_in,message);
            sent_revision=command_revision;sent_dt=sample.Value;
            last_control_send=tic;
        end
    end
    function animate()
        % Play completed samples with a small buffer; physical state/history
        % remain the exact RK4 results. No predicted physics or extrapolation.
        delay=max(.08,4*sample.Value);requested=simulation_anchor+toc(clock_anchor)-delay;
        [view_state,view_command,view_time]=auv_gui_animation_state(history,requested);
        if view_time==last_animation_time,last_animation=tic;return;end
        buoyancy=struct();
        if ~isempty(cached_diagnostics) && isfield(cached_diagnostics.force_detail,'buoyancy'),buoyancy=cached_diagnostics.force_detail.buoyancy;end
        renderer=auv_gui_renderer('update',renderer,view_state,view_command,buoyancy);
        animation_frames=animation_frames+1;last_animation_time=view_time;last_animation=tic;
    end
    function refresh()
        if ~isvalid(fig),return;end
        if refresh_busy,refresh_requested=true;return;end
        refresh_busy=true;release=onCleanup(@release_refresh); %#ok<NASGU>
        refresh_requested=false;
        command.piston_front_m=min(command.piston_front_m,P.piston.stroke_max_m);
        command.piston_rear_m=min(command.piston_rear_m,P.piston.stroke_max_m);
        key={state,command,P,elapsed};live=strcmp(tick.Running,'on');
        if live && ~isempty(cached_diagnostics),d=cached_diagnostics;
        elseif isequaln(key,cached_key),d=cached_diagnostics;
        else,[~,d]=auv_dynamics_rhs(state,command,P,elapsed);cached_diagnostics=d;cached_key=key;end
        all_loads=d.total_wrench_b;force_detail=d.force_detail;
        sync_command_controls();sync_sample_slider();
        prop_pair_switch.Value=P.layout.prop_pair_lowered_enable;
        vent_riser_switch.Value=P.flood.vent.riser_enable;
        sync_cg_controls();
        buoyancy=struct();
        if isfield(force_detail,'buoyancy'),buoyancy=force_detail.buoyancy;end
        if ~live
            renderer=auv_gui_renderer('update',renderer,state,command,buoyancy);
        end
        if ~live || strcmp(plots.tabs.SelectedTab.Title,'初态与原始状态')
            current.Data=display_state(state);
            if numel(current.RowName)~=numel(current.Data),current.RowName=display_names(numel(state));end
        end
        % Rendering and pending edits must not rewrite completed RK4 samples.
        if ~isfield(history,'model_wrench'),record_diagnostics(d);end
        auv_gui_monitor('update',monitor,state,command,P,d,elapsed,live);
        auv_gui_history('update',plots,history,P,live);
        if ~isempty(P.dynamics.matrix_model),kind='六自由度变质量模型（主翼/灌排水参数暂定）';
        elseif isempty(P.dynamics.mass_matrix),kind='动力学未配置：仅运动学预览';else,kind='用户动力学';end
        if isempty(P.dynamics.mass_matrix) && isempty(P.dynamics.matrix_model) && any(all_loads~=0)
            kind='载荷已计算；运动响应待填写质量矩阵';
        end
        if ~isempty(clock_anchor) && strcmp(tick.Running,'on')
            wall=toc(clock_anchor);rate=(elapsed-simulation_anchor)/max(wall,eps);
            speed=sprintf(' | 计算速度 %.2f×实时',rate);
        else,speed='';end
        status.Text=sprintf('%s | t = %.3f s%s',kind,elapsed,speed);
        drawnow limitrate nocallbacks;last_render=tic;
    end
    function release_refresh()
        refresh_busy=false;
        if refresh_requested && isvalid(fig),refresh_requested=false;refresh();end
    end
    function log_runtime_error(err)
        try
            folder=fullfile(root,'output','gui_runtime');if ~exist(folder,'dir'),mkdir(folder);end
            file=fopen(fullfile(folder,'run_errors.log'),'a','n','UTF-8');
            if file>=0,clean=onCleanup(@()fclose(file));fprintf(file,'\n%s | t=%.6f\n%s\n',char(datetime('now')),elapsed,getReport(err,'extended','hyperlinks','off'));end %#ok<NASGU>
            save(fullfile(folder,'last_error_state.mat'),'state','command','P','elapsed');
        catch
        end
    end
    function record_diagnostics(d)
        % 旧会话没有的新诊断时程标为NaN；不能将旧外载荷冒充完整右端。
        count=numel(history.time);
        history_fields={'model_wrench','acceleration','water_mass_kg','pump_flows_m3_s',...
            'cabin_relative_wrench','cabin_modal_mass_kg','water_cg_b','hull_cg_b','prop_pair_lowered_enable',...
            'pump_air_fraction','pump_gas_memory','pump_priming','pump_air_flows_m3_s','vent_riser_enable'};rows=[6 6 1 2 6 1 3 3 1 2 2 2 2 1];
        for ii=1:numel(history_fields)
            name=history_fields{ii};if ~isfield(history,name),history.(name)=nan(rows(ii),count);
            elseif size(history.(name),2)<count,history.(name)(:,end+1:count)=NaN;end
        end
        history.command{count}=command;history.wrench(:,count)=d.total_wrench_b;
        history.model_wrench(:,count)=d.total_wrench_b+d.inertial_wrench_b;
        history.acceleration(:,count)=d.body_acceleration;
        history.hull_cg_b(:,count)=P.mass.hull_cg_b;
        history.prop_pair_lowered_enable(count)=P.layout.prop_pair_lowered_enable;
        history.vent_riser_enable(count)=P.flood.vent.riser_enable;
        if isfield(d,'flood'),water=d.flood;else,water=auv_flood_system(state,command,P,elapsed);end
        history.water_mass_kg(count)=water.water.mass_kg;history.pump_flows_m3_s(:,count)=water.pump_flows_m3_s;
        history.water_cg_b(:,count)=water.water.center_b;
        history.pump_air_fraction(:,count)=water.pump_air_fraction;
        history.pump_gas_memory(:,count)=water.pump_gas_memory;
        history.pump_priming(:,count)=water.pump_priming;
        history.pump_air_flows_m3_s(:,count)=water.pump_air_flows_m3_s;
        if isfield(d,'cabin_longitudinal')
            history.cabin_relative_wrench(:,count)=d.cabin_longitudinal.reaction_wrench_b;
            history.cabin_modal_mass_kg(count)=d.cabin_longitudinal.mass_kg;
        else
            history.cabin_relative_wrench(:,count)=0;history.cabin_modal_mass_kg(count)=0;
        end
    end
    function save_session(filename)
        session=struct('format','auv_v15_framework','schema_version',15,'state',state,...
            'initial_state',read_initial(),'command',command,'parameters',P,'time',elapsed,...
            'history',history,'sample_time',sample.Value,'applied_initial_state',applied_initial_state,...
            'applied_transition',applied_transition); %#ok<NASGU>
        save(filename,'session');
    end
    function load_session(filename)
        pause_run();data=load(filename,'session');
        % 兼容上一版同结构会话；新保存的会话统一使用当前版本标识。
        supported=false;
        if isfield(data,'session') && isstruct(data.session) && isscalar(data.session) && ...
                isfield(data.session,'format') && isfield(data.session,'schema_version')
            version=regexp(data.session.format,'^auv_v(\d+)_framework$','tokens','once');
            supported=~isempty(version) && ismember(str2double(version{1}),[13 14 15]);
        end
        assert(supported && data.session.schema_version==15,'V15:Session',...
            '请选择包含上下随动尾推与Minsaas参数的V15会话（兼容同结构的上一版会话）。');
        s=data.session;
        if ~isfield(s.parameters.flood.vent,'hull_top_enable')
            % Preserve the previous opening position in saved trajectories.
            s.parameters.flood.vent.hull_top_enable=false;
        end
        % Saved old trajectories keep the original clipped KT(J) model.
        for prop_name={'prop','fixed_prop'}
            if ~isfield(s.parameters.(prop_name{1}),'advance_fit')
                s.parameters.(prop_name{1}).advance_fit=struct('enable',false);
            end
            if ~isfield(s.parameters.(prop_name{1}),'lmodel')
                s.parameters.(prop_name{1}).lmodel=struct('enable',false);
            end
            if ~isfield(s.parameters.(prop_name{1}),'empirical_enable')
                s.parameters.(prop_name{1}).empirical_enable=false;
            end
        end
        if ~isfield(s.parameters.flood,'internal')
            % Old trajectories retain their original 14-state physics. A
            % saved historical run is never silently changed to the new model.
            s.parameters.flood.internal=struct('enable',false);
        end
        if ~isfield(s.parameters.flood,'two_phase')
            % Historical sessions retain their original 14/18-state physics.
            s.parameters.flood.two_phase=struct('enable',false);
        end
        validateattributes(s.state,{'numeric'},{'real','finite','vector'});
        validateattributes(s.initial_state,{'numeric'},{'real','finite','vector'});
        validateattributes(s.time,{'numeric'},{'real','finite','scalar','nonnegative'});
        validateattributes(s.sample_time,{'numeric'},{'real','finite','scalar','>=',.001,'<=',1});
        if ~isfield(s.parameters.flood,'preserve_dry_cg')
            % 旧会话原来使用几何水重心；保持旧时程物理定义，不能混入新假设。
            s.parameters.flood.preserve_dry_cg=false;
        end
          if ~isfield(s.parameters.buoy,'lookup_enable')
              % 旧会话原来直接裁剪STL，恢复其原有物理口径。
              s.parameters.buoy.lookup_enable=false;
          end
        candidate=auv_parameters(s.parameters);
        for fold_name={'fold_front_deg','fold_rear_deg'}
            n=fold_name{1};s.command.(n)=min(max(s.command.(n),rad2deg(candidate.fold.delta_min)),rad2deg(candidate.fold.delta_max));
        end
        c=auv_command(s.command);
        previous_state=s.state(:);
        s.state=auv_gui_initial_state(s.state,candidate);s.initial_state=auv_gui_initial_state(s.initial_state,candidate);
        if ~isequaln(previous_state,s.state) && isfield(s.history,'state') && size(s.history.state,1)==numel(s.state)
            s.history.state(:,end)=s.state;
        end
        candidate.dynamics.force_model(s.state(:),c,candidate,s.time);
        if ~isempty(candidate.dynamics.mass_matrix) || ~isempty(candidate.dynamics.matrix_model),auv_dynamics_rhs(s.state(:),c,candidate,s.time);end
        P=candidate;state=s.state(:);initial.Data=display_state(s.initial_state);initial.RowName=display_names(numel(s.initial_state));elapsed=s.time;history=s.history;
        applied_initial_state=s.initial_state;
        if isfield(s,'applied_initial_state'),applied_initial_state=auv_gui_initial_state(s.applied_initial_state,P);end
        applied_transition=P.transition;applied_transition.fold_trajectory_time=0;
        if isfield(s,'applied_transition'),applied_transition=s.applied_transition;end
        sample.Value=s.sample_time;
        renderer=auv_gui_renderer('init',ax,P);set_command(c);
    end
    function save_dialog()
        [file,folder]=uiputfile('auv_v15_session.mat');if isequal(file,0),return;end
        save_session(fullfile(folder,file));
    end
    function load_dialog()
        [file,folder]=uigetfile('*.mat');if isequal(file,0),return;end
        try,load_session(fullfile(folder,file));catch err,uialert(fig,err.message,'恢复失败');end
    end
    function close_app(~,~)
        pause_run();if exist('tick','var') && isvalid(tick),delete(tick);end
        delete(fig);
    end
    function result=state_names(count)
        result=names(1:min(count,numel(names)));
        for index=numel(names)+1:count
            internal_names={'舱水纵向模态坐标 ξ [m]','舱水模态坐标速度 [m/s]','前泵流量记忆 [m³/s]','后泵流量记忆 [m³/s]'};
            if P.flood.internal.enable && index<=18,result{index}=internal_names{index-14};
            elseif P.flood.two_phase.enable && index<=22
                air_names={'前泵吸气影响 [0~1]','后泵吸气影响 [0~1]','前泵引水程度 [0~1]','后泵引水程度 [0~1]'};
                result{index}=air_names{index-18};
            else,result{index}=sprintf('内部动态状态 z%d [模型单位]',index-14-4*double(P.flood.internal.enable)-4*double(P.flood.two_phase.enable));end
        end
    end
    function values=display_state(x)
        values=x(:);if numel(values)>=14,values(14)=[];end
    end
    function result=display_names(count)
        result=state_names(count);if count>=14,result(14)=[];end
    end
end
