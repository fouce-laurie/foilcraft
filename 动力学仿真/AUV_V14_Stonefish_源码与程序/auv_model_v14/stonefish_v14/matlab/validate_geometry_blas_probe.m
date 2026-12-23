function validate_geometry_blas_probe()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();rand('state',818);passes=[true,true];
for trial=1:100
 n=17;points=rand(n,2)-.5;R=rand(3,3)-.5;r=rand(3,1)-.5;normal=rand(3,1)-.5;H=rand();rdot=zeros(3,1);position=zeros(3,n);depth=zeros(n,1);velocity=zeros(3,n);
 for j=1:n
  offset=R*[points(j,:)';0];position(:,j)=r+offset;velocity(:,j)=rdot+cross([0;0;0],offset);depth(j)=H+normal'*offset;
 end
 for mode=1:2
  [p,h,v]=v14_geometry_blas_probe(points,R,r,normal,H,rdot,mode);
  passes(mode)=passes(mode)&&isequal(typecast(p(:),'uint64'),typecast(position(:),'uint64'))&&isequal(typecast(h(:),'uint64'),typecast(depth(:),'uint64'))&&isequal(typecast(v(:),'uint64'),typecast(velocity(:),'uint64'));
 end
end
report=struct('passed',any(passes),'gemv_ddot_bits_equal',passes(1),'gemm_ddot_bits_equal',passes(2),'cases',1700);
fid=fopen(fullfile(deploy,'results/reduce7_geometry_probe.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
