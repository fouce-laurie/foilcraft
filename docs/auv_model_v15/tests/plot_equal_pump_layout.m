function file=plot_equal_pump_layout()
% Side view with true longitudinal distances, from current V15 parameters.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();geom=auv_geometry(c,P);
[~,dry]=auv_rigid_body_matrix(geom,P);cg=dry.center_of_gravity_b;
x=auv_flood_initialize(zeros(12,1),P);water=auv_flood_mass_properties(x,P,[],[],c);
[~,full]=auv_rigid_body_matrix(geom,P,water);
assert(norm(full.center_of_gravity_b-cg)<1e-10);
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
front=P.flood.pumps.outlet_positions_b(:,1);rear=P.flood.pumps.outlet_positions_b(:,2);
blue=[.04 .39 .68];red=[.76 .20 .16];gray=[.45 .49 .54];ink=[.12 .18 .25];
fig=figure('Visible','off','Color','w','Position',[100 100 1580 990]);
clean=onCleanup(@()close(fig)); %#ok<NASGU>
annotation(fig,'textbox',[.055 .918 .9 .055],'String','V15 前后泵口与重心 · 艇体侧视图',...
 'FontName','Microsoft YaHei','FontSize',24,'FontWeight','bold','EdgeColor','none','Color',ink);
annotation(fig,'textbox',[.055 .872 .9 .04],'String','当前默认：吸入口与排水口一起前移 25 cm，两泵间距仍为 1.50 m',...
 'FontName','Microsoft YaHei','FontSize',16,'EdgeColor','none','Color',ink);
ax=axes(fig,'Position',[.07 .405 .88 .445]);hold(ax,'on');
patch(ax,'Vertices',mesh.vertices_b(:,[1 3]),'Faces',mesh.faces,'FaceColor',[.83 .88 .93],'EdgeColor','none');
plot(ax,[-2.19 1.59],[0 0],':','Color',[.70 .73 .77],'LineWidth',1);
for v={rear,front}
 p=v{1};
 plot(ax,[p(1) p(1)],[-.34 .44],'--','Color',[.65 .76 .85],'LineWidth',1);
 % Upward reaction at the actual outlet; arrow length is symbolic.
 quiver(ax,p(1),p(3),0,-.24,0,'Color',blue,'LineWidth',2.6,'MaxHeadSize',.55);
 plot(ax,p(1),p(3),'o','MarkerSize',8,'MarkerFaceColor',blue,'MarkerEdgeColor','w','LineWidth',1.2);
 plot(ax,p(1),p(3)-.01,'o','MarkerSize',11,'MarkerEdgeColor',blue,'LineWidth',1.4);
 % Previous port position is exactly 25 cm aft of the current port.
 plot(ax,p(1)-.25,p(3),'x','MarkerSize',9,'Color',gray,'LineWidth',1.8);
 quiver(ax,p(1)-.25,.30,.25,0,0,'Color',gray,'LineWidth',1.4,'MaxHeadSize',.35);
 text(ax,p(1)-.125,.39,'前移 25 cm','HorizontalAlignment','center','FontSize',12,'Color',gray);
end
plot(ax,[cg(1) cg(1)],[-.34 .44],'--','Color',red,'LineWidth',1);
plot(ax,cg(1),cg(3),'p','MarkerSize',19,'MarkerFaceColor',red,'MarkerEdgeColor','w','LineWidth',1.5);
text(ax,rear(1),-.44,sprintf('后泵吸 / 排口\nX = %.3f m',rear(1)),...
 'HorizontalAlignment','center','Color',blue,'FontSize',16,'FontWeight','bold');
text(ax,front(1),-.44,sprintf('前泵吸 / 排口\nX = +%.3f m',front(1)),...
 'HorizontalAlignment','center','Color',blue,'FontSize',16,'FontWeight','bold');
text(ax,cg(1),-.64,sprintf('重心 G\nX = %.3f m',cg(1)),...
 'HorizontalAlignment','center','Color',red,'FontSize',16,'FontWeight','bold');
