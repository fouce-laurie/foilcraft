function ready=v14_planar_water_ready()
% Separate manifest; reference native/performance validation stays untouched.
persistent checked saved
if isempty(checked)
 checked=true;saved=false;deploy=fileparts(fileparts(mfilename('fullpath')));
 file=fullfile(deploy,'runtime/planar_water_sources.json');
 if exist(file,'file')
  data=jsondecode(fileread(file));saved=data.enabled;
  for k=1:numel(data.files)
   item=data.files(k);path=fullfile(deploy,item.path);
   if ~exist(path,'file'),saved=false;break;end
   fid=fopen(path,'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);
   if ~strcmp(hash('sha256',char(bytes')),item.sha256),saved=false;break;end
  end
 end
end
ready=saved && ~strcmp(getenv('V14_DISABLE_PLANAR_WATER'),'1');
end
