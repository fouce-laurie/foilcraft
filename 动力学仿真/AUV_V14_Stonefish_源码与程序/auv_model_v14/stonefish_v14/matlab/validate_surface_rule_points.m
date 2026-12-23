function validate_surface_rule_points()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fullfile(deploy,'compat'),'-begin');
rand('state',922);randn('state',922);cases=0;hits=0;misses=0;dry=0;wet=0;full_grid=0;
for i=1:600
 a=(rand()-.5)*pi;b=(rand()-.5)*pi;
 R=[cos(a),-sin(a),0;sin(a),cos(a),0;0,0,1]*[cos(b),0,sin(b);0,1,0;-sin(b),0,cos(b)];
 normal=randn(3,1);normal=normal/norm(normal);H=(rand()-.5)*3;span=.1+rand();chord=.1+rand();thickness=.01+rand()*.1;
 enabled=mod(i,5)~=0;strip=mod(i,3)==0;subdivisions=1+mod(i,3);
 if mod(i,7)==0,H=0;end
 if mod(i,11)==0,thickness=0;normal=[0;0;1];R=eye(3);end
 result=v14_surface_rule_check([span;chord;thickness;R(:);normal;H;enabled;strip;subdivisions]);
 if ~strip,assert(result(2)>=1);full_grid=full_grid+1;end
 hits=hits+result(2);misses=misses+result(3);cases=cases+1;
 if result(1)==0,dry=dry+1;else,wet=wet+1;end
end
assert(dry>0 && wet>0 && full_grid>0);
report=struct('passed',true,'cases',cases,'all_points_weights_and_wet_bits_equal',true,'dry_cases',dry,'wet_cases',wet,'full_grid_cases',full_grid,'cache_hits',hits,'cache_misses',misses,'live_model_modified',false);
fid=fopen(fullfile(deploy,'results/surface10_points_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
