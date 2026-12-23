function renderer=auv_gui_renderer(action,varargin)
% CAD display: renderer=auv_gui_renderer('init',axes,P)
%              renderer=auv_gui_renderer('update',renderer,state,command)
switch action
    case 'init',renderer=auv_gui_renderer_init(varargin{:});
    case 'update',renderer=auv_gui_renderer_update(varargin{:});
    otherwise,error('V15:RendererAction','未知绘图操作：%s',action);
end
end

function renderer = auv_gui_renderer_init(ax,parameters)
% AUV_GUI_RENDERER_INIT 初始化艇体、折叠机构、推进器几何显示。
cla(ax); hold(ax,'on');
renderer.transform=hgtransform('Parent',ax);
renderer.part_transforms=struct();
model_dir=fileparts(fileparts(mfilename('fullpath')));
renderer.cad=load(fullfile(model_dir,'data','cad_visual_20261007.mat'));
if nargin<2, parameters=struct(); end
renderer.parameters=auv_parameters(parameters);
% 该文件只描述原始显示网格的坐标/尺寸，不能覆盖仿真参数。
reference=jsondecode(fileread(fullfile(model_dir,'data','cad_visual_reference_20261007.json')));
renderer.cad=auv_gui_cad_geometry(renderer.cad,reference,renderer.parameters);
mesh.vertices_b=renderer.cad.hull_vertices; mesh.faces=renderer.cad.hull_faces;
% Two indexed colours avoid transmitting an Nx3 true-colour array whenever
% a few hull faces cross the waterline. CAD and physical STL are unchanged.
colormap(ax,[.62 .65 .68;.22 .52 .69]);
renderer.mesh_vertices_b=mesh.vertices_b;
renderer.mesh_face_centers_b=(mesh.vertices_b(mesh.faces(:,1),:)+mesh.vertices_b(mesh.faces(:,2),:)+mesh.vertices_b(mesh.faces(:,3),:))/3;
renderer.body=patch('Parent',renderer.transform,'Vertices',mesh.vertices_b,'Faces',mesh.faces,...
    'FaceColor','flat','CDataMapping','direct','FaceVertexCData',ones(size(mesh.faces,1),1),...
    'FaceAlpha',1,'EdgeColor','none',... % 艇壳不透明，避免大量三角面逐帧透明排序。
    'FaceLighting','gouraud','AmbientStrength',.45,'DiffuseStrength',.75,...
    'SpecularStrength',.18,'SpecularExponent',12);
renderer.water=patch(ax,'XData',[-3 3 3 -3],'YData',[-1.4 -1.4 1.4 1.4],...
    'ZData',renderer.parameters.buoy.waterline_depth*ones(1,4),'FaceColor',[.27 .69 .84],'FaceAlpha',.16,'EdgeColor',[.4 .65 .8],...
    'Tag','water_surface');
renderer.water_transform=hgtransform('Parent',ax);
set(renderer.water,'Parent',renderer.water_transform);
renderer.body_light=camlight(ax,'headlight');
renderer.front_arm=plot3(ax,nan,nan,nan,'Color',[.85 .35 .12],'LineWidth',3);
renderer.rear_arm=plot3(ax,nan,nan,nan,'Color',[.85 .35 .12],'LineWidth',3);
renderer.propeller=plot3(ax,nan,nan,nan,'d','Color',[.05 .65 .38],...
    'MarkerFaceColor',[.05 .65 .38],'MarkerSize',6,'Tag','rear_propeller');
renderer.fixed_propeller=plot3(ax,nan,nan,nan,'d','Color',[.55 .18 .72],...
    'MarkerFaceColor',[.55 .18 .72],'MarkerSize',7,'Tag','fixed_tail_propeller');
renderer.fixed_mount=plot3(ax,nan,nan,nan,'Color',[.45 .2 .55],'LineWidth',2,'Tag','fixed_tail_mount');
parts={'front_port','front_starboard','rear_port','rear_starboard',...
    'front_primary','front_secondary','rear_primary','rear_secondary',...
    'mid_port','mid_starboard','folding_prop','fixed_prop','rudder'};
