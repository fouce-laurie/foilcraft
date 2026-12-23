function [V,cb,immersion,mesh]=auv_mesh_buoyancy(eta,P)
if isfield(P,'geom') && isfield(P.geom,'lateral_symmetry_enable') && P.geom.lateral_symmetry_enable
    Q=P;Q.geom.lateral_symmetry_enable=false;
    [Va,ca,~,mesh]=raw_mesh_buoyancy(eta,Q);
    reflected=eta;reflected(4)=-eta(4);
    [Vb,cb_b]=raw_mesh_buoyancy(reflected,Q);
    V=(Va+Vb)/2;moment=zeros(3,1);
    if Va>0,moment=moment+Va*ca;end
    if Vb>0,moment=moment+Vb*(cb_b.*[1;-1;1]);end
    if V>1e-12,cb=moment/(2*V);else,V=0;cb=nan(3,1);end
    mesh.full_center_b(2)=0;immersion=V/mesh.full_volume;return;
end
[V,cb,immersion,mesh]=raw_mesh_buoyancy(eta,P);
end

function [V,cb,immersion,mesh]=raw_mesh_buoyancy(eta,P)
% 在艇体坐标中裁剪 STL；水平水面在艇体系的法向随 roll/pitch 改变。
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
% 控制分配对同一状态多次改变翼角，排水网格未改变，可复用体积积分。
persistent keys values centers ratios cursor
key={mesh.source_path,mesh.revision,mesh.full_volume,P.buoy.mesh_length_scale,...
    P.buoy.body_origin_mesh(:),eta([3 4 5]),P.buoy.waterline_depth,P.model.exact_acceleration_enable};
if isempty(cursor), keys=cell(8,1); values=zeros(8,1); centers=nan(3,8); ratios=zeros(8,1); cursor=0; end
for k=1:8
    if isequal(keys{k},key)
        V=values(k); cb=centers(:,k); immersion=ratios(k); return;
    end
end
phi=eta(4); theta=eta(5);
normal=[-sin(theta);cos(theta)*sin(phi);cos(theta)*cos(phi)];
[V,cb,immersion]=auv_clip_submerged_mesh(mesh,normal,eta(3)-P.buoy.waterline_depth,~P.model.exact_acceleration_enable);
cursor=mod(cursor,8)+1; keys{cursor}=key;
values(cursor)=V; centers(:,cursor)=cb; ratios(cursor)=immersion;
end

function [volume,center,immersion]=auv_clip_submerged_mesh(mesh,normal,offset,reference_scan)
% 水下半空间 normal*r+offset >= 0；返回体积及艇体系体积中心。
% 裁剪每个有向三角面。四面体积分原点选在水面上，因此封口平面
% 的体积和一阶矩贡献严格为零，无需构造封口三角网格。
validateattributes(normal,{'numeric'},{'real','finite','numel',3});
validateattributes(offset,{'numeric'},{'real','finite','scalar'});
scale=norm(normal);
if scale<=eps, error('auv:InvalidWaterplane','水面法向不能为零。'); end
normal=normal(:)/scale; offset=offset/scale; reference=-offset*normal;
if ~reference_scan && auv_compiled_kernels_ready('auv_exact_clip_mex')
 [volume,center,immersion]=auv_exact_clip_mex(mesh.a,mesh.b,mesh.c,normal,offset,...
  mesh.orientation,mesh.full_volume,mesh.full_center_b,mesh.acceleration_token);return;
end
da=mesh.a*normal+offset; db=mesh.b*normal+offset; dc=mesh.c*normal+offset;
if all(da>=0 & db>=0 & dc>=0)
    volume=mesh.full_volume; center=mesh.full_center_b; immersion=1; return;
elseif all(da<=0 & db<=0 & dc<=0)
    volume=0; center=nan(3,1); immersion=0; return;
end
inside=[da>=0,db>=0,dc>=0]; count=sum(inside,2);
a=mesh.a; b=mesh.b; c=mesh.c;
full=count==3;
[v,m]=integrate(a(full,:),b(full,:),c(full,:));
% 使用循环排列保持面方向；一个水下顶点生成三角形，两个生成四边形。
for k=1:3
    order=mod((k-1)+(0:2),3)+1;
    points={a,b,c}; distances={da,db,dc};
    one=count==1 & inside(:,k); two=count==2 & ~inside(:,k);
    mask=one|two;
    if ~any(mask), continue; end
    p=points{order(1)}(mask,:); q=points{order(2)}(mask,:); r=points{order(3)}(mask,:);
    dp=distances{order(1)}(mask); dq=distances{order(2)}(mask); dr=distances{order(3)}(mask);
    pq=p+(dp./(dp-dq)).*(q-p); pr=p+(dp./(dp-dr)).*(r-p);
    single=one(mask); double=two(mask);
    [vv,mm]=integrate(p(single,:),pq(single,:),pr(single,:)); v=v+vv; m=m+mm;
    [vv,mm]=integrate(pq(double,:),q(double,:),r(double,:)); v=v+vv; m=m+mm;
    [vv,mm]=integrate(pq(double,:),r(double,:),pr(double,:)); v=v+vv; m=m+mm;
end
volume=mesh.orientation*v;
if volume < -1e-10 || volume>mesh.full_volume+1e-9 || ~isfinite(volume)
    error('auv:SubmergedMeshIntegration','水下体积积分超出有效范围：%g。',volume);
end
volume=min(max(volume,0),mesh.full_volume);
if volume>1e-12, center=reference+m(:)/v;
else, center=nan(3,1); end
immersion=volume/mesh.full_volume;

    function [v,m]=integrate(p,q,r)
        p=p-reference'; q=q-reference'; r=r-reference';
        dv=sum(p.*cross(q,r,2),2)/6;
        v=sum(dv); m=sum(dv.*(p+q+r)/4,1);
    end
end
