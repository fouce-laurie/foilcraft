function [V,cb,immersion,meta]=auv_lookup_buoyancy(eta,P)
% 已有切片表：插值体积V和艇体系一阶矩V*rB，避免直接插值浮心。
% 原点/缩放必须与表一致；几何浮力不因surface受力开关失效。
T=auv_load_buoyancy_lookup(P.buoy.lookup_path);
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
assert(abs(T.full_volume-mesh.full_volume)<1e-10 && norm(T.full_center_b-mesh.full_center_b,Inf)<1e-10,...
 'V14:LookupMesh','浮力切片表与当前STL满浸几何不匹配，须重新生成切片表。');
assert(norm(P.buoy.body_origin_mesh(:)-T.body_origin_mesh,Inf)<1e-12 && ...
 abs(P.buoy.mesh_length_scale-T.mesh_length_scale)<1e-12,...
 'V14:LookupGeometry','浮力表原点或缩放与当前STL不一致，须重新生成切片表。');
if P.geom.lateral_symmetry_enable
 [Va,ca,meta]=query(eta,T,P);mirror=eta;mirror(4)=-eta(4);
 [Vb,cb2]=query(mirror,T,P);V=(Va+Vb)/2;moment=zeros(3,1);
 if Va>0,moment=moment+Va*ca;end
 if Vb>0,moment=moment+Vb*(cb2.*[1;-1;1]);end
 if V>1e-12,cb=moment/(2*V);else,V=0;cb=nan(3,1);end
else,[V,cb,meta]=query(eta,T,P);end
immersion=V/T.full_volume;
end
function [V,cb,meta]=query(eta,T,P)
pitch=rad2deg(eta(5));roll=rad2deg(eta(4));
if isfield(T,'periodic_full_attitude') && T.periodic_full_attitude
 % The water plane depends on gravity direction, not Euler branch/yaw.
 % Keep angles already in the canonical domain unchanged, including old nodes.
 if pitch<-90 || pitch>90
  pitch=mod(pitch+180,360)-180;
  if pitch>90,pitch=180-pitch;roll=roll+180;
  elseif pitch<-90,pitch=-180-pitch;roll=roll+180;end
 end
 if roll<-180 || roll>180,roll=mod(roll+180,360)-180;end
end
inside=pitch>=T.pitch_axis(1) && pitch<=T.pitch_axis(end) && ...
 roll>=T.roll_axis(1) && roll<=T.roll_axis(end);
meta=struct('source','csv_trilinear_volume_moment','inside_table_angles',inside,...
 'mesh_blend_weight',0,'submergence_height_m',NaN);
if ~inside
 assert(strcmp(P.buoy.lookup_outside_policy,'mesh'),'V14:OutsideLookup',...
  '俯仰/横滚超出浮力切片表范围。');
 % 回退只计算几何浮力，不调用外部载荷汇总，防止递归和重复舱水记账。
 Q=P;Q.geom.lateral_symmetry_enable=false;
 [Vm,cm]=auv_mesh_buoyancy(eta,Q);
 bp=min(max(pitch,T.pitch_axis(1)),T.pitch_axis(end));br=min(max(roll,T.roll_axis(1)),T.roll_axis(end));
 distance=max(abs([pitch-bp,roll-br]));width=P.buoy.lookup_boundary_blend_deg;
 if width>0 && distance<width
  [Vl,cl,h]=table_value(eta,T,P,bp,br);s=distance/width;w=s*s*(3-2*s);
  V=(1-w)*Vl+w*Vm;moment=zeros(3,1);
  if Vl>0,moment=moment+(1-w)*Vl*cl;end
  if Vm>0,moment=moment+w*Vm*cm;end
  if V>1e-12,cb=moment/V;else,V=0;cb=nan(3,1);end
  meta.source='lookup_stl_boundary_blend';meta.mesh_blend_weight=w;meta.submergence_height_m=h;
 else,V=Vm;cb=cm;meta.source='stl_outside_lookup_domain';meta.mesh_blend_weight=1;end
 return;
end
if isfield(T,'refinements') && (abs(pitch)>20 || abs(roll)>20)
 [V,cb,meta.submergence_height_m]=refined_value(eta,T,P,pitch,roll);
 meta.source='stl_refined_volume_moment';
else
 [V,cb,meta.submergence_height_m]=table_value(eta,T,P,pitch,roll);
end
end

function [V,cb,h]=refined_value(eta,T,P,pitch,roll)
[V,cb,h]=table_value(eta,T,P,pitch,roll,true);
% Smooth overlap of independently sliced grids. Mixing V and V*rB retains
% consistent force/moment accounting and never mixes centres directly.
limits=[21.5,3.5];widths=[1,.5];
for j=1:numel(T.refinements)
 w=min(max((limits(j)-abs(pitch))/widths(j),0),1);if w<=0,continue;end
 w=w*w*(3-2*w);[v,c,h]=table_value(eta,T.refinements{j},P,pitch,roll,true);
 [V,cb]=mix(V,cb,v,c,w);
end
% Preserve the old domain and its existing one-degree edge transition.
distance=max(abs(pitch)-20,abs(roll)-20);width=P.buoy.lookup_boundary_blend_deg;
if width>0 && distance<width
 [v,c]=table_value(eta,T,P,min(max(pitch,-20),20),min(max(roll,-20),20));
 w=distance/width;w=w*w*(3-2*w);[V,cb]=mix(v,c,V,cb,w);
end
end
function [V,cb]=mix(a,ca,b,cb,w)
if w>=1,V=b;return;end
V=(1-w)*a+w*b;moment=zeros(3,1);
if a>0,moment=moment+(1-w)*a*ca;end
if b>0,moment=moment+w*b*cb;end
if V>1e-12,cb=moment/V;else,V=0;cb=nan(3,1);end
end
function [V,cb,h]=table_value(eta,T,P,pitch,roll,cubic)
if nargin<6,cubic=false;end
h=eta(3)-P.buoy.waterline_depth+T.contact_function(pitch,roll);
if ~cubic && h<=T.height_axis(1),V=0;cb=nan(3,1);return;
elseif ~cubic && h>=T.height_axis(end),V=T.full_volume;cb=T.full_center_b;return;end
if cubic,[V,moment]=auv_lookup_cubic_height(T,pitch,roll,eta(3)-P.buoy.waterline_depth);
else,V=T.volume_function(pitch,roll,h);moment=zeros(3,1);for k=1:3,moment(k)=T.moment_functions{k}(pitch,roll,h);end;end
assert(isfinite(V) && V>=0 && V<=T.full_volume+1e-9,'V14:LookupVolume','浮力插值体积无效。');
if V<=1e-12,V=0;cb=nan(3,1);else,cb=moment/V;end
end
