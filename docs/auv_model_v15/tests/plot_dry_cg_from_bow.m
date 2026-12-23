function file=plot_dry_cg_from_bow()
% Report existing V15 dry mass geometry without changing model parameters.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
% User's red point is the bow/bottom datum corner, not the fixed body origin.
ref=[P.geom.hull.center_b(1)+P.geom.hull.L/2;0;P.geom.hull.center_b(3)+P.geom.hull.H/2];
angles=[0 rad2deg(P.fold.delta_max)];rows=zeros(2,8);geoms=cell(2,1);
for k=1:2
 c=auv_command();c.fold_front_deg=angles(k);c.fold_rear_deg=angles(k);
 geoms{k}=auv_geometry(c,P);[~,dry]=auv_rigid_body_matrix(geoms{k},P);g=dry.center_of_gravity_b;
 rows(k,:)=[angles(k) dry.mass_total g' ref(1)-g(1) ref(3)-g(3) g(1)-(P.geom.hull.center_b(1)-P.geom.hull.L/2)];
end
assert(all(isfinite(rows(:))) && abs(rows(1,2)-rows(2,2))<1e-10);
wing_rows=[P.geom.front.wing.span/2 P.geom.front.wing.chord P.geom.front.wing.thickness P.geom.front.wing.area_each 2*P.geom.front.wing.area_each;...
 P.geom.rear.wing.span/2 P.geom.rear.wing.chord P.geom.rear.wing.thickness P.geom.rear.wing.area_each 2*P.geom.rear.wing.area_each];
out=fullfile(root,'output','dry_cg_bow');if ~exist(out,'dir'),mkdir(out);end
T=array2table(rows,'VariableNames',{'fold_deg','dry_mass_kg','cg_x_m','cg_y_m','cg_z_m','aft_from_bow_m','up_from_bottom_m','forward_from_stern_m'});
W=array2table(wing_rows,'VariableNames',{'single_span_m','chord_m','thickness_m','single_area_m2','pair_area_m2'},'RowNames',{'front','rear'});
writetable(T,fullfile(out,'dry_cg.csv'));writetable(W,fullfile(out,'wing_dimensions.csv'),'WriteRowNames',true);
save(fullfile(out,'report.mat'),'rows','wing_rows','ref','P');disp(T);disp(W);fprintf('BOW_BOTTOM_DATUM %.10f %.10f %.10f\n',ref);
fprintf('MESH_BOUNDS ');fprintf('%.10f ',[min(mesh.vertices_b);max(mesh.vertices_b)]');fprintf('\n');
blue=[.04 .38 .65];red=[.80 .15 .13];ink=[.12 .17 .24];gray=[.46 .51 .57];
fig=figure('Visible','off','Color','w','Position',[100 50 1500 1130]);clean=onCleanup(@()close(fig)); %#ok<NASGU>
annotation(fig,'textbox',[.045 .94 .92 .045],'String','干艇重心相对艇首下端 · V15 当前默认配重',...
 'FontName','Microsoft YaHei','FontSize',23,'FontWeight','bold','EdgeColor','none','Color',ink);
annotation(fig,'textbox',[.045 .901 .92 .035],'String','红点 A 为参考点；艇首朝左，向右为艇尾，向上为离开艇底方向',...
 'FontName','Microsoft YaHei','FontSize',14,'EdgeColor','none','Color',gray);
for k=1:2
 ax=axes(fig,'Position',[.055 .55-(k-1)*.34 .88 .30]);hold(ax,'on');
 patch(ax,'Vertices',[ref(1)-mesh.vertices_b(:,1),ref(3)-mesh.vertices_b(:,3)],'Faces',mesh.faces,...
 'FaceColor',[.84 .89 .94],'EdgeColor','none');
 g=rows(k,3:5)';u=rows(k,6);h=rows(k,7);geom=geoms{k};
 % Rod endpoints and wing centers use computed configuration; side profiles schematic.
 for j=1:2
  if j==1,hinge=P.geom.front.hinge_b;tip=geom.front_rod_tip_b;w=geom.r_fw;ch=P.geom.front.wing.chord;
  else,hinge=P.geom.rear.hinge_b;tip=geom.rear_rod_tip_b;w=geom.r_rw;ch=P.geom.rear.wing.chord;end
  plot(ax,ref(1)-[hinge(1) tip(1)],ref(3)-[hinge(3) tip(3)],'-','Color',gray,'LineWidth',2);
  plot(ax,ref(1)-w(1)+[-ch/2 ch/2],(ref(3)-w(3))*[1 1],'-','Color',blue,'LineWidth',5);
 end
 plot(ax,[0 P.geom.hull.L],[0 0],':','Color',gray,'LineWidth',1);
 plot(ax,[0 u],[h h],'--','Color',red,'LineWidth',1);
 plot(ax,[u u],[0 h],'--','Color',red,'LineWidth',1);
 plot(ax,0,0,'o','MarkerSize',10,'MarkerFaceColor',red,'MarkerEdgeColor','w','LineWidth',1.2);
 plot(ax,u,h,'p','MarkerSize',19,'MarkerFaceColor',red,'MarkerEdgeColor','w','LineWidth',1.2);
 text(ax,u,h+.095,'干艇重心 G','Color',red,'FontSize',14,'FontWeight','bold','HorizontalAlignment','center');
 text(ax,-.015,-.12,'A 艇首下端','Color',red,'FontSize',13,'HorizontalAlignment','left');
 text(ax,3.506,.48,'艇尾','Color',ink,'FontSize',13,'HorizontalAlignment','right');
 % Horizontal dimension at a fixed top datum, with clear extension lines.
 z=.65;plot(ax,[0 u],[z z],'-','Color',blue,'LineWidth',1.5);
 plot(ax,[0 0],[.03 z+.03],':','Color',blue);plot(ax,[u u],[h+.02 z+.03],':','Color',blue);
 plot(ax,[0 0],[z-.025 z+.025],'-','Color',blue,'LineWidth',1.5);
 plot(ax,[u u],[z-.025 z+.025],'-','Color',blue,'LineWidth',1.5);
 text(ax,u/2,z+.065,sprintf('向艇尾 %.4f m',u),'Color',blue,'FontSize',15,'HorizontalAlignment','center','FontWeight','bold');
 % Local height called out with a leader to the CG height and bottom baseline.
 dx=u+.52;plot(ax,[dx dx],[0 h],'-','Color',red,'LineWidth',1.5);
 plot(ax,[u+.03 dx+.04],[h h],':','Color',red);
 plot(ax,dx+[-.025 .025],[0 0],'-','Color',red,'LineWidth',1.5);
 plot(ax,dx+[-.025 .025],[h h],'-','Color',red,'LineWidth',1.5);
 text(ax,dx+.07,h/2,sprintf('向上\n%.4f m',h),'Color',red,'FontSize',14,'VerticalAlignment','middle');
 if k==1,label='水翼收起 0°';else,label='水翼完全展开 50°';end
 text(ax,-.04,.91,label,'Color',ink,'FontSize',18,'FontWeight','bold');
 set(ax,'DataAspectRatio',[1 1 1],'XLim',[-.17 4.02],'YLim',[-.85 1.03],'FontName','Microsoft YaHei');axis(ax,'off');
end
annotation(fig,'textbox',[.055 .14 .9 .06],'String',sprintf(...
 '展开后重心变化：向艇首 %.4f m，向下 %.4f m（收起 → 50°）',rows(1,6)-rows(2,6),rows(1,7)-rows(2,7)),...
 'FontName','Microsoft YaHei','FontSize',16,'EdgeColor','none','Color',ink);
annotation(fig,'textbox',[.055 .035 .90 .09],'String',...
 {'干艇：不含舱水；默认双推进器下移开关关闭，未载入会话或另调配重。左右重心偏移为 0。',...
 'A 按艇壳最前端 X 与艇底基准面 Z 的交点定义，对应截图红点的近似基准；不是已量取的 CAD 顶点。',...
 '距离沿艇体系水平 / 垂直方向量取，不是沿外壳的距离。艇壳用现有 STL；连杆、翼片仅示意。'},...
 'FontName','Microsoft YaHei','FontSize',12,'EdgeColor','none','Color',gray);
file=fullfile(out,'dry_cg_from_bow.png');set(fig,'PaperPositionMode','auto');print(fig,file,'-dpng','-r120');fprintf('FIGURE %s\n',file);
end
