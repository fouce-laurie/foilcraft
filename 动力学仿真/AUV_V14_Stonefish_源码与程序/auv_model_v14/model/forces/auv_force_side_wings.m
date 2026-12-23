function [tau,detail]=auv_force_side_wings(state,command,P,time) %#ok<INUSD>
% 代表的力：中部左右侧翼的升力、阻力及力矩；支持整片转角的准静态控制。
% 包含内容：两片固定侧翼的升力、弦向/法向来流阻力、展向阻力及对应力矩和翼面力偶。
% 调用状态：沿用侧翼受力并已接入外部载荷汇总；四片主翼另在主翼机构脚本计算。
% 中部两片固定侧翼机构：沿用V12局部来流、湿面积积分和近自由面修正。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% 所需参数：P.geom.midwing.span/chord/thickness [m]；P.midwing.area_each [m^2]、area_each_user_override。
% 所需参数：P.midwing.position_port_b/position_starboard_b [m]、mount_angle/fixed_incidence_port/starboard [rad]。
% 所需参数：P.midwing.rotation.enable、trim_deg/min_deg/max_deg [左;右，deg]；转角进入几何、湿面积和来流计算。
% 所需参数：P.hydro.midwing.*：enable、use_common_table、use_pressure_center_table、incidence、CL_alpha、CD0、K、CL_max、alpha_stall、CM0、Cy。
% 所需参数：P.hydro.foil_*：攻角[deg]、CL/CD表、压力中心[m]、大攻角CD90、表格对称开关和速度平滑宽度[m/s]。
% 所需参数：P.hydro.min_speed [m/s]、underwater_drag_enable、glide_KL_min/glide_KD_surface、glide_KL_depth/glide_KD_depth。
% 所需参数：P.surface.enable、foil_integration_enable、foil_empirical_enable、foil_quadrature_subdivisions、foil_depth_coefficient、foil_wave_drag_scale。
% 所需参数：P.unified.near_surface_drag_depth [-]；P.env.rho/g/current_n；P.buoy.waterline_depth [m]。
% 输入：state位姿/速度；command.side_wing_rotation_deg=[左;右]整片转角增量[deg]；不含转角速率水动力。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。

a=auv_force_context(state,command,P);g=a.geometry;foil=P.geom.midwing;
% Use the same resolution for wet-area normalization and the force rule.
if norm(a.nu(4:6))*hypot(foil.chord,foil.span)/2 > ...
        P.surface.foil_strip_velocity_variation_limit*max(norm(a.nu_r(1:3)),P.hydro.min_speed)
 P.surface.foil_strip_enable=false;
end
foil.area_each=P.midwing.area_each;foil.area_each_user_override=P.midwing.area_each_user_override;
names={'port','starboard'};positions=[g.r_mid_port,g.r_mid_starboard];rotations={g.R_mid_port,g.R_mid_starboard};
tau=zeros(6,1);detail=struct('source','V12_fixed_side_wings');
for j=1:2
 r=positions(:,j);Q=rotations{j};H=state(3)+a.normal'*r-P.buoy.waterline_depth;
 if P.surface.foil_integration_enable
  wet=foil_wet_fraction(foil,Q,a.normal,H,r,P);
 else
  wet=auv_component_immersion(state,r,Q,[foil.chord;foil.span;foil.thickness],P);
 end
 [part,aux,formula]=foil_wrench(a.nu_r(1:3),a.nu(4:6),r,Q,P.hydro.midwing,foil,0,wet,P,H,zeros(3,1),a.normal,0,false);
 tau=tau+part;
 if nargout<2,continue;end
 detail.(names{j})=struct('wrench_b',part,'lift_N',aux(1),'drag_N',aux(2),'alpha_rad',aux(3),'formula',formula,...
     'position_b',r,'rotation_b',Q,'wet_fraction',wet,...
     'rotation_command_deg',command.side_wing_rotation_deg(j),...
     'rotation_requested_deg',g.side_wing_rotation_requested_deg(j),...
     'rotation_applied_deg',g.side_wing_rotation_deg(j),...
     'rotation_limited',g.side_wing_rotation_limited(j),'rotation_enabled',logical(P.midwing.rotation.enable));
