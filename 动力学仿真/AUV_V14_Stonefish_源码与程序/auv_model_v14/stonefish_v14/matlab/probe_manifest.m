function probe_manifest()
deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
description=jsondecode(fileread(fullfile(deploy,'runtime','native_sources.json')));
for k=1:numel(description.files)
 item=description.files(k);fid=fopen(fullfile(root,item.path),'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);
 if ~strcmp(hash('sha256',char(bytes')),item.sha256),disp(['HASH MISMATCH ' item.path]);end
end
s=load(fullfile(root,'accelerators','compiled_kernel_manifest.mat'),'manifest');disp(fieldnames(s.manifest));e=s.manifest.auv_rhs_numeric_v14_mex;disp(which('auv_rhs_numeric_v14_mex'));disp(fullfile(root,e.binary_path));
for k=1:numel(e.paths)
 if ~strcmp(fileread(fullfile(root,e.paths{k})),e.contents{k}),disp(['CONTENT MISMATCH ' e.paths{k}]);end
end
end
