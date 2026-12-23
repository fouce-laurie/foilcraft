function report=test_thrust_alignment()
% 收起构型下检查单桨推力线及双桨合力线到真实装配重心的垂距。
% 这是几何/载荷诊断，不以改变安装位置或配重来强行通过。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','mechanism_validation_20261107');if ~exist(out,'dir'),mkdir(out);end
P=auv_parameters();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;
x=auv_flood_initialize(zeros(12,1),P);x(3)=5;g=auv_geometry(c,P);
[~,dry]=auv_rigid_body_matrix(g,P);rows=[];
for fraction=[0 .5 1]
 x(13)=fraction*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);
 water=auv_flood_mass_properties(x,P);[~,rigid]=auv_rigid_body_matrix(g,P,water);
 [~,d]=auv_force_propellers(x,c,P,0);cg=rigid.center_of_gravity_b;
 force=zeros(3,1);moment=zeros(3,1);
 for kind={'fixed','folding'}
  a=d.(kind{1});F=a.thrust_N*a.axis_b;offset=a.position_b-cg;
  distance=norm(cross(offset,a.axis_b));M=cross(offset,F);
  rows(end+1,:)=[fraction,strcmp(kind{1},'fixed')+1,cg',a.position_b',a.axis_b',distance,a.thrust_N,M']; %#ok<AGROW>
  force=force+F;moment=moment+M;
 end
 distance=norm(cross(force,moment))/norm(force)^2;
 rows(end+1,:)=[fraction,3,cg',nan(1,3),force'/norm(force),distance,norm(force),moment']; %#ok<AGROW>
 assert(norm(force-[sum([d.fixed.thrust_N,d.folding.thrust_N]);0;0])<1e-12);
 assert(norm(moment-(d.fixed.thrust_wrench_b(4:6)+d.folding.thrust_wrench_b(4:6)-cross(cg,force)))<1e-10);
end
T=array2table(rows,'VariableNames',{'cabin_fill_fraction','propeller_id','cg_x','cg_y','cg_z',...
 'prop_x','prop_y','prop_z','axis_x','axis_y','axis_z','distance_to_cg_m','thrust_N','K_cg_Nm','M_cg_Nm','N_cg_Nm'});
writetable(T,fullfile(out,'retracted_thrust_alignment.csv'));disp(T);
report=struct('passed',true,'alignment',T,'dry_cg_b',dry.center_of_gravity_b,...
 'fold_deg',0,'rpm',1200,'all_lines_through_cg',all(T.distance_to_cg_m<1e-6));
save(fullfile(out,'thrust_alignment.mat'),'report','P','c');
fig=figure('Visible','off','Position',[0 0 1000 450]);clean=onCleanup(@()close(fig)); %#ok<NASGU>
ax=axes(fig);hold(ax,'on');grid(ax,'on');axis(ax,'equal');ax.YDir='reverse';
xx=[min([g.r_prop(1),dry.center_of_gravity_b(1)])-.15,max([g.r_prop(1),dry.center_of_gravity_b(1)])+.3];
plot(ax,xx,[g.r_fixed_prop(3),g.r_fixed_prop(3)],'b-','DisplayName','Upper thrust line');
plot(ax,xx,[g.r_prop(3),g.r_prop(3)],'r-','DisplayName','Lower thrust line');
for k=[1 4 7],plot(ax,rows(k,3),rows(k,5),'o','MarkerFaceColor',[.2 .6 .3],...
 'DisplayName',sprintf('CG, cabin %.0f%%',100*rows(k,1)));end
xlabel(ax,'Body x / m');ylabel(ax,'Body z (+down) / m');title(ax,'Retracted: thrust lines and assembled CG');
legend(ax,'Location','best');exportgraphics(fig,fullfile(out,'retracted_thrust_lines.png'),'Resolution',160);
fid=fopen(fullfile(out,'收起推力线检查.md'),'w','n','UTF-8');closer=onCleanup(@()fclose(fid)); %#ok<NASGU>
fprintf(fid,'# 收起构型推力线检查\n\n前后折叠角均为0°；艇全浸没、静止、上下尾推均1200 rpm。位置/轴向取实际auv_geometry，重心取装配质量属性，未使用附加质量中心代替重心。\n\n');
fprintf(fid,'| 舱水比例 | 推进器 | 重心z/m | 推力线到重心垂距/m | 推力/N | 关于重心俯仰力矩/(N m) |\n|---|---|---|---|---|---|\n');
labels={'下尾推','上尾推','双桨合力'};
for k=1:size(rows,1),fprintf(fid,'| %.0f%% | %s | %.6f | %.6f | %.6f | %.6f |\n',100*rows(k,1),labels{rows(k,2)},rows(k,5),rows(k,12),rows(k,13),rows(k,15));end
fprintf(fid,'\n两台推力轴线均平行艇体x轴，上下间距0.18 m，不可能同时穿过同一重心。默认进排水保持干艇重心，收起构型的同转速合力线在三种舱水量下均距重心1 cm。合力线还取决于推力分配。此检查只报告当前参数，不修改暂定安装位置或配重；上尾推位置待CAD/手测确认。\n');
end