end
end
function [tau,aux,detail]=foil_wrench(v_origin,omega,r_cp,R_bw,hydro,foil,inc,imm,P,H,rdot_cp,normal,fold_rate,is_main)
% Evaluate starboard in reflected coordinates so mirror quadrature points and
% all reductions have identical order. Polar vectors use S; angular velocity
% and moments use det(S)*S. This is a coordinate change for arbitrary states,
% including real asymmetric inputs, not a force/state symmetry projection.
mirrored=r_cp(2)>0;
S=diag([1 -1 1]);
if mirrored
    v_origin=S*v_origin;omega=-S*omega;r_cp=S*r_cp;
    R_bw=S*R_bw*S;rdot_cp=S*rdot_cp;normal=S*normal;
end
[tau,aux,detail]=foil_wrench_local(v_origin,omega,r_cp,R_bw,hydro,foil,inc,imm,P,H,rdot_cp,normal,fold_rate,is_main);
if mirrored,tau=[S*tau(1:3);-S*tau(4:6)];end
end

function wet=foil_wet_fraction(foil,R,normal,H,r,P)
% Use the same coordinate convention for normalization and load quadrature.
if r(2)>0,S=diag([1 -1 1]);R=S*R*S;normal=S*normal;end
[~,~,wet]=auv_foil_surface_quadrature(foil,R,normal,H,P);
end

function [tau,aux,detail]=foil_wrench_local(v_origin,omega,r_cp,R_bw,hydro,foil,inc,imm,P,H,rdot_cp,normal,fold_rate,is_main)
if ~P.surface.foil_integration_enable
    if ~is_main,H=[];end % legacy fixed side wings
    [tau,aux,detail]=foil_wrench_point(v_origin,omega,r_cp,R_bw,hydro,foil,inc,imm,P,H,rdot_cp,false);
    return;
end
[points,weights,wet]=auv_foil_surface_quadrature(foil,R_bw,normal,H,P);
if P.model.exact_acceleration_enable && auv_compiled_kernels_ready('auv_foil_surface_exact_mex') && ...
 size(points,1)<=20000 && max([numel(P.hydro.foil_CL),numel(P.hydro.foil_CD),numel(P.hydro.foil_xcp_from_mac_m),...
 numel(P.hydro.foil_alpha_deg),numel(P.hydro.foil_CD_alpha_deg),numel(P.hydro.foil_xcp_alpha_deg)])<=4096
 if isfield(P,'execution')
  h=P.execution.side_hydro;K=P.execution.side_parameters;
 else
  [h,K]=auv_foil_batch_numeric_parameters(hydro,P);
 end
 f=struct('chord',foil.chord,'span',foil.span,'thickness',foil.thickness,...
  'area_each_user_override',logical(foil.area_each_user_override),'area_each',foil.area_each);
 [tau,aux,detail]=auv_foil_surface_exact_mex(v_origin,omega,r_cp,R_bw,h,f,inc,imm/max(wet,realmin),...
  K,H,rdot_cp,normal,fold_rate,points,weights);return;
end
tau=zeros(6,1);aux=zeros(3,1);detail=empty_foil_formula();
if wet<=0 || imm<=0,return;end
activation=imm/wet;averages=zeros(1,11);
% Uniform local velocity: equal-depth quadrature points have identical force
% coefficients. Their weighted centroid preserves force AND moment exactly.
if norm(omega)==0 && fold_rate==0
    local_normal=R_bw'*normal;depths=points*local_normal(1:2);
    [levels,~,groups]=unique(depths);
    if numel(levels)<numel(weights)
        combined=zeros(numel(levels),2);combined_weights=zeros(numel(levels),1);
        for k=1:numel(levels)
            mask=groups==k;w=weights(mask);combined_weights(k)=sum(w);
            combined(k,:)=sum(points(mask,:).*w,1)/combined_weights(k);
        end
        points=combined;weights=combined_weights;
    end
