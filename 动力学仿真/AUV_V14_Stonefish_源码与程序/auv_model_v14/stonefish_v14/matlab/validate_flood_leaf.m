function validate_flood_leaf()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();P=auv_parameters();d=P.flood.geometry.dimensions_m;maxerr=0;
for normal=[0 0 1;1 0 1;.1 .2 1;.3 .2 -.5]'
 normal=normal/norm(normal);
 for fraction=[.001 .1 .5 .9 .999]
  [v,f,s,c]=auv_flood_geometry(d,normal,P.flood.capacity_m3*fraction);
  [vv,ff,ss,cc]=v14_flood_geometry(d,normal,P.flood.capacity_m3*fraction);
  err=max(abs([v;f;s(:);c]-[vv;ff;ss(:);cc]));assert(err<1e-10);maxerr=max(maxerr,err);
 end
end
fid=fopen(fullfile(deploy,'results','flood_leaf_validation.json'),'w');fprintf(fid,'%s',jsonencode(struct('passed',true,'max_error',maxerr,'cases',20)));fclose(fid);
end