tags={'front_left_wing','front_right_wing','rear_left_wing','rear_right_wing',...
    'front_primary_rod','front_secondary_rod','rear_primary_rod','rear_secondary_rod',...
    'fixed_side_port_18deg','fixed_side_starboard_18deg','folding_tail_pod','fixed_tail_pod','vertical_fin'};
for j=1:numel(parts)
    n=parts{j}; v=renderer.cad.([n '_vertices']);
    color=[.85 .35 .12];
    if j<=4
        color=[.12 .35 .85];
    elseif j==9, color=[.95 .55 .10]; % 左舷侧翼：橙色
    elseif j==10, color=[.12 .70 .65]; % 右舷侧翼：青色
    elseif j==11, color=[.05 .65 .38];
    elseif j==12, color=[.55 .18 .72];
    elseif j==13, color=[.28 .32 .38];
    end
    renderer.cad.([n '_vertices'])=v;
    renderer.part_transforms.(n)=hgtransform('Parent',renderer.transform);
    renderer.parts.(n)=patch('Parent',renderer.part_transforms.(n),'Vertices',v,...
        'Faces',renderer.cad.([n '_faces']),'FaceColor',color,'EdgeColor','none',...
        'FaceLighting','gouraud','Tag',tags{j});
    if j==9,renderer.parts.(n).DisplayName='左舷侧翼（艇体系 Y<0，橙色）';end
    if j==10,renderer.parts.(n).DisplayName='右舷侧翼（艇体系 Y>0，青色）';end
end

annotations={'propeller','fixed_propeller','fixed_mount'};
for j=1:numel(annotations),set(renderer.(annotations{j}),'Parent',renderer.transform);end
renderer.propeller_marker_transform=hgtransform('Parent',renderer.transform);
set(renderer.propeller,'Parent',renderer.propeller_marker_transform);
positions=[renderer.parameters.piston.front_position_b,renderer.parameters.piston.rear_position_b];
[cy,cz,cx]=cylinder(renderer.parameters.piston.cylinder_diameter_m/2,24);
cx=(cx-.5)*renderer.parameters.piston.cylinder_length_m;
for k=1:2
    center=positions(:,k);
    surf(ax,cx+center(1),cy+center(2),cz+center(3),'Parent',renderer.transform,...
        'FaceColor',[.92 .68 .12],'EdgeColor','none','FaceAlpha',.5);
end
renderer.cb_base=plot3(ax,nan,nan,nan,'o','Parent',renderer.transform,...
    'MarkerFaceColor',[.15 .85 .25],'MarkerEdgeColor','k','MarkerSize',9,'Tag','buoyancy_center_base');
renderer.cb_total=plot3(ax,nan,nan,nan,'d','Parent',renderer.transform,...
    'MarkerFaceColor',[.85 .2 .85],'MarkerEdgeColor','k','MarkerSize',9,'Tag','buoyancy_center_total');
renderer.top_vent=plot3(ax,nan,nan,nan,'o','Parent',renderer.transform,...
    'Color',[1 .45 .05],'LineWidth',2,'MarkerSize',10,'Tag','top_vent_position',...
    'DisplayName','顶部通气口（模型位置）');
renderer.vent_riser=plot3(ax,nan,nan,nan,'-','Parent',renderer.transform,...
    'Color',[1 .45 .05],'LineWidth',2,'Tag','top_vent_riser','DisplayName','通气孔升高示意');
renderer.glide_rudder=patch('Parent',renderer.transform,'Vertices',nan(4,3),'Faces',[1 2 3 4],...
    'FaceColor',[.88 .12 .12],'EdgeColor',[.35 .06 .06],'FaceAlpha',1,...
    'Tag','rear_rod_glide_rudder','DisplayName','后支杆小尾舵（尺寸示意）','Visible','off');
hold(ax,'off');
end

