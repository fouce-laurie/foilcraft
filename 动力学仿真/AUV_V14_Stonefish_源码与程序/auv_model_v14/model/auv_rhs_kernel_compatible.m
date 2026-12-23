function ok=auv_rhs_kernel_compatible(K)
% Changes of parameter values are supported; unsupported ABI shapes fall back.
persistent prototype
if isempty(prototype)
 file=fullfile(fileparts(fileparts(mfilename('fullpath'))),'accelerators','rhs_numeric_prototype.mat');
 if exist(file,'file')~=2,ok=false;return;end
 data=load(file,'prototype');prototype=data.prototype;
end
ok=matches(K,prototype,'');
end
function ok=matches(value,reference,name)
ok=strcmp(class(value),class(reference));if ~ok,return;end
if isstruct(value)
 fields=fieldnames(reference);ok=isscalar(value) && isequal(fieldnames(value),fields);if ~ok,return;end
 for j=1:numel(fields)
  if ~matches(value.(fields{j}),reference.(fields{j}),[name '.' fields{j}]),ok=false;return;end
 end
elseif ischar(value) && endsWith(name,'.main_wings.flap.input_mode')
 ok=isrow(value) && numel(value)<=16;
else
 ok=isequal(size(value),size(reference));
end
end
