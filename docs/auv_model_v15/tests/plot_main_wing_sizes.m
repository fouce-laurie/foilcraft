function file=plot_main_wing_sizes()
% Show parameter-defined front/rear wings; no CAD measurement or model edit.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.fold_front_deg=50;c.fold_rear_deg=50;g=auv_geometry(c,P);
assert(g.r_fw(1)>g.r_rw(1),'Front wing must be forward (+X) of rear wing.');
m=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
ref=[P.geom.hull.center_b(1)+P.geom.hull.L/2;0;P.geom.hull.center_b(3)+P.geom.hull.H/2];
colors={[.04 .40 .70],[.53 .24 .65]};ink=[.12 .18 .25];gray=[.43 .49 .55];
fig=figure('Visible','off','Color','w','Position',[100 60 1500 1130]);clean=onCleanup(@()close(fig)); %#ok<NASGU>
annotation(fig,'textbox',[.05 .94 .9 .045],'String','前、后主水翼位置与尺寸 · 当前模型参数',...
 'FontName','Microsoft YaHei','FontSize',23,'FontWeight','bold','Color',ink,'EdgeColor','none');
annotation(fig,'textbox',[.05 .90 .9 .035],'String','艇首在左，艇尾在右；蓝色 = 前翼，紫色 = 后翼。以下数值未重新量取 CAD。',...
 'FontName','Microsoft YaHei','FontSize',14,'Color',gray,'EdgeColor','none');
ax=axes(fig,'Position',[.06 .56 .88 .30]);hold(ax,'on');
patch(ax,'Vertices',[ref(1)-m.vertices_b(:,1),ref(3)-m.vertices_b(:,3)],'Faces',m.faces,...
 'FaceColor',[.84 .89 .94],'EdgeColor','none');
text(ax,0,.60,'← 艇首','FontSize',16,'Color',ink,'FontWeight','bold');
text(ax,3.50,.60,'艇尾 →','FontSize',16,'Color',ink,'FontWeight','bold','HorizontalAlignment','right');
for j=1:2
 if j==1,h=P.geom.front.hinge_b;tip=g.front_rod_tip_b;w=g.r_fw;W=P.geom.front.wing;name='前主水翼';
 else,h=P.geom.rear.hinge_b;tip=g.rear_rod_tip_b;w=g.r_rw;W=P.geom.rear.wing;name='后主水翼';end
 xy=[ref(1)-w(1),ref(3)-w(3)];
 plot(ax,ref(1)-[h(1) tip(1)],ref(3)-[h(3) tip(3)],'-','Color',gray,'LineWidth',2.5);
 plot(ax,xy(1)+[-W.chord/2 W.chord/2],xy(2)*[1 1],'-','Color',colors{j},'LineWidth',7);
 text(ax,xy(1),xy(2)-.16,sprintf('%s\n弦长 %.2f m',name,W.chord),...
 'FontSize',15,'Color',colors{j},'FontWeight','bold','HorizontalAlignment','center');
end
text(ax,1.75,.48,'侧视 · 机构完全展开 50°','FontSize',13,'Color',gray,'HorizontalAlignment','center');
set(ax,'DataAspectRatio',[1 1 1],'XLim',[-.35 3.95],'YLim',[-1.16 .77],'FontName','Microsoft YaHei');axis(ax,'off');
for j=1:2
 if j==1,W=P.geom.front.wing;name='前翼 · 单片俯视';else,W=P.geom.rear.wing;name='后翼 · 单片俯视';end
 ax2=axes(fig,'Position',[.07+(j-1)*.47 .22 .39 .25]);hold(ax2,'on');b=W.span/2;ch=W.chord;
 patch(ax2,[0 b b 0],[0 0 ch ch],colors{j},'FaceAlpha',.20,'EdgeColor',colors{j},'LineWidth',2);
 plot(ax2,[0 b],[-.04 -.04],'-','Color',colors{j},'LineWidth',1.2);
 plot(ax2,[0 0],[-.05 -.03],'-','Color',colors{j});plot(ax2,[b b],[-.05 -.03],'-','Color',colors{j});
 text(ax2,b/2,-.07,sprintf('单片有效展长 %.5f m',b),'FontSize',14,'Color',ink,'HorizontalAlignment','center');
 plot(ax2,[b+.025 b+.025],[0 ch],'-','Color',colors{j},'LineWidth',1.2);
 text(ax2,b+.035,ch/2,sprintf('弦长\n%.2f m',ch),'FontSize',14,'Color',ink);
 text(ax2,b/2,ch+.05,name,'FontSize',17,'FontWeight','bold','Color',colors{j},'HorizontalAlignment','center');
 text(ax2,b/2,ch/2,sprintf('单片面积\n%.5f m²',W.area_each),'FontSize',15,'Color',colors{j},'FontWeight','bold','HorizontalAlignment','center');
 set(ax2,'DataAspectRatio',[1 1 1],'XLim',[-.035 .53],'YLim',[-.11 .285],'FontName','Microsoft YaHei');axis(ax2,'off');
 annotation(fig,'textbox',[.08+(j-1)*.47 .15 .40 .06],'String',...
 sprintf('左右合计面积 %.5f m²\n包络厚度约 %.2f mm',2*W.area_each,1000*W.thickness),...
 'FontName','Microsoft YaHei','FontSize',15,'Color',colors{j},'EdgeColor','none');
end
annotation(fig,'textbox',[.055 .035 .90 .075],'String',...
 {'面积 = 单片有效展长 × 弦长；矩形为等效平面示意，不代表真实翼型轮廓。',...
 '左右有效展长合计均为 0.74167 m，不等于包含中间安装间隔的翼尖总跨度。',...
 '数据来源：model/auv_parameters.m 的 front.wing / rear.wing；前后由模型 +X 向前的约定确定。'},...
 'FontName','Microsoft YaHei','FontSize',12,'Color',gray,'EdgeColor','none');
out=fullfile(root,'output','dry_cg_bow');if ~exist(out,'dir'),mkdir(out);end
file=fullfile(out,'front_rear_wing_sizes.png');set(fig,'PaperPositionMode','auto');print(fig,file,'-dpng','-r120');fprintf('FIGURE %s\n',file);
end
