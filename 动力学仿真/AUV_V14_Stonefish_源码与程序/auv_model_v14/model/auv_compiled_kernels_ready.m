function ready=auv_compiled_kernels_ready(name)
% 每次路径准备后核对源码与编译清单；过期或缺失的内核自动退回MATLAB。
persistent checked available
if isempty(checked)
    checked=true;available=struct();
    % 一次探测叶函数，避免每个RK4级反复扫描Windows搜索路径。
    leaves={'auv_added_mass_exact_mex','auv_foil_surface_exact_mex','auv_exact_clip_mex','auv_lookup_cubic_v14_mex'};
    for j=1:numel(leaves),available.(leaves{j})=exist(leaves{j},'file')==3;end
    root=fileparts(fileparts(mfilename('fullpath')));
    file=fullfile(root,'accelerators','compiled_kernel_manifest.mat');
    if exist(file,'file')==2
        data=load(file,'manifest');names=fieldnames(data.manifest);
        for j=1:numel(names)
            entry=data.manifest.(names{j});ok=exist(names{j},'file')==3;
            if isfield(entry,'binary_path')
                ok=ok && strcmpi(which(names{j}),fullfile(root,entry.binary_path));
            end
            for k=1:numel(entry.paths)
                source=fullfile(root,entry.paths{k});
                ok=ok && exist(source,'file')==2 && strcmp(fileread(source),entry.contents{k});
            end
            available.(names{j})=ok;
        end
    end
end
ready=isfield(available,name) && available.(name);
end
