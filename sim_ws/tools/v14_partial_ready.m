function ready=v14_partial_ready()
persistent saved
if isempty(saved)
 saved=false;deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);
 file=fullfile(deploy,'runtime/partial_sources.json');
 if exist(file,'file')
  data=jsondecode(fileread(file));saved=data.enabled;
  for k=1:numel(data.files)
   item=data.files(k);path=fullfile(root,item.path);
   if ~exist(path,'file'),saved=false;break;end
   fid=fopen(path,'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);
   if ~strcmp(hash('sha256',char(bytes')),item.sha256),saved=false;break;end
  end
 end
end
ready=saved && ~strcmp(getenv('V14_DISABLE_PARTIAL_BATCH'),'1');
end