text(ax,-2.17,-.37,'艇艉','Color',ink,'FontSize',15);
text(ax,1.50,-.37,'艇艏 →','Color',ink,'FontSize',15,'HorizontalAlignment','right');
dimension(rear(1),cg(1),.52,sprintf('后泵至重心 %.2f m',cg(1)-rear(1)),red);
dimension(cg(1),front(1),.52,sprintf('重心至前泵 %.2f m',front(1)-cg(1)),red);
dimension(rear(1),front(1),.73,'两泵间距 1.50 m',blue);
set(ax,'YDir','reverse','XLim',[-2.25 1.60],'YLim',[-.78 .90],...
 'DataAspectRatio',[1 1 1],'FontName','Microsoft YaHei','FontSize',12,'YTick',[],...
 'XTick',[-2 -1.5 -1 -.5 0 .5 1 1.5],'Box','off','TickDir','out','XColor',ink,'YColor','w');
xlabel(ax,'艇体坐标 X [m]  ·  向右为前方 +X','FontSize',13,'Color',ink);
annotation(fig,'textbox',[.065 .315 .89 .04],'String','蓝色 ↑：向上喷流反力（纯水额定流量时各约 53.48 N）    灰色 ×：移动前口位',...
 'FontName','Microsoft YaHei','FontSize',14,'EdgeColor','none','Color',ink);
annotation(fig,'textbox',[.065 .20 .57 .09],'String',sprintf(...
 '重心 G [X, Y, Z] = [%.3f, %.3f, %.3f] m\n两泵口位 Y = 0；吸入口 Z = %.3f m；排水口 Z = %.3f m',...
 cg,P.flood.pumps.pickup_positions_b(3,1),front(3)),...
 'FontName','Microsoft YaHei','FontSize',15,'EdgeColor','none','Color',ink);
detail=axes(fig,'Position',[.73 .15 .22 .14]);hold(detail,'on');
plot(detail,[.15 .15],[.2 .8],'-','Color',blue,'LineWidth',2);
plot(detail,.15,.2,'o','MarkerSize',11,'MarkerEdgeColor',blue,'LineWidth',1.6);
plot(detail,.15,.8,'o','MarkerSize',8,'MarkerFaceColor',blue,'MarkerEdgeColor',blue);
text(detail,.25,.2,'吸入口','Color',blue,'FontSize',13);
text(detail,.25,.8,'排水口','Color',blue,'FontSize',13);
text(detail,.90,.5,'相差 1 cm','Color',ink,'FontSize',13,'HorizontalAlignment','right');
set(detail,'YDir','reverse','XLim',[0 1],'YLim',[0 1]);axis(detail,'off');
annotation(fig,'textbox',[.065 .055 .89 .065],'String',...
 {'重心对应前后机构 0°、默认配重；本模型满舱时与干艇重心重合。排水或折叠后重心会变化。',...
 '艇壳采用现有 STL 侧视投影；泵口是模型坐标，非已确认的实物安装点。Z 向下为正；局部放大图不按比例。'},...
 'FontName','Microsoft YaHei','FontSize',12,'EdgeColor','none','Color',gray);
out=fullfile(root,'output','equal_pump_layout');if ~exist(out,'dir'),mkdir(out);end
file=fullfile(out,'pump_cg_side_view.png');exportgraphics(fig,file,'Resolution',145);
fprintf('PUMP_LAYOUT_FIGURE %s\n',file);
 function dimension(a,b,z,label,color)
  plot(ax,[a b],[z z],'-','Color',color,'LineWidth',1.3);
  plot(ax,[a a],[z-.035 z+.035],'-','Color',color,'LineWidth',1.3);
  plot(ax,[b b],[z-.035 z+.035],'-','Color',color,'LineWidth',1.3);
  text(ax,(a+b)/2,z+.07,label,'Color',color,'HorizontalAlignment','center','FontSize',13);
 end
end
