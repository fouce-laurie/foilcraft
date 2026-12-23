function [MA,parts,wet,pose_radius]=auv_added_mass(eta,geom,P)
% AUV_ADDED_MASS Quasi-static component approximation at fixed body origin.
% Order: hull, front primary/secondary, rear primary/secondary, FL/FR/RL/RR,
% port/starboard side foil, folding/fixed pod, fixed vertical fin.
% No legacy whole-vehicle matrix is added. Force-enable switches do not remove
% physically present geometry. Unsteady wave, interference and impact omitted.
% 这些量只依赖尺寸/密度及模型参数，与当前位姿、速度、收放角无关。
persistent parameter_key cached_A numeric_parameters geom_key numeric_geom radius regimes last_mex previous_value previous_depth
pose_radius=NaN; % 可选的全姿态包围证明，供原差分的严格恒零分支使用。
if isfield(P,'execution')
 key={P.execution.id}; % 入口比较过完整静态参数；不在每个RK4级/差分点递归比较同一结构。
else
key={P.added_mass,P.geom,P.fixed_prop.length,P.fixed_prop.housing_diameter,...
 P.rudder.chord,P.rudder.span,P.rudder.position_b,P.env.rho,P.buoy.waterline_depth,...
 P.transition.stowed_shield_enable,P.fold.delta_min,P.fold.delta_max};
end
if ~isequaln(key,parameter_key)
A=P.added_mass;
A.surface_enable=true;
A.hull_diagonal=auv_added_mass_ellipsoid([P.geom.hull.L;P.geom.hull.W;P.geom.hull.H],P.env.rho);
A.pod_diagonal=auv_added_mass_ellipsoid([P.geom.prop.length;P.geom.prop.housing_diameter;P.geom.prop.housing_diameter],P.env.rho);
A.fixed_pod_diagonal=auv_added_mass_ellipsoid([P.fixed_prop.length;P.fixed_prop.housing_diameter;P.fixed_prop.housing_diameter],P.env.rho);
Q=P;Q.added_mass=A;numeric_parameters=auv_added_mass_numeric_parameters(Q);
parameter_key=key;cached_A=A;
 regimes=cell(2,1);
 geom_key=[]; % 尺寸/平滑带改变时，包围半径也必须重建，即使安装点未移动。
else,A=cached_A;end
use_mex=P.model.exact_acceleration_enable && auv_compiled_kernels_ready('auv_added_mass_exact_mex');
% 只比较惯性算法实际读取的位置/旋转；速度与显示字段不参与附加质量。
% 连续数值键避免每个差分点递归比较含48个字段的构型结构，不对数值取整。
geometry_key=[geom.R_f_arm(:);geom.R_r_arm(:);...
 geom.front_hinge_b(:);geom.front_secondary_hinge_b(:);geom.rear_hinge_b(:);geom.rear_secondary_hinge_b(:);...
 geom.r_fwl(:);geom.r_fwr(:);geom.r_rwl(:);geom.r_rwr(:);geom.r_mid_port(:);geom.r_mid_starboard(:);...
 geom.R_wfl(:);geom.R_wfr(:);geom.R_wrl(:);geom.R_wrr(:);geom.R_mid_port(:);geom.R_mid_starboard(:);...
 geom.r_prop(:);geom.R_prop(:);geom.r_fixed_prop(:);geom.R_fixed_prop(:)];
changed=~isequaln(geometry_key,geom_key) || ~isequal(use_mex,last_mex);
if changed
 radius=[];regimes=cell(2,1);previous_value=[];
 if use_mex
 % 固定数值ABI只接收旧内核使用的48个构型字段；V14额外控制诊断不传入。
 numeric_geom=rmfield(geom,{'side_wing_rotation_deg','side_wing_rotation_requested_deg','side_wing_rotation_limited'});
 numeric_geom.r_glide_tail=zeros(3,1);numeric_geom.rdot_glide_tail=zeros(3,1);numeric_geom.R_glide=eye(3);
 numeric_geom=orderfields(numeric_geom,[1:29,46:48,30:45]);
 end
 geom_key=geometry_key;last_mex=use_mex;
end
% 构型连续变化时不建立用不到的缓存几何；第二次遇到相同构型才计算包围球。
can_reuse=P.transition.fold_rate_f==0 && P.transition.fold_rate_r==0 && ...
 isreal(eta) && all(isfinite(eta(3:6)));
