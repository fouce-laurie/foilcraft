function varargout=load(filename,varargin)
% Container compatibility only; the original V14 lookup contents are retained.
deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);
if ischar(filename) && endsWith(filename,[filesep 'compiled_kernel_manifest.mat']) && ...
 exist(fullfile(deploy,'runtime','native_sources.json'),'file') && ...
 ~strcmp(getenv('V14_DISABLE_NATIVE'),'1')
 description=jsondecode(fileread(fullfile(deploy,'runtime','native_sources.json')));
 entry=struct('paths',{{}},'contents',{{}},'binary_path','stonefish_v14/compat/auv_rhs_numeric_v14_mex.mex');ok=true;
 for k=1:numel(description.files)
  item=description.files(k);path=fullfile(root,item.path);
  if ~exist(path,'file'),ok=false;break;end
  fid=fopen(path,'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);
  if ~strcmp(hash('sha256',char(bytes')),item.sha256),ok=false;break;end
  if ~endsWith(item.path,'.mex')
   entry.paths{end+1}=item.path;entry.contents{end+1}=char(bytes');
  end
 end
 manifest=struct();if ok,manifest.auv_rhs_numeric_v14_mex=entry;end
 if exist('v14_performance_entries','file')
  extra=v14_performance_entries();names=fieldnames(extra);
  for j=1:numel(names),manifest.(names{j})=extra.(names{j});end
 end
 result=struct('manifest',manifest);
 if nargout>0,varargout{1}=result;else,assignin('caller','manifest',manifest);end
 return;
end
if ischar(filename) && endsWith(filename,[filesep 'buoyancy_lookup.mat'])
 filename=fullfile(fileparts(fileparts(mfilename('fullpath'))),'runtime','buoyancy_lookup_octave.mat');
end
if nargout>0
 [varargout{1:nargout}]=builtin('load',filename,varargin{:});
else
 result=builtin('load',filename,varargin{:});names=fieldnames(result);
 for j=1:numel(names),assignin('caller',names{j},result.(names{j}));end
end
end
