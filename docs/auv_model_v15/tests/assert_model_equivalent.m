function assert_model_equivalent(actual,expected,absolute,relative,name)
% Compare complete diagnostics, including array shapes and NaN/Inf masks.
if nargin<3,absolute=1e-8;end
if nargin<4,relative=1e-10;end
if nargin<5,name='model';end
assert(strcmp(class(actual),class(expected)) && isequal(size(actual),size(expected)),...
 'V14:EquivalentShape','Class/shape changed at %s.',name);
if isstruct(actual)
 fields=fieldnames(expected);assert(isequal(fieldnames(actual),fields),'V14:EquivalentFields','Fields changed at %s.',name);
 for index=1:numel(actual)
  for j=1:numel(fields)
   assert_model_equivalent(actual(index).(fields{j}),expected(index).(fields{j}),absolute,relative,[name '.' fields{j}]);
  end
 end
elseif iscell(actual)
 for j=1:numel(actual),assert_model_equivalent(actual{j},expected{j},absolute,relative,sprintf('%s{%d}',name,j));end
elseif isnumeric(actual)
 assert(isequal(isnan(actual),isnan(expected)) && isequal(isinf(actual),isinf(expected)),...
  'V14:EquivalentFinite','Finite mask changed at %s.',name);
 finite=isfinite(expected);
 assert(all(abs(actual(finite)-expected(finite))<=absolute+relative*abs(expected(finite))),...
  'V14:EquivalentValues','Numerical difference exceeds tolerance at %s.',name);
 assert(isequal(actual(isinf(actual)),expected(isinf(expected))),'V14:EquivalentInfinity','Infinity sign changed at %s.',name);
else
 assert(isequaln(actual,expected),'V14:EquivalentMetadata','Metadata changed at %s.',name);
end
end
