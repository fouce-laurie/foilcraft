function varargout=auv_gui_history(action,varargin)
% V12对应的运动/六自由度载荷时程，以及V15舱水双泵时程。
switch action
 case 'init',varargout{1}=initialize(varargin{:});
 case 'update',update(varargin{:});
end
end
function ui=initialize(parent)
ui.tabs=uitabgroup(parent,'Tag','history_tabs');ui.tabs.Layout.Row=3;ui.tabs.Layout.Column=[1 3];
tab=uitab(ui.tabs,'Title','运动曲线');g=uigridlayout(tab,[1 3],'Padding',[3 3 3 3]);
ax=axis_control(g,'纵向轨迹','x [m]','深度 z [m]','history_trajectory');ax.YDir='reverse';hold(ax,'on');
ui.water=plot(ax,nan,nan,'Color',[.1 .55 .62],'Tag','history_waterline');
ui.trajectory=plot(ax,nan,nan,'LineWidth',1.5,'Tag','history_xz');
ax=axis_control(g,'前向速度','时间 [s]','u [m/s]','history_speed_axis');
ui.speed=plot(ax,nan,nan,'Color',[.1 .5 .35],'LineWidth',1.5,'Tag','history_speed');
ax=axis_control(g,'姿态与折叠角','时间 [s]','角度 [°]','history_attitude_axis');hold(ax,'on');
ui.roll=plot(ax,nan,nan,'Color',[.1 .5 .5],'Tag','history_roll');
ui.pitch=plot(ax,nan,nan,'Color',[.85 .3 .2],'Tag','history_pitch');
ui.fold=plot(ax,nan,nan,'Color',[.2 .3 .75],'Tag','history_fold');legend(ax,{'横滚角','俯仰角','折叠角'},'Location','northeast');
tab=uitab(ui.tabs,'Title','六自由度载荷曲线');g=uigridlayout(tab,[1 6],'Padding',[3 3 3 3]);
labels={'纵向力 Fx [N]','横向力 Fy [N]','垂向力 Fz [N]','横滚力矩 K [N·m]','俯仰力矩 M [N·m]','偏航力矩 N [N·m]'};
for k=1:6
 ax=axis_control(g,labels{k},'时间 [s]','',sprintf('history_load_axis_%d',k));ax.FontSize=10;
 ui.loads(k)=plot(ax,nan,nan,'LineWidth',1.3,'Tag',sprintf('history_load_%d',k));
end
tab=uitab(ui.tabs,'Title','舱水与双泵曲线');g=uigridlayout(tab,[2 3],'Padding',[3 3 3 3]);
ax=axis_control(g,'舱水质量','时间 [s]','质量 [kg]','history_water_axis');
ui.cabin=plot(ax,nan,nan,'LineWidth',1.5,'Tag','history_water_mass');
ax=axis_control(g,'两泵实际流量','时间 [s]','流量 [L/min]','history_pump_axis');hold(ax,'on');
ui.pumps(1)=plot(ax,nan,nan,'Tag','history_front_pump');ui.pumps(2)=plot(ax,nan,nan,'Tag','history_rear_pump');
legend(ax,{'前泵','后泵'},'Location','northeast');
ax=axis_control(g,'左右对称性监测','时间 [s]','横移 y [m]','history_lateral_axis');
ui.lateral=plot(ax,nan,nan,'Tag','history_lateral');
ax=axis_control(g,'舱水纵向模态坐标','时间 [s]','ξ [m]','history_slosh_axis');
ui.slosh=plot(ax,nan,nan,'LineWidth',1.3,'Tag','history_slosh');
ax=axis_control(g,'舱水模态坐标速度','时间 [s]','速度 [m/s]','history_slosh_velocity_axis');
ui.slosh_velocity=plot(ax,nan,nan,'LineWidth',1.3,'Tag','history_slosh_velocity');
ax=axis_control(g,'舱水运动耦合俯仰力矩','时间 [s]','M [N·m]','history_slosh_moment_axis');
ui.slosh_moment=plot(ax,nan,nan,'LineWidth',1.3,'Tag','history_slosh_moment');
ui.initial_tab=uitab(ui.tabs,'Title','初态与原始状态');
end
function update(ui,h,P,visible_only)
if nargin<4,visible_only=false;end
selected=ui.tabs.SelectedTab.Title;show=@(title)~visible_only || strcmp(selected,title);
t=h.time;X=h.state;
if show('运动曲线')
set(ui.trajectory,'XData',X(1,:),'YData',X(3,:));
range=[min(X(1,:))-.1,max(X(1,:))+.1];set(ui.water,'XData',range,'YData',P.buoy.waterline_depth*[1 1]);
set(ui.speed,'XData',t,'YData',X(7,:));
set(ui.roll,'XData',t,'YData',rad2deg(X(4,:)));set(ui.pitch,'XData',t,'YData',rad2deg(X(5,:)));
fold=cellfun(@(c)c.fold_front_deg,h.command);set(ui.fold,'XData',t,'YData',fold);
end
if show('六自由度载荷曲线')
for k=1:6
 set(ui.loads(k),'XData',t,'YData',h.model_wrench(k,:));
 ax=ui.loads(k).Parent;values=h.model_wrench(k,:);values=values(isfinite(values));
 % 只限制显示坐标范围，不阈值化、截断或修改任何载荷数据。
 if isempty(values) || max(abs(values))<1,ylim(ax,[-1 1]);else,ax.YLimMode='auto';end
end
end
if show('舱水与双泵曲线')
set(ui.cabin,'XData',t,'YData',h.water_mass_kg);set(ui.lateral,'XData',t,'YData',X(2,:));
if max(abs(X(2,:)))<.001,ylim(ui.lateral.Parent,[-.001 .001]);else,ui.lateral.Parent.YLimMode='auto';end
for k=1:2,set(ui.pumps(k),'XData',t,'YData',60000*h.pump_flows_m3_s(k,:));end
q=nan(size(t));v=q;moment=q;
if P.flood.internal.enable && size(X,1)>=18,q=X(15,:);v=X(16,:);end
if isfield(h,'cabin_relative_wrench'),moment=h.cabin_relative_wrench(5,:);end
set(ui.slosh,'XData',t,'YData',q);set(ui.slosh_velocity,'XData',t,'YData',v);
set(ui.slosh_moment,'XData',t,'YData',moment);
end
end
function ax=axis_control(parent,titletext,xtext,ytext,tag)
ax=uiaxes(parent,'Tag',tag);title(ax,titletext);xlabel(ax,xtext);ylabel(ax,ytext);grid(ax,'on');
ax.TitleFontSizeMultiplier=1;ax.FontSize=10;
end
