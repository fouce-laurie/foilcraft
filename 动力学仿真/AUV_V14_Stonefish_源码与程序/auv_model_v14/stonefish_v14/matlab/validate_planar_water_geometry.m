function validate_planar_water_geometry()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fullfile(deploy,'compat'),'-begin');
rand('state',73);cases=0;max_volume_relative=0;max_cg_m=0;max_second_normalized=0;max_cut=0;
dims={[2.5;.35;.24943617016709854],[.3;.8;1.2],[8;.02;.01]};
fractions=[2e-5 1e-4 .001903778475355938 .01 .1 .3 .49 .5 .51 .9 .99 .9999 1-2e-5];
angles=[0 1e-10 1e-6 .001 .023 .1 .5 pi/2 pi-1e-6 pi pi+.3 2*pi-.1];
for shape=1:numel(dims)
 d=dims{shape};box=prod(d);
 for angle=angles
  n=[-sin(angle);0;cos(angle)];
  for fraction=fractions
   volume=box*fraction;
   [a,f,s,c]=v14_flood_geometry(d,n,volume);
   [b,g,t,e,used]=v14_planar_geometry(d,n,volume);assert(used);
   er=abs(b-volume)/volume;cg=max(abs(f/a-g/b));mom=max(abs(s(:)/a-t(:)/b))/max(d)^2;
   max_volume_relative=max(max_volume_relative,er);max_cg_m=max(max_cg_m,cg);max_second_normalized=max(max_second_normalized,mom);max_cut=max(max_cut,abs(c-e));cases=cases+1;
   assert(er<1e-9 && cg<2e-7*max(d) && mom<2e-7 && abs(c-e)<2e-9*max(d),'Planar geometry mismatch');
  end
 end
end
% Actual nonzero roll, including very small transverse normals, must fall back.
d=dims{1};volume=prod(d)*.17;fallbacks=0;
for ny=[1e-15 -1e-8 .01 -.3]
 n=[.1;ny;.9];n=n/norm(n);
 [a,f,s,c]=v14_flood_geometry(d,n,volume);[b,g,t,e,used]=v14_planar_geometry(d,n,volume);
 assert(~used && isequal(a,b) && isequal(f,g) && isequal(s,t) && isequal(c,e));fallbacks=fallbacks+1;
end
for fraction=[0 1e-7 1-1e-7 1]
 [~,~,~,~,used]=v14_planar_geometry(d,[.1;0;.9],prod(d)*fraction);assert(~used);fallbacks=fallbacks+1;
end
% Equal number of changing inputs; include MEX boundary cost in both timings.
n=[-.023;0;sqrt(1-.023^2)];count=1000;
started=tic;for k=1:count,[a,f,s,c]=v14_flood_geometry(d,n,volume*(1+1e-5*sin(k)));end;reference=toc(started);
started=tic;for k=1:count,[a,f,s,c]=v14_planar_geometry(d,n,volume*(1+1e-5*sin(k)));end;candidate=toc(started);
report=struct('passed',true,'planar_cases',cases,'fallback_cases',fallbacks,'max_volume_relative_error',max_volume_relative,'max_centroid_difference_m',max_cg_m,'max_normalized_second_moment_difference',max_second_normalized,'max_cut_difference',max_cut,'reference_seconds',reference,'candidate_seconds',candidate,'geometry_speedup',reference/candidate,'live_model_modified',false);
fid=fopen(fullfile(deploy,'results/planar_water_geometry_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
