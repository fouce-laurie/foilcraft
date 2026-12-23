function water=auv_flood_mass_properties(state,P,volume,normal,command)
% 连通舱剩余水的统一质量属性；不计算泵力或外部浮力。
% 所需参数：P.flood.enable/preserve_dry_cg/capacity_m3/initial_water_volume_m3、geometry.center_b/dimensions_m [m]；P.env.rho。
% state(13)为水量；可选volume/normal供质量矩阵导数计算，normal为艇体系重力向下单位方向。
% 几何液面按等效连通长方体准静态裁剪，供开口/吸口判断。
% internal纵向模态开启时，质量属性改用同一水量的移动质量模型；相对动量由联立方程计算。
% 仅旧模式下允许preserve_dry_cg把重量/惯性等效到当前干艇重心。
% 可选command用于当前构型干重心，缺省为零折叠角；空volume/normal表示读取状态。
if nargin<3 || isempty(volume)
    volume=P.flood.initial_water_volume_m3;if numel(state)>=13,volume=state(13);end
end
if nargin<4 || isempty(normal)
    p=state(4);t=state(5);normal=[-sin(t);cos(t)*sin(p);cos(t)*cos(p)];
end
if nargin<5,command=auv_command();end
if ~P.flood.enable,volume=0;end
volume=min(max(volume,0),P.flood.capacity_m3);normal=normal(:)/norm(normal);
g=P.flood.geometry;rho=P.env.rho;
preserve=isfield(P.flood,'preserve_dry_cg') && P.flood.preserve_dry_cg;
target=zeros(3,1);
if preserve && volume>0
 % 只求干艇一阶质量矩，避免为一个重心重复装配全部惯量。
 geom=auv_geometry(command,P);
 masses=[P.mass.hull;P.mass.front_arm;P.mass.front_wing;P.mass.rear_arm;P.mass.rear_wing;...
  P.mass.prop;P.midwing.mass_each;P.midwing.mass_each;P.fixed_prop.mass_kg];
 positions=[P.mass.hull_cg_b,geom.r_fa,geom.r_fw,geom.r_ra,geom.r_rw,...
  geom.r_prop,geom.r_mid_port,geom.r_mid_starboard,geom.r_fixed_prop];
 target=positions*masses/sum(masses);
end
% Preserve the original hull algorithm for very thin near-empty/full slivers.
use_mex=P.model.exact_acceleration_enable && P.model.flood_geometry_acceleration_enable && ...
 volume>1e-5*P.flood.capacity_m3 && volume<(1-1e-5)*P.flood.capacity_m3 && ...
 auv_compiled_kernels_ready('auv_flood_geometry_v14_mex');
persistent keys values cursor
internal_key=P.flood.internal;mode_state=zeros(2,1);
if internal_key.enable && numel(state)>=18,mode_state=state(15:16);end
key={volume,normal,g,rho,preserve,target,use_mex,internal_key,mode_state};
if isempty(cursor),keys=cell(8,1);values=cell(8,1);cursor=0;end
for cache_index=1:8
 if isequaln(key,keys{cache_index}),water=values{cache_index};return;end
end
d=g.dimensions_m(:);center=g.center_b(:);
if volume==0
    cg=zeros(3,1);I=zeros(3);level=normal'*center+sum(abs(normal).*d)/2;
