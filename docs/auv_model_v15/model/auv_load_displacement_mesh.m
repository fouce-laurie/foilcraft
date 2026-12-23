function mesh=auv_load_displacement_mesh(path,scale,origin)
% 读取并验证闭合排水网格；缓存只保存几何，不保存姿态相关浮心。
persistent cached signature checked_at
validateattributes(scale,{'numeric'},{'real','finite','scalar','positive'});
validateattributes(origin,{'numeric'},{'real','finite','numel',3});
% 几何缓存的热路径不逐次访问磁盘；原点/缩放改变立即重新加载。
if ~isempty(signature) && isequal(signature(1:3),{path,scale,origin(:)}) && toc(checked_at)<1
 mesh=cached;return;
end
info=dir(path);checked_at=tic;
if isempty(info), error('auv:MissingDisplacementMesh','排水 STL 不存在：%s',path); end
key={path,scale,origin(:),info.bytes,info.datenum};
if ~isempty(signature) && isequal(signature,key), mesh=cached; return; end
tr=stlread(path); vertices=double(tr.Points)*scale-origin(:)';
faces=tr.ConnectivityList;
if isempty(faces) || any(~isfinite(vertices(:)))
    error('auv:InvalidDisplacementMesh','排水网格为空或坐标非有限。');
end
% 合并 STL 三角面的重复顶点，仅改变拓扑表示，不填补孔洞。
[vertices,~,index]=unique(vertices,'rows'); faces=index(faces);
edges=[faces(:,[1 2]);faces(:,[2 3]);faces(:,[3 1])];
[~,~,edge_id]=unique(sort(edges,2),'rows'); counts=accumarray(edge_id,1);
if any(counts~=2)
    error('auv:OpenDisplacementMesh','排水网格存在开口或非流形边，不能计算浮力。');
end
direction=2*(edges(:,1)<edges(:,2))-1;
if any(accumarray(edge_id,direction)~=0)
    error('auv:InconsistentMeshOrientation','相邻排水三角面的方向不一致。');
end
a=vertices(faces(:,1),:); b=vertices(faces(:,2),:); c=vertices(faces(:,3),:);
vol=sum(a.*cross(b,c,2),2)/6;
total=sum(vol);
if ~isfinite(total) || abs(total)<1e-12
    error('auv:InvalidMeshVolume','排水网格无有效体积。');
end
orientation=sign(total);
center=sum(vol.*(a+b+c)/4,1)/total;
mesh=struct('vertices_b',vertices,'faces',faces,'a',a,'b',b,'c',c,...
    'full_volume',abs(total),'full_center_b',center(:),'orientation',orientation,...
    'source_path',path,'length_scale',scale,'body_origin_mesh',origin(:),...
    'revision',[info.bytes,info.datenum]);
mesh.acceleration_token=tempname; % unique identity across mesh reloads and clear commands
cached=mesh; signature=key;
end