function renderer=auv_gui_renderer_update(renderer,state,command,buoyancy)
% 构型及已计算的基础/总浮心显示，不在绘图器中计算受力。
if nargin<4,buoyancy=struct();end
base=nan(3,1);total=nan(3,1);
if isfield(buoyancy,'base_buoyancy_N') && buoyancy.base_buoyancy_N>0,base=buoyancy.base_center_b;end
if isfield(buoyancy,'center_of_total_buoyancy_b'),total=buoyancy.center_of_total_buoyancy_b;end
set(renderer.cb_base,'XData',base(1),'YData',base(2),'ZData',base(3));
set(renderer.cb_total,'XData',total(1),'YData',total(2),'ZData',total(3));
vent=renderer.parameters.flood.vent.position_b;
set(renderer.top_vent,'XData',vent(1),'YData',vent(2),'ZData',vent(3));
base_vent=renderer.parameters.flood.vent.base_position_b;
vent_visible='off';if renderer.parameters.flood.vent.riser_enable,vent_visible='on';end
set(renderer.vent_riser,'XData',[base_vent(1) vent(1)],'YData',[base_vent(2) vent(2)],...
 'ZData',[base_vent(3) vent(3)],'Visible',vent_visible);
model_diag.geometry=auv_geometry(command,renderer.parameters);
g=model_diag.geometry;
eta=state(1:6); R=rotation_321(eta(4),eta(5),eta(6)); p=eta(1:3);
T=[R p;0 0 0 1];
if ~isfield(renderer,'last_body_transform') || max(abs(T(:)-renderer.last_body_transform(:)))>1e-9
    set(renderer.transform,'Matrix',T);renderer.last_body_transform=T;
end
if isfield(renderer,'mesh_face_centers_b')
    z=renderer.mesh_face_centers_b*R(3,:)'+p(3);
    submerged=z>=renderer.parameters.buoy.waterline_depth;
    if ~isequal(submerged,renderer.body.UserData)
        colors=1+double(submerged);
        set(renderer.body,'FaceVertexCData',colors,'UserData',submerged);
    end
end
if ~isfield(renderer,'last_water_position') || norm(p(1:2)-renderer.last_water_position)>1e-9
    set(renderer.water_transform,'Matrix',[eye(3),[p(1:2);0];0 0 0 1]);
    renderer.last_water_position=p(1:2);
end
rf=g.front_hinge_b; rr=g.rear_hinge_b;
configuration=[command.fold_front_deg;command.fold_rear_deg;renderer.parameters.geom.main_wing_installation_deg(:);g.side_wing_rotation_deg];
geometry_changed=~isfield(renderer,'last_configuration') || ~isequal(configuration,renderer.last_configuration);
if geometry_changed
set(renderer.front_arm,'Visible','off'); set(renderer.rear_arm,'Visible','off');
P=renderer.parameters;
Rf=g.R_f_arm*ry(-P.geom.front.arm.zero_angle)';
Rr=g.R_r_arm*(ry(P.geom.rear.arm.zero_angle)*diag([-1 1 -1]))';
update_part(renderer,'front_primary',Rf,P.geom.front.hinge_b,rf);
update_part(renderer,'front_secondary',Rf,P.geom.front.secondary_hinge_b,g.front_secondary_hinge_b);
update_part(renderer,'rear_primary',Rr,P.geom.rear.hinge_b,rr);
update_part(renderer,'rear_secondary',Rr,P.geom.rear.secondary_hinge_b,g.rear_secondary_hinge_b);
names={'front_port','front_starboard','rear_port','rear_starboard'};
points=[g.r_fwl,g.r_fwr,g.r_rwl,g.r_rwr];
for j=1:4
    if j<=2
        part=P.geom.front; Rw=g.R_wfl; if j==2,Rw=g.R_wfr;end
        R0=ry(-part.arm.zero_angle);
    else
        part=P.geom.rear; Rw=g.R_wrl; if j==4,Rw=g.R_wrr;end
        R0=ry(part.arm.zero_angle)*diag([-1 1 -1]);
    end
    wing=part.wing;
    reference=part.hinge_b+R0*[part.arm.L+wing.offset_tip_local(1);0;wing.offset_tip_local(3)]+...
        wing.offset_tip_b+R0*[0;(2*mod(j+1,2)-1)*wing.half_span;0];
    update_part(renderer,names{j},Rw,reference,points(:,j));