elseif volume>=P.flood.capacity_m3 || norm(normal(1:2))<1e-12
    height=volume/(d(1)*d(2));
    if volume>=P.flood.capacity_m3,height=d(3);cg=center;
    else,cg=center+[0;0;sign(normal(3))*(d(3)-height)/2];end
    Ic=rho*volume/12*diag([d(2)^2+height^2,d(1)^2+height^2,d(1)^2+d(2)^2]);
    I=Ic+rho*volume*((cg'*cg)*eye(3)-cg*cg');
    if volume>=P.flood.capacity_m3,level=normal'*center-sum(abs(normal).*d)/2;
    else,level=normal'*center+d(3)/2-height;end
else
    if use_mex
     [v,first,second,cut]=auv_flood_geometry_v14_mex(d,normal,volume);
    else
    signs=[-1 -1 -1;1 -1 -1;-1 1 -1;1 1 -1;-1 -1 1;1 -1 1;-1 1 1;1 1 1];
    vertices=signs.*d'/2;proj=vertices*normal;lo=min(proj);hi=max(proj);
    widths=sort(abs(normal).*d);box_volume=prod(d);
    for j=1:38
        % 同一长方体的截水体积有解析分段多项式；根搜索不需要38次凸包。
        cut=(lo+hi)/2;v=box_volume*box_fraction(widths,cut);
        if v>volume,lo=cut;else,hi=cut;end
    end
    cut=(lo+hi)/2;[v,first,second]=clipped_moments(vertices,normal,cut);
    end
    % Reflection identities of the centred axis-aligned box: when the plane
    % normal has a zero component, every odd moment in that coordinate is
    % analytically zero. Apply this before translating to the actual cabin
    % centre; offset cabins and nonzero transverse slopes retain their moments.
    for axis=1:3
        if normal(axis)==0
            first(axis)=0;
            for other=1:3
                if other~=axis,second(axis,other)=0;second(other,axis)=0;end
            end
        end
    end
    % 归一化到状态给定体积，消除二分求根末位误差。
    first=first*volume/v;second=second*volume/v;cg=center+first/volume;
    second=second+center*first'+first*center'+volume*(center*center');
    I=rho*(trace(second)*eye(3)-second);level=cut+normal'*center;
end
m=rho*volume;geometric_cg=cg;
Ic=I-m*((cg'*cg)*eye(3)-cg*cg');
if preserve && m>0
 cg=target;I=Ic+m*((cg'*cg)*eye(3)-cg*cg');
end
I=(I+I')/2;S=skew3(m*cg);
M=[m*eye(3),-S;S,I];
if P.flood.internal.enable
 mode=auv_cabin_longitudinal(state,P,volume);
 [M,cg,I,Ic]=auv_cabin_mass_matrix(volume,P,mode);
end
water=struct('volume_m3',volume,'mass_kg',m,'center_b',cg,'inertia_O',I,...
    'geometric_center_b',geometric_cg,'inertia_C',Ic,'preserve_dry_cg',logical(preserve),...
    'M',M,'normal_b',normal,'surface_level_b',level,'source',P.flood.source);
cursor=mod(cursor,8)+1;keys{cursor}=key;values{cursor}=water;
end
function [V,first,second]=clipped_moments(vertices,n,level)
edges=[1 2;1 3;1 5;2 4;2 6;3 4;3 7;4 8;5 6;5 7;6 8;7 8];
s=vertices*n-level;points=vertices(s>=0,:);
for k=1:12
    a=edges(k,1);b=edges(k,2);
    if s(a)*s(b)<0,points(end+1,:)=vertices(a,:)+s(a)/(s(a)-s(b))*(vertices(b,:)-vertices(a,:));end %#ok<AGROW>
end
V=0;first=zeros(3,1);second=zeros(3);
if size(points,1)<4,return;end
faces=convhulln(points);inside=mean(points,1);
for k=1:size(faces,1)
    a=points(faces(k,1),:)';b=points(faces(k,2),:)';c=points(faces(k,3),:)';
    if dot(cross(b-a,c-a),(a+b+c)/3-inside')<0,tmp=b;b=c;c=tmp;end
    dv=dot(a,cross(b,c))/6;s=a+b+c;
    V=V+dv;first=first+dv*s/4;second=second+dv/20*(a*a'+b*b'+c*c'+s*s');
end
end
function S=skew3(v),S=[0 -v(3) v(2);v(3) 0 -v(1);-v(2) v(1) 0];end
function f=box_fraction(w,cut)
% 三个独立均匀区间之和的CDF，利用中心对称得到n*x>=cut的体积分数。
% 先对两个短区间精确积分，再积第三个；因式分解避免近水平姿态相消。
total=sum(w);t=total/2-cut;
if t<=0,f=0;return;elseif t>=total,f=1;return;end
reflect=t>total/2;if reflect,t=total-t;end
f=(positive_mean(t,w(1),w(2))-positive_mean(t-w(3),w(1),w(2)))/w(3);
f=min(max(f,0),1);if reflect,f=1-f;end
end
function value=positive_mean(t,a,b)
% E[max(t-Ua-Ub,0)]；a<=b，零区间取严格极限。
if t<=0,value=0;
elseif t>=a+b,value=t-(a+b)/2;
elseif a==0,value=t*t/(2*b);
elseif t<=a,value=t^3/(6*a*b);
elseif t<=b,value=(3*t*t-3*a*t+a*a)/(6*b);
else,value=((3*t*t-3*a*t+a*a)-(t-b)^3/a)/(6*b);end
end
