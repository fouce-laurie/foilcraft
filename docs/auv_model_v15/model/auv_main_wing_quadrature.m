function [points,area_weights,load_weights,geometry]=auv_main_wing_quadrature(foil,Q,center,state,P,time,reference_offset_c)
% Evaluate starboard in reflected coordinates. Polar positions use S and
% rotations use S*Q*S, then local span coordinates are reflected back.
% This preserves the physical query for arbitrary roll, yaw and waves while
% giving mirror wings identical quadrature/reduction order in symmetric flow.
% No force, velocity or asymmetric control input is projected to zero.
mirrored=center(2)>0;
if mirrored
 S=diag([1 -1 1]);Q=S*Q*S;center=S*center;
 state([2 4 6 8 10 12])=-state([2 4 6 8 10 12]);
 P.wave.direction_n(2)=-P.wave.direction_n(2);
 P.wave.reference_position_n(2)=-P.wave.reference_position_n(2);
end
[points,area_weights,load_weights,geometry]=local_quadrature(foil,Q,center,state,P,time,reference_offset_c);
if mirrored
 points(:,2)=-points(:,2);
 geometry.wet_centroid_local_m(2)=-geometry.wet_centroid_local_m(2);
 geometry.load_centroid_local_m(2)=-geometry.load_centroid_local_m(2);
end
end

function [points,area_weights,load_weights,geometry]=local_quadrature(foil,Q,center,state,P,time,reference_offset_c)
% 主翼湿区几何积分辅助，不产生独立载荷；前后四翼仍在同一机构脚本计算力。
% 参数：P.main_wings.integration.chord_subdivisions/span_subdivisions；P.surface.enable。
% 参数：foil.chord/span/thickness[m]（span为左右合计，单片取span/2）；P.wave.*、P.buoy.waterline_depth。
% 输入：Q局部到艇体系，center艇体系几何中心[m]，reference_offset_c为原整翼参考点弦向偏移/c。
% 输出：points为Nx2局部弦/展坐标[m]；area_weights为湿面积/Sgeom；load_weights含归一化弦向载荷分布。
% 几何湿权重与载荷权重不同。全湿时两者积分均为1；部分湿区不重新归一化。
% 非负幂函数仅重构原整翼载荷的一阶矩，非已标定压力场；局部系数仍使用整翼AR。
p=state(4);t=state(5);y=state(6);
R=[cos(y)*cos(t),cos(y)*sin(t)*sin(p)-sin(y)*cos(p),cos(y)*sin(t)*cos(p)+sin(y)*sin(p);...
   sin(y)*cos(t),sin(y)*sin(t)*sin(p)+cos(y)*cos(p),sin(y)*sin(t)*cos(p)-cos(y)*sin(p);...
   -sin(t),cos(t)*sin(p),cos(t)*cos(p)];
c=foil.chord;b=foil.span/2;thickness=foil.thickness;
center_n=state(1:3)+R*center;RQ=R*Q;wave=auv_wave_environment(center_n,time,P);
nx=P.main_wings.integration.chord_subdivisions;ny=P.main_wings.integration.span_subdivisions;
nodes=[-sqrt(3/5),0,sqrt(3/5)];weights=[5/9,8/9,5/9];
points=zeros(0,2);area_weights=zeros(0,1);load_weights=zeros(0,1);
shallow=inf;deep=-inf;
% 对正偏移w=(k+1)*(x/c+1/2)^k，对负偏移镜像；均值x/c=reference_offset_c。
power=4*abs(reference_offset_c)/(1-2*abs(reference_offset_c));
% The sparse rule keeps exact wet and load zeroth/first moments. Higher
% spatial variations of force are approximated at each cell's load centroid.
% Waves and non-quadratic chord profiles retain the original dense rule.
if P.main_wings.integration.strip_enable && ~wave.active && ...
        (abs(power-2)<1e-12 || power==0)
 normal=RQ(3,:)';H=center_n(3)-P.buoy.waterline_depth;
 if ~P.surface.enable,normal=[0;0;1];H=max(thickness,1);end
 [points,area_weights,load_weights,wet_center,load_center]=auv_wing_strip_quadrature(...
     c,b,thickness,normal,H,nx,ny,reference_offset_c);
 half=abs(normal(1))*c/2+abs(normal(2))*b/2;a=abs(normal(3))*thickness/2;
 geometry=struct('wet_fraction',min(max(sum(area_weights),0),1),...
     'wet_load_fraction',sum(load_weights),'wet_centroid_local_m',wet_center,...
     'load_centroid_local_m',load_center,'shallowest_depth_m',H-half-a,...
     'deepest_depth_m',H+half+a,'chord_load_power',power,...
     'wave_surface_linearized_per_cell',false);return;
