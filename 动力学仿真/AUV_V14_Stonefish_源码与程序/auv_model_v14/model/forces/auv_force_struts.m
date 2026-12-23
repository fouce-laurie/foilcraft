function [tau,detail]=auv_force_struts(state,command,P,time) %#ok<INUSD>
% 代表的力：前后四根连杆的分布水阻及其力矩。
% 包含内容：前后主/副连杆的轴向与横流阻力，并沿连杆积分到固定原点O。
% 调用状态：已接入外部载荷汇总；四根连杆在同一脚本分别计算后求和。
% 前后四根连杆机构：沿用V12分布阻力积分，含局部来流、杆运动和部分浸没。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% 所需参数：P.transition.strut_drag_enable、strut_CD_axial、strut_CD_normal_y/z、strut_area_scale [-]。
% 所需参数：P.geom.front/rear.arm.L/W/H [m]及主/副铰点[m]；P.transition.fold_rate_f/r [rad/s]、P.fold.*。
% 所需参数：P.env.rho [kg/m^3]、current_n [m/s]；P.surface.enable、P.buoy.waterline_depth [m]。
% 输入：state位姿/速度；command.fold_front_deg/fold_rear_deg [deg]。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。

if nargout<2 && isfield(P.model,'compiled_kernels_enable') && P.model.compiled_kernels_enable && ...
        auv_compiled_kernels_ready('auv_struts_v14_mex')
    context=auv_force_context(state,command,P);
    if isfield(P,'execution') && isfield(P.execution,'main_parameters')
        K=P.execution.main_parameters;
    else
        K=auv_compiled_force_parameters(P);
    end
    tau=auv_struts_v14_mex(state(1:12),K,context);return;
end
a=auv_force_context(state,command,P);g=a.geometry;tau=zeros(6,1);parts=zeros(6,4);
fractions=auv_mechanism_exposure(g,P);front_exposure=fractions(1);rear_exposure=fractions(2);
exposure=[front_exposure,front_exposure,rear_exposure,rear_exposure];
surface=struct('enable',P.surface.enable,'waterline_depth',P.buoy.waterline_depth);
if P.transition.strut_drag_enable
 arms={P.geom.front.arm,P.geom.front.arm,P.geom.rear.arm,P.geom.rear.arm};
 rotations={g.R_f_arm,g.R_f_arm,g.R_r_arm,g.R_r_arm};
 positions=[g.r_fa,g.front_secondary_hinge_b+g.R_f_arm*[P.geom.front.arm.L/2;0;0],...
 g.r_ra,g.rear_secondary_hinge_b+g.R_r_arm*[P.geom.rear.arm.L/2;0;0]];
 speeds=[g.rdot_fa,g.rdot_fa,g.rdot_ra,g.rdot_ra];
 for j=1:4
  if exposure(j)>0
   parts(:,j)=exposure(j)*strut_drag(P.env.rho,P.transition,arms{j},rotations{j},a.nu_r(1:3),a.nu(4:6),positions(:,j),speeds(:,j),state(1:6),surface);
  end
 end
 tau=sum(parts,2);
end
detail=struct('part_names',{{'front_primary','front_secondary','rear_primary','rear_secondary'}},'wrenches_b',parts,'exposed_fraction',exposure);
end
function tau=strut_drag(rho,tr,arm,Q,v,omega,center,rdot,eta,surface)
% 矩形杆三个方向的分布阻力：在湿截面和速度变号处分段三点高斯积分。
L=arm.L;W=arm.W;H=arm.H;tau=zeros(6,1);
if min([L W H])<=0 || tr.strut_area_scale<=0,return;end
n=[-sin(eta(5));cos(eta(5))*sin(eta(4));cos(eta(5))*cos(eta(4))];
depth=eta(3)+dot(n,center)-surface.waterline_depth;
depth_slope=L*dot(n,Q(:,1));
a=abs(dot(n,Q(:,2)))*W/2;b=abs(dot(n,Q(:,3)))*H/2;
mid=Q'*(v+cross(omega,center)+rdot);
slope=Q'*(L*cross(omega,Q(:,1))+2*rdot);
knots=[-.5,.5];
if surface.enable && depth_slope~=0
    knots=[knots,([-a-b,-a+b,a-b,a+b]-depth)/depth_slope];
end
for j=1:3
    if slope(j)~=0,knots(end+1)=-mid(j)/slope(j);end %#ok<AGROW>
end
knots=unique(knots(knots>=-.5 & knots<=.5));
nodes=[-sqrt(3/5),0,sqrt(3/5)];weights=[5/9,8/9,5/9];
areas=[W*H;L*H;L*W];cd=[tr.strut_CD_axial;tr.strut_CD_normal_y;tr.strut_CD_normal_z];
for k=2:numel(knots)
    half=(knots(k)-knots(k-1))/2;middle=(knots(k)+knots(k-1))/2;
    for j=1:3
        t=middle+half*nodes(j);wet=1;
        if surface.enable,wet=wet_fraction(depth+t*depth_slope,a,b);end
        speed=mid+t*slope;
        F=Q*(-.5*rho*tr.strut_area_scale*half*weights(j)*wet*(cd.*areas.*abs(speed).*speed));
        tau=tau+[F;cross(center+L*t*Q(:,1),F)];
    end
end
end
function f=wet_fraction(d,a,b)
if a<b,tmp=a;a=b;b=tmp;end
if a+b==0,f=double(d>=0);
elseif d<=-a-b,f=0;
elseif d>=a+b,f=1;
elseif b==0,f=min(max(.5+d/(2*a),0),1);
elseif abs(d)<=a-b,f=.5+d/(2*a);
else
    tail=(a+b-abs(d))^2/(8*a*b);
    if d<0,f=tail;else,f=1-tail;end
end
end
