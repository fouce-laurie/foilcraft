function validate_runtime_helpers()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fullfile(deploy,'compat'),'-begin');
values={NaN,-0,Inf,-Inf,[],true,[1,2],zeros(0,3),[NaN,Inf,-1],single(NaN),uint64(2^60),@sin,@cos,struct('b',{{1,NaN}},'a',[1,2]),[1+2i,NaN+i],sparse([1,0;0,NaN])};
for j=1:numel(values),for k=1:numel(values),assert(isequaln(values{j},values{k})==v14_reference_isequaln(values{j},values{k}));end;end
attributes={{'real','finite'},{'scalar'},{'vector'},{'size',[1,2]},{'size',[1;2]},{'numel',2},{'row'},{'column'},{'binary'},{'integer'},{'positive'},{'nonnegative'},{'>=',0},{'<',1},{'nonnan'},{'nonzero'},{'nonempty'},{'increasing'}};
classes={{'numeric'},{'double','logical'},{'float'},{}};
for j=1:numel(values),for k=1:numel(attributes),for c=1:numel(classes)
 original=true;fast=true;
 try,v14_reference_validateattributes(values{j},classes{c},attributes{k});catch,original=false;end
 try,validateattributes(values{j},classes{c},attributes{k});catch,fast=false;end
 assert(original==fast,sprintf('validator input %d / attrs %d / classes %d',j,k,c));
end;end;end
for a={rand(3,1),rand(1,3),rand(3,8),rand(8,3),single(rand(3,1))}
 assert(isequaln(cross(a{1},a{1}+1),v14_reference_cross(a{1},a{1}+1)));
end
report=struct('passed',true,'equality_pairs',numel(values)^2,'validator_cases',numel(values)*numel(attributes)*numel(classes));
fid=fopen(fullfile(deploy,'results','runtime_helpers_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
