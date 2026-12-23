function [entries,step_ready]=v14_performance_entries()
% Verify the deployment-only accelerators against their validated build.
persistent checked saved ready
if isempty(checked)
 checked=true;saved=struct();ready=false;
 deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);
 path=fullfile(deploy,'runtime','performance_sources.json');
 if exist(path,'file') && ~strcmp(getenv('V14_DISABLE_NATIVE'),'1') && ~strcmp(getenv('V14_DISABLE_PERFORMANCE'),'1')
  data=jsondecode(fileread(path));
  for j=1:numel(data.entries)
   e=data.entries(j);[ok,entry]=verify(e.files,root);
   if ok,entry.binary_path=e.binary_path;saved.(e.name)=entry;end
  end
  ready=verify(data.step_files,root);
 end
end
entries=saved;step_ready=ready;
end
function [ok,entry]=verify(files,root)
ok=true;entry=struct('paths',{{}},'contents',{{}});
for k=1:numel(files)
 item=files(k);path=fullfile(root,item.path);
 if ~exist(path,'file'),ok=false;return;end
 fid=fopen(path,'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);
 if ~strcmp(hash('sha256',char(bytes')),item.sha256),ok=false;return;end
 if ~endsWith(item.path,'.mex')
  entry.paths{end+1}=item.path;entry.contents{end+1}=char(bytes');
 end
end
end