if can_reuse && isempty(radius) && ~isempty(previous_value)
 radius=enclosure_radius(geom,P);
 if previous_depth>radius,regimes{1}=previous_value;
 elseif previous_depth<-radius,regimes{2}=previous_value;end
end
% 全部构件连同原湿比例平滑带均在球内。球整体在水面一侧时，各湿系数严格恒定。
% 使用原算法首次算得的矩阵/逐部件湿比例；不把求和舍入后的湿比例强制设为0或1。
z=eta(3)-P.buoy.waterline_depth;regime=0;
if can_reuse && ~isempty(radius)
 pose_radius=radius;
 if z>radius,regime=1;elseif z<-radius,regime=2;end
end
if regime>0 && ~isempty(regimes{regime})
 entry=regimes{regime};MA=entry{1};parts=entry{2};wet=entry{3};return;
end
if use_mex
 [MA,parts,wet]=auv_added_mass_exact_mex(eta(:),numeric_geom,numeric_parameters);
 [MA,parts,wet]=auv_apply_stowed_added_mass(MA,parts,wet,geom,P);
 if can_reuse && isempty(radius),previous_value={MA,parts,wet};previous_depth=z;
 elseif regime>0,regimes{regime}={MA,parts,wet};end
 return;
end
parts=zeros(6,6,14);wet=zeros(14,1);
R=rotation321(eta(4:6));
[parts(:,:,1),wet(1)]=ellipsoid_part(z,R,P.geom.hull.center_b,...
    eye(3),[P.geom.hull.L;P.geom.hull.W;P.geom.hull.H],A.hull_diagonal,A);
for group=1:2
    if group==1
        rotation=geom.R_f_arm;arm=P.geom.front.arm;
        primary=geom.front_hinge_b;secondary=geom.front_secondary_hinge_b;first=2;
    else
        rotation=geom.R_r_arm;arm=P.geom.rear.arm;
        primary=geom.rear_hinge_b;secondary=geom.rear_secondary_hinge_b;first=4;
    end
    density=P.env.rho*pi*[0;(arm.H/2)^2;(arm.W/2)^2;...
        (arm.W^2-arm.H^2)^2/128;0;0];
    for rod=1:2
        hinge=primary;if rod==2,hinge=secondary;end
        centre=hinge+rotation*[arm.L/2;0;0];
        [parts(:,:,first+rod-1),wet(first+rod-1)]=strip_part(...
            z,R,centre,rotation,[arm.L;arm.W;arm.H],1,density,A);
    end
end
for wing=1:6
    if wing<=2
        dimensions=[P.geom.front.wing.chord;P.geom.front.wing.span/2;P.geom.front.wing.thickness];
        centre=geom.r_fwl;rotation=geom.R_wfl;
        if wing==2,centre=geom.r_fwr;rotation=geom.R_wfr;end
    elseif wing<=4
        dimensions=[P.geom.rear.wing.chord;P.geom.rear.wing.span/2;P.geom.rear.wing.thickness];
        centre=geom.r_rwl;rotation=geom.R_wrl;
        if wing==4,centre=geom.r_rwr;rotation=geom.R_wrr;end
    else
        dimensions=[P.geom.midwing.chord;P.geom.midwing.span;P.geom.midwing.thickness];
        centre=geom.r_mid_port;rotation=geom.R_mid_port;
        if wing==6,centre=geom.r_mid_starboard;rotation=geom.R_mid_starboard;end
    end
    c=dimensions(1);thickness=dimensions(3);
    density=P.env.rho*pi*[(thickness/2)^2;0;(c/2)^2;0;c^4/128;0];
    [parts(:,:,5+wing),wet(5+wing)]=strip_part(z,R,centre,rotation,dimensions,2,density,A);
end
[parts(:,:,12),wet(12)]=ellipsoid_part(z,R,geom.r_prop,geom.R_prop,...
    [P.geom.prop.length;P.geom.prop.housing_diameter;P.geom.prop.housing_diameter],A.pod_diagonal,A);
[parts(:,:,13),wet(13)]=ellipsoid_part(z,R,geom.r_fixed_prop,geom.R_fixed_prop,...
    [P.fixed_prop.length;P.fixed_prop.housing_diameter;P.fixed_prop.housing_diameter],A.fixed_pod_diagonal,A);
