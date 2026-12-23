function ready=v14_vertical_disturbance_ready()
% Build integrity only; this addition was explicitly requested without tests.
persistent checked saved
if isempty(checked)
 checked=true;saved=false;deploy=fileparts(fileparts(mfilename('fullpath')));file=fullfile(deploy,'runtime/vertical_disturbance_sources.json');
 if exist(file,'file')
  data=jsondecode(fileread(file));saved=true;
  for k=1:numel(data.files)
   item=data.files(k);path=fullfile(deploy,item.path);
   if ~exist(path,'file'),saved=false;break;end
   fid=fopen(path,'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);
   if ~strcmp(hash('sha256',char(bytes')),item.sha256),saved=false;break;end
  end
 end
end
ready=saved;
end
