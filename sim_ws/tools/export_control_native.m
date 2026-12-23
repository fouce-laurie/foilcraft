function export_control_native()
root=fileparts(fileparts(fileparts(mfilename('fullpath'))));d=fullfile(root,'sim_ws/native/auv_model_v14');addpath(d);addpath(fullfile(d,'stonefish_v14/compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();K=auv_rhs_numeric_parameters(P);packed=auv_rhs_pack_parameters(K);[fields,last]=layout(K,'',0);assert(last==1728);
out=fullfile(root,'ros_ws/src/auv14_model/data');save('-mat7-binary',fullfile(out,'v14_native_parameters.mat'),'packed');
f=fopen(fullfile(out,'v14_native_layout.json'),'w');fprintf(f,'%s',jsonencode(fields));fclose(f);
end
function [fields,n]=layout(v,name,n)
fields={};
if isstruct(v)
 keys=fieldnames(v);
 for i=1:numel(keys)
  key=keys{i};path=key;if ~isempty(name),path=[name '.' key];end
  [part,n]=layout(v.(key),path,n);fields=[fields;part];
 end
else
 count=numel(v);if ischar(v) && endsWith(name,'main_wings.flap.input_mode'),count=17;end
 fields={struct('path',name,'offset',n,'count',count)};n=n+count;
end
end
