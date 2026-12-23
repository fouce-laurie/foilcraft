function T=auv_load_buoyancy_lookup(path)
% MAT 网格只加载一次，四个三维插值器及接触高度插值器在内存中缓存。
persistent cached signature checked_at
% 同一表在内存中重复查询不再每次访问磁盘；每秒检查一次外部文件更新。
% 启动V8/重新加载参数时仍会清空此缓存。
if ~isempty(signature) && strcmp(signature{1},path) && toc(checked_at)<1
    T=cached;return;
end
info=dir(path);
if isempty(info)
    error('auv:MissingBuoyancyLookup','浮力插值表不存在：%s。请先运行 build_buoyancy_lookup。',path);
end
key={path,info.bytes,info.datenum};
checked_at=tic;
if ~isempty(signature) && isequal(signature,key), T=cached; return; end
data=load(path,'lookup'); T=data.lookup;
assert(T.schema_version==1 && strcmp(T.method,'linear_volume_and_body_first_moment'),'浮力插值表格式不兼容。');
T=interpolants(T);
if isfield(T,'refinements')
 for j=1:numel(T.refinements),T.refinements{j}=interpolants(T.refinements{j});end
end
cached=T; signature=key;
end
function T=interpolants(T)
axes={T.pitch_axis,T.roll_axis,T.height_axis};
T.volume_function=griddedInterpolant(axes,T.volume_grid,'linear','none');
T.moment_functions=cell(3,1);
for a=1:3,T.moment_functions{a}=griddedInterpolant(axes,T.moment_body_grid(:,:,:,a),'linear','none');end
T.contact_function=griddedInterpolant(axes(1:2),T.contact_max_body,'linear','none');
end