end
% CAD基准网格已含原安装角；仅施加整片侧翼转动增量，避免重复叠加安装角。
side_names={'port','starboard'};side_rotations={g.R_mid_port,g.R_mid_starboard};
for j=1:2
    side=side_names{j};sgn=2*j-3;
    R0=cad_rx(sgn*P.midwing.mount_angle)*cad_ry(P.midwing.(['fixed_incidence_' side]));
    reference=P.midwing.(['position_' side '_b']);
    update_part(renderer,['mid_' side],side_rotations{j}*R0',reference,reference);
end
prop0=P.geom.rear.hinge_b+(ry(P.geom.rear.arm.zero_angle)*diag([-1 1 -1]))*...
    [P.geom.rear.arm.L+P.geom.prop.offset_rear_tip_local(1);0;P.geom.prop.offset_rear_tip_local(3)]+P.geom.prop.offset_rear_tip_b;
update_part(renderer,'folding_prop',g.R_prop,prop0,g.r_prop);
update_part(renderer,'fixed_prop',g.R_fixed_prop,P.fixed_prop.position_b,g.r_fixed_prop);
set(renderer.propeller_marker_transform,'Matrix',[eye(3),g.r_prop;0 0 0 1]);
set(renderer.propeller,'XData',0,'YData',0,'ZData',0);
renderer.last_configuration=configuration;
end

fp=g.r_fixed_prop;
% Use the same attached-rudder centre and joint motion as the force model.
P=renderer.parameters;mount=auv_glide_tail_geometry(command,P,g);
axis=mount.axis_b/norm(mount.axis_b);chord=mount.chord0_b-dot(mount.chord0_b,axis)*axis;chord=chord/norm(chord);
normal=cross(axis,chord);delta=0;
surface=isfield(buoyancy,'immersion') && buoyancy.immersion>0 && buoyancy.immersion<1;
if surface && all(abs(deg2rad([command.fold_front_deg;command.fold_rear_deg])-P.fold.delta_max)<=P.glide_tail.fold_tolerance_rad) && ...
        abs(deg2rad(command.fold_front_deg-command.fold_rear_deg))<=P.glide_tail.sync_tolerance_rad
    delta=min(max(deg2rad(command.glide_rudder_deg),-P.glide_tail.delta_limit),P.glide_tail.delta_limit);
end
chord=cos(delta)*chord+sin(delta)*normal;span=P.glide_tail.area/max(P.glide_tail.chord,1e-6);
vertices=(mount.position_b+chord*(P.glide_tail.chord/2)*[-1 1 1 -1]+axis*(span/2)*[-1 -1 1 1])';
if ~isfield(renderer,'last_glide_vertices') || ~isequal(vertices,renderer.last_glide_vertices)
    set(renderer.glide_rudder,'Vertices',vertices);renderer.last_glide_vertices=vertices;
end
visibility='off';if mount.exposed_fraction>0,visibility='on';end
if ~strcmp(renderer.glide_rudder.Visible,visibility),renderer.glide_rudder.Visible=visibility;end
if geometry_changed
    set(renderer.fixed_propeller,'XData',fp(1),'YData',fp(2),'ZData',fp(3));
mount=[g.fixed_prop_mount_b,fp];set(renderer.fixed_mount,'XData',mount(1,:),'YData',mount(2,:),'ZData',mount(3,:));
end
renderer=follow_view(renderer,p);
if geometry_changed
    ax=get(renderer.transform,'Parent');
    text=sprintf('V15 构型预览 | 前/后折叠 %.1f / %.1f°',command.fold_front_deg,command.fold_rear_deg);
    if ~strcmp(ax.Title.String,text),ax.Title.String=text;end
end
end
function renderer=follow_view(renderer,p)
ax=get(renderer.transform,'Parent');
if isvalid(ax)
    % 鼠标旋转/缩放后相机可能为手动模式，随艇平移但保留用户视角。
    delta=zeros(1,3);
    if isfield(renderer,'last_view_position')
        delta=(p(:)-renderer.last_view_position(:))';
        % 物体仍逐帧更新；在视窗内保留相机范围，避免微小平移不断重排轴标签。
        span=[diff(ax.XLim),diff(ax.YLim),diff(ax.ZLim)];
        if all(abs(delta)<.02*span),return;end
    end
    position_manual=strcmp(ax.CameraPositionMode,'manual');
    target_manual=strcmp(ax.CameraTargetMode,'manual');
    camera_position=ax.CameraPosition; camera_target=ax.CameraTarget;
    xr=xlim(ax); yr=ylim(ax); zr=zlim(ax);
    xspan=diff(xr); yspan=diff(yr); zspan=diff(zr);
    if any(~isfinite([xspan yspan zspan])) || min([xspan yspan zspan])<=0
        xspan=5; yspan=4; zspan=4;
    end
    xlim(ax,p(1)+[-xspan/2 xspan/2]); ylim(ax,p(2)+[-yspan/2 yspan/2]);
    zlim(ax,p(3)+[-zspan/2 zspan/2]);
    if position_manual, ax.CameraPosition=camera_position+delta; end
    if target_manual, ax.CameraTarget=camera_target+delta; end
    renderer.last_view_position=p(:);
end
end

function update_part(renderer,name,R,reference,current)
if isfield(renderer,'part_transforms')
    set(renderer.part_transforms.(name),'Matrix',[R,current(:)-R*reference(:);0 0 0 1]);
else
    v=renderer.cad.([name '_vertices']);
    set(renderer.parts.(name),'Vertices',(R*(v'-reference(:))+current(:))');
end
end
function R=ry(t),R=[cos(t) 0 sin(t);0 1 0;-sin(t) 0 cos(t)];end
function R=rotation_321(phi,theta,psi), R=[cos(psi)*cos(theta),cos(psi)*sin(theta)*sin(phi)-sin(psi)*cos(phi),cos(psi)*sin(theta)*cos(phi)+sin(psi)*sin(phi);sin(psi)*cos(theta),sin(psi)*sin(theta)*sin(phi)+cos(psi)*cos(phi),sin(psi)*sin(theta)*cos(phi)-cos(psi)*sin(phi);-sin(theta),cos(theta)*sin(phi),cos(theta)*cos(phi)]; end

function cad=auv_gui_cad_geometry(cad,reference,P)
% 原始显示网格按主模型参数缩放/定位；reference仅为网格测量基准。
% 不用CAD来源记录中的尺寸覆盖P。原始MAT中的侧翼已为18deg。
base=reference.geom.hull; target=P.geom.hull;
cad.hull_vertices=scale_at(cad.hull_vertices,base.center_b,target.center_b,...
    [target.L/base.L;target.W/base.W;target.H/base.H],eye(3),eye(3));
for sides={'front','rear'}
    side=sides{1}; b=reference.geom.(side); t=P.geom.(side);
    if strcmp(side,'front')
        Rb=cad_ry(-b.arm.zero_angle); Rt=cad_ry(-t.arm.zero_angle);
    else
        Rb=cad_ry(b.arm.zero_angle)*diag([-1 1 -1]);
        Rt=cad_ry(t.arm.zero_angle)*diag([-1 1 -1]);
    end
    for rods={'primary','secondary'}
        rod=rods{1}; name=[side '_' rod '_vertices'];
        if strcmp(rod,'primary'), rb=b.hinge_b;rt=t.hinge_b;
        else,rb=b.secondary_hinge_b;rt=t.secondary_hinge_b;end
        cad.(name)=scale_at(cad.(name),rb,rt,...
            [t.arm.L/b.arm.L;t.arm.W/b.arm.W;t.arm.H/b.arm.H],Rb,Rt);
    end
    % 末端的实际位置由机构计算，参考中心记录不替代机构几何。
    local=[t.arm.L+t.wing.offset_tip_local(1);0;t.wing.offset_tip_local(3)];
    center=t.hinge_b+Rt*local+t.wing.offset_tip_b;
    for wings={'port','starboard'}
        wing=wings{1}; sign_y=1;if strcmp(wing,'port'),sign_y=-1;end
        rb=b.wing.reference_center_b+[0;sign_y*b.wing.half_span;0];
        rt=center+Rt*[0;sign_y*t.wing.half_span;0];
        name=[side '_' wing '_vertices'];
        cad.(name)=scale_at(cad.(name),rb,rt,...
            [t.wing.chord/b.wing.cad_original_chord;...
             t.wing.span/b.wing.span;t.wing.thickness/b.wing.thickness],eye(3),eye(3));
    end
end
for wings={'port','starboard'}
    wing=wings{1}; sign_y=1;if strcmp(wing,'port'),sign_y=-1;end
    rb=reference.midwing.(['position_' wing '_b']);
    rt=P.midwing.(['position_' wing '_b']);
    Rb=cad_rx(sign_y*reference.midwing.mount_angle)*cad_ry(reference.midwing.(['fixed_incidence_' wing]));
    Rt=cad_rx(sign_y*P.midwing.mount_angle)*cad_ry(P.midwing.(['fixed_incidence_' wing]));
    name=['mid_' wing '_vertices'];
    cad.(name)=scale_at(cad.(name),rb,rt,...
        [P.geom.midwing.chord/reference.geom.midwing.chord;...
         P.geom.midwing.span/reference.geom.midwing.span;...
         P.geom.midwing.thickness/reference.geom.midwing.thickness],Rb,Rt);
end
% 左右翼采用同一CAD轮廓镜像；安装位置/角度仍分别取主模型参数。
if isfield(P.geom,'lateral_symmetry_enable') && P.geom.lateral_symmetry_enable
    for ends={'front','rear'}
        name=ends{1};part=P.geom.(name);
        if strcmp(name,'front'),R0=cad_ry(-part.arm.zero_angle);
        else,R0=cad_ry(part.arm.zero_angle)*diag([-1 1 -1]);end
        center=part.hinge_b+R0*[part.arm.L+part.wing.offset_tip_local(1);0;part.wing.offset_tip_local(3)]+part.wing.offset_tip_b;
        left=center+R0*[0;-part.wing.half_span;0];right=center+R0*[0;part.wing.half_span;0];
        cad.([name '_starboard_vertices'])=(diag([1 -1 1])*(cad.([name '_port_vertices'])'-left)+right)';
        faces=cad.([name '_port_faces']);cad.([name '_starboard_faces'])=faces(:,[1 3 2]);
    end
    Rp=cad_rx(-P.midwing.mount_angle)*cad_ry(P.midwing.fixed_incidence_port);
    Rs=cad_rx(P.midwing.mount_angle)*cad_ry(P.midwing.fixed_incidence_starboard);
    local=Rp'*(cad.mid_port_vertices'-P.midwing.position_port_b);
    cad.mid_starboard_vertices=(Rs*diag([1 -1 1])*local+P.midwing.position_starboard_b)';
    cad.mid_starboard_faces=cad.mid_port_faces(:,[1 3 2]);
end
b=reference.geom.rear;t=P.geom.rear;
rb=b.hinge_b+cad_ry(b.arm.zero_angle)*diag([-1 1 -1])*[b.arm.L;0;0]+reference.geom.prop.offset_rear_tip_b;
rt=t.hinge_b+cad_ry(t.arm.zero_angle)*diag([-1 1 -1])*...
    [t.arm.L+P.geom.prop.offset_rear_tip_local(1);0;P.geom.prop.offset_rear_tip_local(3)]+P.geom.prop.offset_rear_tip_b;
cad.folding_prop_vertices=scale_at(cad.folding_prop_vertices,rb,rt,...
    [P.geom.prop.length/reference.geom.prop.length;...
     repmat(P.geom.prop.housing_diameter/reference.geom.prop.housing_diameter,2,1)],eye(3),eye(3));
cad.fixed_prop_vertices=scale_at(cad.fixed_prop_vertices,reference.fixed_prop.position_b,...
    P.fixed_prop.position_b,[P.fixed_prop.length/reference.fixed_prop.length;...
    repmat(P.fixed_prop.housing_diameter/reference.fixed_prop.housing_diameter,2,1)],eye(3),eye(3));
cad.rudder_vertices=scale_at(cad.rudder_vertices,reference.rudder.position_b,P.rudder.position_b,...
    [P.rudder.chord/reference.rudder.chord;1;P.rudder.span/reference.rudder.span],eye(3),eye(3));
end

function vertices=scale_at(vertices,base,target,scale,Rbase,Rtarget)
vertices=(Rtarget*(scale(:).*(Rbase'*(vertices'-base(:))))+target(:))';
end
function R=cad_ry(t), R=[cos(t) 0 sin(t);0 1 0;-sin(t) 0 cos(t)];end
function R=cad_rx(t), R=[1 0 0;0 cos(t) -sin(t);0 sin(t) cos(t)];end
