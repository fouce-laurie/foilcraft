function validate_workspace_lifetime()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=v14_slosh_parameters(auv_parameters(),true);command=auv_command();wave=v14_disturbance_default();wave.enabled=true;
x=zeros(16,1);x(3)=.2;x(5)=.023;x(7)=12;x(11)=.1;x(13)=P.flood.capacity_m3*.5;x(14)=x(13);
memory=[];comparisons=0;
for i=1:60
 Q=P;Q.surface.foil_quadrature_subdivisions=1+mod(i,3);count=1+7*mod(i,2);args={x,command,.02,Q,1,count,wave};
 [b,db,sb]=v14_workspace_slosh_fast_batch(args{:});
 if mod(i,20)==0
  [a,da,sa]=v14_mass_slosh_fast_batch(args{:});
  assert(isequal(typecast(a(:),'uint64'),typecast(b(:),'uint64')) && isequaln(sa,sb));
  da=rmfield(da,{'water_geometry_execution','compute_optimization'});db=rmfield(db,{'water_geometry_execution','compute_optimization'});
  assert(strcmp(jsonencode(da),jsonencode(db)));comparisons=comparisons+1;
  clear v14_workspace_slosh_step;
 end
 token=regexp(fileread('/proc/self/status'),'VmRSS:\s+(\d+) kB','tokens');memory(end+1)=str2double(token{1}{1});
end
growth=max(memory(31:end))-min(memory(13:30));assert(growth<16384,'Scratch memory grew unexpectedly');
report=struct('passed',true,'calls',60,'unload_reload_comparisons',comparisons,'bitwise_outputs_equal',true,'resident_memory_kib',memory,'warm_resident_growth_kib',growth,'live_model_modified',false);
fid=fopen(fullfile(deploy,'results/workspace6_lifetime_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
