function auv_build_lookup_kernels()
% Native STL batch slicing and monotone height interpolation, using VS 2022.
root=fileparts(fileparts(mfilename('fullpath')));folder=fullfile(root,'accelerators');
binary_dir=fullfile(folder,'lookup_rt_v15');if ~exist(binary_dir,'dir'),mkdir(binary_dir);end
addpath(root);auv_v15_prepare_paths();clear auv_slice_grid_v14_mex auv_lookup_cubic_v14_mex
names={'auv_slice_grid_v14_mex','auv_lookup_cubic_v14_mex'};
for j=1:numel(names)
 mex('-O','-R2018a',fullfile(folder,[names{j} '.cpp']),'-outdir',binary_dir,'-output',names{j});
end
addpath(binary_dir,'-begin');rehash;
file=fullfile(folder,'compiled_kernel_manifest.mat');data=load(file,'manifest');manifest=data.manifest;
for j=1:numel(names)
 paths={['accelerators/' names{j} '.cpp'],'model/auv_build_lookup_kernels.m'};
 if j==1,paths{end+1}='accelerators/auv_exact_clip_mex.cpp';
 else,paths{end+1}='model/auv_lookup_cubic_height.m';end
 entry=struct('paths',{paths},'contents',{{}},'binary_path',['accelerators/lookup_rt_v15/' names{j} '.mexw64']);
 for k=1:numel(paths),entry.contents{k}=fileread(fullfile(root,paths{k}));end
 manifest.(names{j})=entry;
end
save(file,'manifest');clear auv_compiled_kernels_ready
end