end
for j=1:numel(weights)
    offset=R_bw*[points(j,:)';0];point=r_cp+offset;
    velocity=rdot_cp+cross([0;fold_rate;0],offset);
    [t,a,d]=foil_wrench_point(v_origin,omega,point,R_bw,hydro,foil,inc,...
        activation*weights(j),P,H+normal'*offset,velocity,true);
    tau=tau+t;aux(1:2)=aux(1:2)+a(1:2);aux(3)=aux(3)+weights(j)*a(3)/wet;
    if j==1,detail=d;end
    averages=averages+weights(j)/wet*[d.V,d.Vxz,d.q,d.alpha_rad,d.CL,d.CD,d.KL,d.KD,d.speed_gate,d.depth_H_m,d.mu];
end
fields={'V','Vxz','q','alpha_rad','CL','CD','KL','KD','speed_gate','depth_H_m','mu'};
for k=1:numel(fields),detail.(fields{k})=averages(k);end
detail.immersion=imm;detail.lift_N=aux(1);detail.alpha_rad=aux(3);
end

function [tau,aux,detail]=foil_wrench_point(v_origin,omega,r_cp,R_bw,hydro,foil,inc,imm,P,H,rdot_cp,distributed)
% FOIL_WRENCH 计算单个水翼的局部来流、攻角、升力、阻力和六维力矩。
% v_origin、omega 是艇体坐标系速度；R_bw 把翼面局部坐标转换到艇体系。
% 翼面局部 x 为弦向，z 为法向；近水面浸没比例由 imm 进入有效面积。
% 计算顺序严格对应水翼受力建模：作用点速度 -> 局部来流角 -> 有效
% 攻角 -> CL/CD -> 升力和阻力 -> 坐标变换 -> r_cp×F 力矩。
if nargin < 10, H=[]; end
if nargin < 11 || isempty(rdot_cp), rdot_cp=zeros(3,1); end
S=foil.span*foil.chord;
% 主翼area_each为单片面积，侧翼同样为单侧；仅显式覆盖时替代span*chord。
if isfield(foil,'area_each_user_override') && foil.area_each_user_override
    S=foil.area_each;
end
validateattributes(S,{'numeric'},{'scalar','real','finite','nonnegative'});
v_cp=v_origin+cross(omega,r_cp)+rdot_cp; v_l=R_bw'*v_cp; V=norm(v_l); Vxz=hypot(v_l(1),v_l(3)); tau=zeros(6,1); aux=[0;0;0];
detail=empty_foil_formula(); detail.V=V; detail.Vxz=Vxz; detail.S=S; detail.immersion=imm;
if ~hydro.enable || S<=0 || V<1e-9 || imm<=0, return; end
% Cy 独立描述展向阻力；二维翼型极曲线只使用弦向/法向来流。
F_span=R_bw*[0;-.5*P.env.rho*S*imm*hydro.Cy*v_l(2)*abs(v_l(2));0];
tau=[F_span;cross(r_cp,F_span)];
if Vxz<1e-9, return; end
% 将翼弦看作无向轴，把反向来流下接近 +/-pi 的几何夹角折算到
% [-pi/2,pi/2]。升力系数曲线只在这一有效攻角范围内有物理意义；
% 阻力方向仍由真实局部速度 v_l 决定，因此不会丢失反向来流方向。
% v_l是艇/翼相对水的速度，Z向下：alpha_flow=atan2(w,u)。向下运动
% 应增加正攻角并产生向上升力。
alpha=wrap_half_pi(hydro.incidence+inc+atan2(v_l(3),v_l(1)));
[CL,CD,xcp,post_stall] = foil_lookup_coefficients(alpha,hydro,P);
% 表外 CL/CD 由大攻角模型连续衔接。
% 最低有效速度附近采用 smoothstep 而非硬门限，避免水翼刚入水/刚起滑
% 时升力和阻力发生数值跳变。速度阈值和过渡宽度均是可替换的试验参数。
speed_width=max(P.hydro.foil_speed_blend_width,1e-6);
speed_gate=smoothstep01((Vxz-P.hydro.min_speed)/speed_width);
q=.5*P.env.rho*Vxz^2;
if ~P.surface.enable,H=[];end
if ~isempty(H)
    mu = max(H,0)/max(foil.chord,1e-6);
    KL = near_surface_factor(mu,P.hydro.glide_KL_min,P.hydro.glide_KL_depth);
    KD = near_surface_drag_factor(mu,P.hydro.glide_KD_surface,P.hydro.glide_KD_depth);
    near_surface_weight=exp(-mu/max(P.unified.near_surface_drag_depth,1e-6));
else
    KL=1; KD=1; near_surface_weight=0; mu=NaN;
end
if distributed && P.surface.enable && P.surface.foil_empirical_enable && ~isempty(H)
    [KL,CD]=auv_foil_surface_polar(alpha,CL,CD,Vxz,H,foil,hydro,P);
    KD=1;
end
% 深水翼面阻力由原有开关控制；靠近自由面时即使关闭深水阻力，
% 也按连续近自由面权重恢复阻力，避免使用 mode==3 的硬切换。
drag_weight=clip(double(P.hydro.underwater_drag_enable)+...
    (1-double(P.hydro.underwater_drag_enable))*near_surface_weight,0,1);
D=drag_weight*q*S*imm*CD*KD*speed_gate;
L=q*S*imm*CL*KL*speed_gate; edir=-[v_l(1);0;v_l(3)]/Vxz; elift=[v_l(3);0;-v_l(1)]/Vxz;
F=R_bw*(L*elift+D*edir);
% xcp 以 MAC 前缘为基准；若没有压力中心表，则退回几何参考点。
r_force=r_cp;
if isfinite(xcp) && (~isfield(hydro,'use_pressure_center_table') || hydro.use_pressure_center_table)
    % Retain the Stonefish metre pressure-center interface; CAD scaling remains uncalibrated.
    cp_offset=P.hydro.foil.mac_le_offset+xcp; % Stonefish retains original metre offset
    r_force=r_cp+R_bw*[cp_offset;0;0];
end
tau=tau+[F;cross(r_force,F)+R_bw*[0;q*S*imm*foil.chord*hydro.CM0*speed_gate;0]]; aux=[L;D;alpha];
if isempty(H),H=NaN;end
detail=struct('V',V,'Vxz',Vxz,'q',q,'S',S,'immersion',imm,...
    'alpha_rad',alpha,'CL',CL,'CD',CD,'KL',KL,'KD',KD,'post_stall',post_stall,'speed_gate',speed_gate,...
    'lift_N',L,'depth_H_m',H,'mu',mu);
end

function d=empty_foil_formula()
d=struct('V',0,'Vxz',0,'q',0,'S',0,'immersion',0,'alpha_rad',0,...
    'CL',0,'CD',0,'KL',0,'KD',0,'post_stall',false,'speed_gate',0,'lift_N',0,'depth_H_m',NaN,'mu',NaN);
end

function [CL,CD,xcp,post_stall]=foil_lookup_coefficients(alpha,hydro,P)
% FOIL_LOOKUP_COEFFICIENTS 水翼攻角查表接口。
% 当前表格来自已有 Excel/CAD 整理资料；若后续获得 CFD/水池数据，
% 只需替换 P.hydro.foil_* 数组或关闭 foil_table_enable 使用线性近似。
post_stall=false;
use_table=isfield(P.hydro,'foil_table_enable') && P.hydro.foil_table_enable && ...
    (~isfield(hydro,'use_common_table') || hydro.use_common_table) && ...
    isfield(P.hydro,'foil_alpha_deg') && isfield(P.hydro,'foil_CL') && ...
    numel(P.hydro.foil_alpha_deg)>=2 && numel(P.hydro.foil_alpha_deg)==numel(P.hydro.foil_CL);
if use_table
    at=double(P.hydro.foil_alpha_deg(:)); ct=double(P.hydro.foil_CL(:));
    [at,ix]=sort(at); ct=ct(ix);
    adeg=rad2deg(alpha);
    % 有效数据范围之外禁止线性外推；先查询对应端点，再接大攻角模型。
    limit=min(max(at),-min(at));
    query_deg=clip(adeg,-limit,limit);
    if isfield(P.hydro,'foil_table_enforce_symmetry') && P.hydro.foil_table_enforce_symmetry
        ap=abs(query_deg);
        cp=linear_table_value(at,ct,ap); cn=linear_table_value(at,ct,-ap);
        CL=sign_nonzero(adeg)*0.5*(cp-cn);
        if abs(adeg)<eps, CL=0; end
    else
        CL=linear_table_value(at,ct,query_deg);
    end
    alpha_cl=deg2rad(limit);
else
    alpha_cl=hydro.alpha_stall;
    CL=hydro.CL_alpha*clip(alpha,-alpha_cl,alpha_cl);
end
CL=clip(CL,-hydro.CL_max,hydro.CL_max);
if abs(alpha)>alpha_cl
    % Viterna 型表外近似：与 CL 端点连续，在正交来流处 CL=0。
    s=sin(alpha_cl); c=cos(alpha_cl);
    edge=abs(CL); a2=(edge-P.hydro.foil_CD90*s*c)*s/max(c*c,1e-9);
    a=abs(alpha);
    CL=sign_nonzero(alpha)*(0.5*P.hydro.foil_CD90*sin(2*a)+a2*cos(a)^2/max(sin(a),1e-9));
    CL=clip(CL,-hydro.CL_max,hydro.CL_max); post_stall=true;
end

use_cd=use_table && isfield(P.hydro,'foil_CD_alpha_deg') && ...
    isfield(P.hydro,'foil_CD') && numel(P.hydro.foil_CD_alpha_deg)>=2 && ...
    numel(P.hydro.foil_CD_alpha_deg)==numel(P.hydro.foil_CD);
if use_cd
    at=double(P.hydro.foil_CD_alpha_deg(:)); ct=double(P.hydro.foil_CD(:));
    [at,ix]=sort(at); ct=ct(ix);
    adeg=rad2deg(alpha);
    limit=min(max(at),-min(at));
    query_deg=clip(adeg,-limit,limit);
    if isfield(P.hydro,'foil_table_enforce_symmetry') && P.hydro.foil_table_enforce_symmetry
        ap=abs(query_deg);
        cp=linear_table_value(at,ct,ap); cn=linear_table_value(at,ct,-ap);
        CD=0.5*(cp+cn);
    else
        CD=linear_table_value(at,ct,query_deg);
    end
    CD=max(CD,0);
    alpha_cd=deg2rad(limit);
else
    alpha_cd=alpha_cl;
    edge_cl=clip(hydro.CL_alpha*alpha_cd,-hydro.CL_max,hydro.CL_max);
    if abs(alpha)<=alpha_cd, CD=hydro.CD0+hydro.K*CL^2;
    else, CD=hydro.CD0+hydro.K*edge_cl^2; end
end
if abs(alpha)>alpha_cd
    b2=(CD-P.hydro.foil_CD90*sin(alpha_cd)^2)/max(cos(alpha_cd),1e-9);
    CD=max(P.hydro.foil_CD90*sin(abs(alpha))^2+b2*cos(abs(alpha)),0);
    post_stall=true;
end

xcp=NaN;
if isfield(P.hydro,'foil_xcp_alpha_deg') && isfield(P.hydro,'foil_xcp_from_mac_m') && ...
        numel(P.hydro.foil_xcp_alpha_deg)>=2 && ...
        numel(P.hydro.foil_xcp_alpha_deg)==numel(P.hydro.foil_xcp_from_mac_m)
    at=double(P.hydro.foil_xcp_alpha_deg(:)); ct=double(P.hydro.foil_xcp_from_mac_m(:));
    [at,ix]=sort(at); ct=ct(ix);
    xcp=linear_table_value(at,ct,clip(rad2deg(alpha),min(at),max(at)));
end
end

function value=linear_table_value(axis,values,query)
% 标量线性插值；调用处已排序并限定在表内，省去interp1通用解析开销。
index=find(axis<=query,1,'last');
if isempty(index),value=NaN;
elseif index==numel(axis),value=values(end);
else
    width=axis(index+1)-axis(index);
    if width<=0,value=interp1(axis,values,query,'linear');return;end
    weight=(query-axis(index))/width;
    value=values(index)+weight*(values(index+1)-values(index));
end
end
function [points,weights,wet]=auv_foil_surface_quadrature(foil,R,normal,H,P)
% Integrate a finite-thickness rectangular prism's wet planar area.
% Each rectangle is split at depth breakpoints; cut polygons use degree-2 triangles.
c=foil.chord;b=foil.span;t=foil.thickness;
n=R'*normal;a=abs(n(3))*t/2;
base=P.surface.foil_quadrature_subdivisions;
validateattributes(base,{'numeric'},{'scalar','integer','>=',1,'<=',12});
persistent keys cached_points cached_weights cached_wet cursor
key=[c,b,t,n(:)',H,base,double(P.surface.enable),double(P.surface.foil_strip_enable)];
if isempty(cursor),keys=nan(16,numel(key));cached_points=cell(16,1);cached_weights=cell(16,1);cached_wet=zeros(16,1);cursor=0;end
match=find(all(keys==key,2),1);
if ~isempty(match),points=cached_points{match};weights=cached_weights{match};wet=cached_wet(match);return;end
% Uniform chord profile: area centroid equals load centroid in each cell.
if P.surface.foil_strip_enable
 if ~P.surface.enable,n=[0;0;1];H=max(t,1);end
 [points,weights,~,~,~]=auv_wing_strip_quadrature(c,b,t,n,H,base,2*base,0);
 wet=min(max(sum(weights),0),1);remember();return;
end
nx=base;ny=base;dx=abs(n(1))*c;dy=abs(n(2))*b;
if H-(dx+dy)/2<5*c
    shared=sqrt(dx*dy);step=max(.25*c,1e-6);
    nx=max(base,min(12,ceil((dx+shared)/step)));
    ny=max(base,min(12,ceil((dy+shared)/step)));
end
if ~P.surface.enable,n=[0;0;1];H=1;a=0;end
points=zeros(0,2);weights=zeros(0,1);
if H+(dx+dy)/2+a<0
    wet=0;remember();return;
elseif H-(dx+dy)/2-a>=max([a,t/2,t]) || ~P.surface.enable
    xx=-c/2+((0:nx-1)'+.5)*c/nx+[-1 1]*(c/nx/(2*sqrt(3)));
    yy=-b/2+((0:ny-1)'+.5)*b/ny+[-1 1]*(b/ny/(2*sqrt(3)));
    [qx,qy]=ndgrid(xx(:),yy(:));points=[qx(:),qy(:)];weights=ones(numel(qx),1)/numel(qx);wet=1;
    remember();return;
end
breaks=unique(sort([-a,0,a,t/2,t]));
g=[-1,1]/sqrt(3);
for ix=1:nx
    x0=-c/2+(ix-1)*c/nx;x1=x0+c/nx;
    for iy=1:ny
        y0=-b/2+(iy-1)*b/ny;y1=y0+b/ny;
        rect=[x0 y0;x1 y0;x1 y1;x0 y1];depth=H+rect*n(1:2);
        cuts=breaks(breaks>min(depth)+1e-14 & breaks<max(depth)-1e-14);
        if isempty(cuts)
            for gx=g
                for gy=g
                    q=[(x0+x1)/2+gx*(x1-x0)/2,(y0+y1)/2+gy*(y1-y0)/2];
                    append(q,(x1-x0)*(y1-y0)/4);
                end
            end
        else
            limits=[-inf,cuts,inf];
            for k=1:numel(limits)-1
                poly=clip_polygon(rect,n(1:2),H,limits(k),true);
                poly=clip_polygon(poly,n(1:2),H,limits(k+1),false);
                for j=1:size(poly,1)
                    tri=[mean(poly,1);poly(j,:);poly(mod(j,size(poly,1))+1,:)];
                    v=tri(2,:)-tri(1,:);w=tri(3,:)-tri(1,:);
                    area=abs(v(1)*w(2)-v(2)*w(1))/2;
                    bary=[2/3 1/6 1/6;1/6 2/3 1/6;1/6 1/6 2/3];
                    for m=1:3,append(bary(m,:)*tri,area/3);end
                end
            end
        end
    end
end
wet=min(max(sum(weights),0),1);
remember();
    function remember()
        cursor=mod(cursor,16)+1;keys(cursor,:)=key;cached_points{cursor}=points;cached_weights{cursor}=weights;cached_wet(cursor)=wet;
    end
    function append(q,area)
        depth=H+q*n(1:2);
        if a>1e-14,f=min(max((depth+a)/(2*a),0),1);
        else,f=double(depth>=0);end
        weight=area*f/(c*b);
        if weight>0,points(end+1,:)=q;weights(end+1,1)=weight;end
    end
end

function out=clip_polygon(poly,n,H,bound,lower)
if isempty(poly) || ~isfinite(bound),out=poly;return;end
out=zeros(0,2);previous=poly(end,:);dp=H+previous*n-bound;
if ~lower,dp=-dp;end
for j=1:size(poly,1)
    current=poly(j,:);dc=H+current*n-bound;if ~lower,dc=-dc;end
    if (dc>=0)~=(dp>=0)
        out(end+1,:)=previous+(current-previous)*dp/(dp-dc);
    end
    if dc>=0,out(end+1,:)=current;end
    previous=current;dp=dc;
end
end
function [KL,CDs]=auv_foil_surface_polar(alpha,CL0,CD0,V,H,foil,hydro,P)
% Stonefish 2026-10-30 empirical free-surface polar, using single-foil span.
c=foil.chord;mu=max(H,0)/c;Fr2=V^2/(P.env.g*c);
k=P.surface.foil_depth_coefficient;wave=P.surface.foil_wave_drag_scale;
validateattributes(k,{'numeric'},{'scalar','finite','positive'});
validateattributes(wave,{'numeric'},{'scalar','finite','nonnegative'});
KB=(k*mu^2+1)/(k*mu^2+2);
KF=1-exp(-.298-.433*sqrt(Fr2)-.544*mu);
AR=foil.span/c;Ri=1+(1+mu/(.2+.14*AR))^(-2);
CDi=min(max(hydro.K,0)*CL0^2,max(CD0-max(hydro.CD0,0),0));
t=min(max((abs(alpha)-hydro.alpha_stall)/max(pi/2-hydro.alpha_stall,1e-6),0),1);
attached=1-t*t*(3-2*t);KL=1+attached*(KB*KF-1);
CDs=max(CD0+attached*CDi*(KL^2*Ri-1),0);
half_t=max(foil.thickness/2,1e-8*c);
s=min(max((max(H,0)-half_t)/half_t,0),1);gate=s*s*(3-2*s);
if Fr2>1e-14 && gate>0
    CDs=CDs+wave*attached*gate*.5*(CL0*KL)^2/Fr2*exp(-2*mu/Fr2);
end
end
function y=clip(x,a,b), y=min(max(x,a),b); end

function y=sign_nonzero(x), if x<0, y=-1; else, y=1; end, end

function y=smoothstep01(x)
% SMOOTHSTEP01 将任意标量平滑限制到 [0,1]，端点一阶导数为零。
x=clip(x,0,1);
y=x.^2.*(3-2*x);
end

function a=wrap_half_pi(a)
% WRAP_HALF_PI 将翼面相对来流的有效攻角折算到 [-pi/2,pi/2]。
% atan2(sin(a),abs(cos(a))) 保留攻角符号，并使前向/反向来流都使用
% 同一套升力系数曲线；真实流向仍单独用于升力和阻力方向计算。
a=atan2(sin(a),abs(cos(a)));
end

function y=near_surface_factor(mu,min_factor,depth_scale)
% NEAR_SURFACE_FACTOR 近自由面修正 KL/KD 的指数型暂定曲线。
% mu=H/c；mu 越小越接近自由面，升力保留 min_factor，阻力系数按
% 同一接口传入的 min_factor 使用倒数形式。最终应替换为 CFD/水池数据。
mu=max(mu,0); y=1-(1-min_factor)*exp(-mu/max(depth_scale,1e-6)); y=clip(y,min_factor,1);
end

function y=near_surface_drag_factor(mu,surface_factor,depth_scale)
% NEAR_SURFACE_DRAG_FACTOR 文档 3.2 的近自由面阻力修正 K_D(mu)。
% 自由面附近阻力通常增加；surface_factor 为 mu=0 时的暂定倍率。
mu=max(mu,0); y=1+(surface_factor-1)*exp(-mu/max(depth_scale,1e-6));
end
