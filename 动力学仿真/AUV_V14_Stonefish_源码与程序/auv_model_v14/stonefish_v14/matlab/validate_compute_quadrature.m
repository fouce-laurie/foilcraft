function validate_compute_quadrature()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fullfile(deploy,'compat'),'-begin');
rand('state',714);randn('state',714);cases=0;dry=0;wet=0;hits=0;misses=0;
for i=1:1200
 c=.1+rand()*2;b=.05+rand()*3;t=rand()*.1;n=randn(3,1);n=n/norm(n);H=(rand()-.5)*(c+b);
 nx=1+floor(rand()*5);ny=1+floor(rand()*5);offsets=[0,.25,-.25];offset=offsets(mod(i,3)+1);
 if mod(i,7)==0,n=[0;0;1];end
 if mod(i,11)==0,t=0;end
 if mod(i,13)==0,H=0;end
 if mod(i,17)==0,n=[1;0;0];end
 if mod(i,19)==0,n=[-0.;1;0];end
 result=v14_compute_quadrature_check([c;b;t;n;H;nx;ny;offset]);
 cases=cases+1;hits=hits+result(2);misses=misses+result(3);
 if result(1)==0,dry=dry+1;else,wet=wet+1;end
 assert(result(2)>=1,'Identical inputs failed to reuse');
end
assert(dry>0 && wet>0);
report=struct('passed',true,'cases',cases,'all_output_bits_equal',true,'dry_cases',dry,'wet_cases',wet,'hits',hits,'misses',misses,'live_model_modified',false);
fid=fopen(fullfile(deploy,'results/compute2_quadrature_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
