function values=auv_rhs_pack_parameters(K)
% Pack once per validated parameter set, keeping the MEX hot ABI contiguous.
values=pack(K,'');
end
function values=pack(value,name)
if isstruct(value)
 fields=fieldnames(value);parts=cell(numel(fields),1);
 for j=1:numel(fields),parts{j}=pack(value.(fields{j}),[name '.' fields{j}]);end
 values=vertcat(parts{:});
elseif ischar(value) && endsWith(name,'.main_wings.flap.input_mode')
 values=zeros(17,1);values(1)=numel(value);values(2:1+numel(value))=double(value(:));
else
 values=double(value(:));
end
end