% Fixed fin local chord x, span y -> body span z, normal -y.
rotation=[1 0 0;0 0 -1;0 1 0];c=P.rudder.chord;t=A.fin_thickness;
density=P.env.rho*pi*[(t/2)^2;0;(c/2)^2;0;c^4/128;0];
[parts(:,:,14),wet(14)]=strip_part(z,R,P.rudder.position_b,rotation,...
    [c;P.rudder.span;t],2,density,A);
MA=zeros(6,6);
for k=1:14
    parts(:,:,k)=A.component_scale(k)*parts(:,:,k);

end
pairs=[6 7;8 9;10 11];
for j=1:3,MA=MA+(parts(:,:,pairs(j,1))+parts(:,:,pairs(j,2)));end
for j=[1 2 3 4 5 12 13 14],MA=MA+parts(:,:,j);end
MA=(MA+MA')/2;
[MA,parts,wet]=auv_apply_stowed_added_mass(MA,parts,wet,geom,P);
if can_reuse && isempty(radius),previous_value={MA,parts,wet};previous_depth=z;
elseif regime>0,regimes{regime}={MA,parts,wet};end
end

function radius=enclosure_radius(g,P)
% 包围原14部件完整几何的球半径；包含湿比例的最小平滑半厚度。
fa=P.geom.front.arm;ra=P.geom.rear.arm;
fw=P.geom.front.wing;rw=P.geom.rear.wing;sw=P.geom.midwing;
centers=[P.geom.hull.center_b,...
 g.front_hinge_b+g.R_f_arm*[fa.L/2;0;0],g.front_secondary_hinge_b+g.R_f_arm*[fa.L/2;0;0],...
 g.rear_hinge_b+g.R_r_arm*[ra.L/2;0;0],g.rear_secondary_hinge_b+g.R_r_arm*[ra.L/2;0;0],...
 g.r_fwl,g.r_fwr,g.r_rwl,g.r_rwr,g.r_mid_port,g.r_mid_starboard,g.r_prop,g.r_fixed_prop,P.rudder.position_b];
dimensions=[[P.geom.hull.L;P.geom.hull.W;P.geom.hull.H],...
 repmat([fa.L;fa.W;fa.H],1,2),repmat([ra.L;ra.W;ra.H],1,2),...
 repmat([fw.chord;fw.span/2;fw.thickness],1,2),repmat([rw.chord;rw.span/2;rw.thickness],1,2),...
 repmat([sw.chord;sw.span;sw.thickness],1,2),...
 [P.geom.prop.length;P.geom.prop.housing_diameter;P.geom.prop.housing_diameter],...
 [P.fixed_prop.length;P.fixed_prop.housing_diameter;P.fixed_prop.housing_diameter],...
 [P.rudder.chord;P.rudder.span;P.added_mass.fin_thickness]];
rotations={eye(3),g.R_f_arm,g.R_f_arm,g.R_r_arm,g.R_r_arm,...
 g.R_wfl,g.R_wfr,g.R_wrl,g.R_wrr,g.R_mid_port,g.R_mid_starboard,g.R_prop,...
 g.R_fixed_prop,[1 0 0;0 0 -1;0 1 0]};
radius=0;
for j=1:14
 half=norm(abs(rotations{j})*(dimensions(:,j)/2));
 if j==13,half=max(half,norm(dimensions(:,j)/2));end % 旧MEX上舱体使用单位旋转。
 radius=max(radius,norm(centers(:,j))+half);
end
radius=radius+P.added_mass.surface_smoothing/2;
radius=radius+1e-10*max(1,radius); % 向外留舍入余量，绝不将交界点误判成恒定区。
end

function [M,wet]=ellipsoid_part(z,R,r,Q,dimensions,diagonal,A)
vertical=R(3,:)*Q;
halfheight=sqrt(sum((vertical(:).*dimensions(:)/2).^2));
wet=fraction(z+R(3,:)*r,halfheight,A);
weight=A.residual_fraction+(1-A.residual_fraction)*wet;
M=transport(weight*diag(diagonal),Q,r);
end

function [M,wet]=strip_part(z,R,r,Q,dimensions,axis,density,A)
n=A.strip_count;ds=dimensions(axis)/n;section=dimensions;
section(axis)=ds;vertical=R(3,:)*Q;
halfheight=sum(abs(vertical(:)).*section(:))/2;
M=zeros(6,6);wet=0;
for k=1:ceil(n/2)
    indices=[k,n+1-k];if indices(1)==indices(2),indices=indices(1);end
    pair=zeros(6,6);pairwet=0;
    for j=indices
        offset=zeros(3,1);offset(axis)=(2*j-1-n)*(dimensions(axis)/(2*n));
        point=r+Q*offset;
        f=fraction(z+R(3,:)*point,halfheight,A);pairwet=pairwet+f/n;
        weight=A.residual_fraction+(1-A.residual_fraction)*f;
        local=ds*diag(density);
        S=skew_unit(axis);local(4:6,4:6)=local(4:6,4:6)+ds^3/12*S'*diag(density(1:3))*S;
        pair=pair+transport(weight*local,Q,point);
    end
    M=M+pair;wet=wet+pairwet;
end
end

function wet=fraction(depth,halfheight,A)
if ~A.surface_enable,wet=1;return;end
halfheight=max(halfheight,A.surface_smoothing/2);
v=min(max((depth+halfheight)/(2*halfheight),0),1);
wet=v*v*(3-2*v);
end

function M=transport(local,Q,r)
S=[0 -r(3) r(2);r(3) 0 -r(1);-r(2) r(1) 0];
J=[Q' -Q'*S;zeros(3) Q'];M=J'*local*J;
end

function S=skew_unit(axis)
v=zeros(3,1);v(axis)=1;
S=[0 -v(3) v(2);v(3) 0 -v(1);-v(2) v(1) 0];
end

function R=rotation321(a)
p=a(1);t=a(2);y=a(3);
R=[cos(y)*cos(t),cos(y)*sin(t)*sin(p)-sin(y)*cos(p),cos(y)*sin(t)*cos(p)+sin(y)*sin(p);...
    sin(y)*cos(t),sin(y)*sin(t)*sin(p)+cos(y)*cos(p),sin(y)*sin(t)*cos(p)-cos(y)*sin(p);...
    -sin(t),cos(t)*sin(p),cos(t)*cos(p)];
end

function diagonal=auv_added_mass_ellipsoid(dimensions,rho)
% AUV_ADDED_MASS_ELLIPSOID Ideal-fluid inertia at a triaxial ellipsoid centre.
% dimensions are full axis lengths [m]; outputs [kg; kg m^2].
% Lamb shape integrals, Simpson quadrature after mapping [0,infinity) to [0,1].
assert(numel(dimensions)==3 && all(isfinite(dimensions(:))) && all(dimensions(:)>0),...
    'V11:AddedMassGeometry','Ellipsoid dimensions must be finite and positive.');
assert(isscalar(rho) && isfinite(rho) && rho>0,'V11:AddedMassDensity','Invalid fluid density.');
persistent keys values
key=[dimensions(:);rho]';
if isempty(keys),keys=zeros(0,4);values=zeros(0,6);end
for k=1:size(keys,1)
    if isequal(keys(k,:),key),diagonal=values(k,:)';return;end
end
a=dimensions(:)/2; s=min(a); alpha=zeros(3,1); n=256;
for k=1:n-1
    t=k/n; lambda=s^2*(t/(1-t))^2;
    derivative=2*s^2*t/(1-t)^3;
    integrand=prod(a)*derivative./((a.^2+lambda)*sqrt(prod(a.^2+lambda)));
    weight=2; if mod(k,2)==1,weight=4;end
    alpha=alpha+weight*integrand/(3*n);
end
alpha=2*alpha/sum(alpha); % exact sum rule; controls quadrature roundoff
fluid_mass=rho*4*pi*prod(a)/3;
diagonal=zeros(6,1);diagonal(1:3)=fluid_mass*alpha./(2-alpha);
pairs=[2 3;3 1;1 2];
for axis=1:3
    i=pairs(axis,1);j=pairs(axis,2);difference=a(i)^2-a(j)^2;
    if abs(difference)>1e-7*max(a(i)^2,a(j)^2)
        shape=alpha(j)-alpha(i);
        denominator=2*difference-(a(i)^2+a(j)^2)*shape;
        diagonal(axis+3)=fluid_mass/5*difference^2*shape/denominator;
    end
end
assert(all(isfinite(diagonal)) && all(diagonal>=0),'V11:AddedMassEllipsoid','Invalid shape integral.');
if size(keys,1)>=32,keys=keys(2:end,:);values=values(2:end,:);end
keys(end+1,:)=key;values(end+1,:)=diagonal';
end