end
if ~wave.active
 normal=RQ(3,:)';H=center_n(3)-P.buoy.waterline_depth;
 half=abs(normal(1))*c/2+abs(normal(2))*b/2;a=abs(normal(3))*thickness/2;
 shallow=H-half-a;deep=H+half+a;
 if shallow>=0 || ~P.surface.enable
  % 全湿的参考高斯点/权重与姿态、速度无关，只生成一次；仍保留全部积分点。
  [points,area_weights,load_weights]=full_quadrature(c,b,nx,ny,reference_offset_c,power);
  geometry=struct('wet_fraction',1,'wet_load_fraction',sum(load_weights),...
   'wet_centroid_local_m',points'*area_weights/sum(area_weights),...
   'load_centroid_local_m',points'*load_weights/sum(load_weights),...
   'shallowest_depth_m',shallow,'deepest_depth_m',deep,...
   'chord_load_power',power,'wave_surface_linearized_per_cell',false);return;
 end
end
for ix=1:nx
    x0=-c/2+(ix-1)*c/nx;x1=x0+c/nx;
    for iy=1:ny
        y0=-b/2+(iy-1)*b/ny;y1=y0+b/ny;
        rect=[x0 y0;x1 y0;x1 y1;x0 y1];cell_center=[(x0+x1)/2;(y0+y1)/2];
        normal=RQ(3,:)';H=center_n(3)-P.buoy.waterline_depth;
        if wave.active
            point_n=center_n+RQ*[cell_center;0];
            phase=wave.phase_rad-dot(wave.wavevector_n,point_n-center_n);
            surface=P.buoy.waterline_depth-wave.amplitude_m*sin(phase);
            gradient=wave.amplitude_m*cos(phase)*wave.wavevector_n;
            normal=(RQ(3,:)-gradient'*RQ)';
            H=point_n(3)-surface-normal(1:2)'*cell_center;
        end
        a=abs(normal(3))*thickness/2;depths=H+rect*normal(1:2);
        shallow=min(shallow,min(depths)-a);deep=max(deep,max(depths)+a);
        if ~P.surface.enable
            integrate_rectangle(rect,1);continue;
        end
        if max(depths)<=-a,continue;end
        if min(depths)>=a
            integrate_rectangle(rect,1);continue;
        end
        % 在干区/部分湿厚度/全湿的线性分界上裁剪，使静水湿面积与一阶矩可精确积分。
        breaks=unique([-a,a]);cuts=breaks(breaks>min(depths) & breaks<max(depths));
        limits=[-inf,cuts,inf];
        for k=1:numel(limits)-1
            poly=clip_polygon(rect,normal(1:2),H,limits(k),true);
            poly=clip_polygon(poly,normal(1:2),H,limits(k+1),false);
            if size(poly,1)<3,continue;end
            centroid=mean(poly,1);
            for edge=1:size(poly,1)
                tri=[centroid;poly(edge,:);poly(mod(edge,size(poly,1))+1,:)];
                e=tri(2,:)-tri(1,:);f=tri(3,:)-tri(1,:);jac=abs(e(1)*f(2)-e(2)*f(1));
                if jac==0,continue;end
                % Duffy变换：单位正方形的3x3高斯规则映射到三角形。
                for gu=1:3
                    u=(nodes(gu)+1)/2;
                    for gv=1:3
                        v=(nodes(gv)+1)/2;
                        point=tri(1,:)+u*e+(1-u)*v*f;
                        append(point,jac*(1-u)*weights(gu)*weights(gv)/4,wet_at(point));
                    end
                end
            end
        end
    end
end
wet=min(max(sum(area_weights),0),1);
if shallow>=0 || ~P.surface.enable,wet=1;end
if isempty(points),wet_center=nan(2,1);load_center=nan(2,1);
else
    wet_center=points'*area_weights/sum(area_weights);
    load_center=points'*load_weights/sum(load_weights);
end
geometry=struct('wet_fraction',wet,'wet_load_fraction',sum(load_weights),...
    'wet_centroid_local_m',wet_center,'load_centroid_local_m',load_center,...
    'shallowest_depth_m',shallow,'deepest_depth_m',deep,...
    'chord_load_power',power,'wave_surface_linearized_per_cell',wave.active);

    function integrate_rectangle(rectangle,wet_value)
        midpoint=mean(rectangle,1);dx=rectangle(2,1)-rectangle(1,1);dy=rectangle(4,2)-rectangle(1,2);
        for gx=1:3
            for gy=1:3
                point=midpoint+[nodes(gx)*dx/2,nodes(gy)*dy/2];
                append(point,dx*dy*weights(gx)*weights(gy)/4,wet_value);
            end
        end
    end
    function wet_value=wet_at(point)
        depth=H+point*normal(1:2);
        if a>0,wet_value=min(max((depth+a)/(2*a),0),1);else,wet_value=double(depth>=0);end
    end
    function append(point,area,wet_value)
        w=area*wet_value/(c*b);if w<=0,return;end
        chord_coordinate=.5+sign(reference_offset_c)*point(1)/c;
        profile=(power+1)*max(0,chord_coordinate)^power;
        points(end+1,:)=point;area_weights(end+1,1)=w;load_weights(end+1,1)=w*profile; %#ok<AGROW>
    end
end

function [points,area_weights,load_weights]=full_quadrature(c,b,nx,ny,offset,power)
persistent keys values cursor
key=[c,b,nx,ny,offset];
if isempty(cursor),keys=nan(8,5);values=cell(8,3);cursor=0;end
hit=find(all(keys==key,2),1);
if ~isempty(hit),points=values{hit,1};area_weights=values{hit,2};load_weights=values{hit,3};return;end
nodes=[-sqrt(3/5),0,sqrt(3/5)];weights=[5/9,8/9,5/9];
points=zeros(nx*ny*9,2);area_weights=zeros(size(points,1),1);index=0;
for ix=1:nx
 x0=-c/2+(ix-1)*c/nx;x1=x0+c/nx;
 for iy=1:ny
  y0=-b/2+(iy-1)*b/ny;y1=y0+b/ny;
  midpoint=mean([x0 y0;x1 y0;x1 y1;x0 y1],1);dx=x1-x0;dy=y1-y0;
  for gx=1:3,for gy=1:3
   index=index+1;points(index,:)=midpoint+[nodes(gx)*dx/2,nodes(gy)*dy/2];
   area_weights(index)=dx*dy*weights(gx)*weights(gy)/4/(c*b);
  end,end
 end
end
load_weights=area_weights.*((power+1)*max(0,.5+sign(offset)*points(:,1)/c).^power);
cursor=mod(cursor,8)+1;keys(cursor,:)=key;values(cursor,:)={points,area_weights,load_weights};
end

function out=clip_polygon(poly,n,H,bound,lower)
if isempty(poly) || ~isfinite(bound),out=poly;return;end
out=zeros(0,2);previous=poly(end,:);dp=H+previous*n-bound;
if ~lower,dp=-dp;end
for j=1:size(poly,1)
    current=poly(j,:);dc=H+current*n-bound;if ~lower,dc=-dc;end
    if (dc>=0)~=(dp>=0)
        out(end+1,:)=previous+(current-previous)*dp/(dp-dc); %#ok<AGROW>
    end
    if dc>=0,out(end+1,:)=current;end %#ok<AGROW>
    previous=current;dp=dc;
end
end
