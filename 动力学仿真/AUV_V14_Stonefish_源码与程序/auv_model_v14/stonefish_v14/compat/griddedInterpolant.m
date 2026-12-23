function f=griddedInterpolant(axes,values,method,extrapolation)
% MATLAB linear/no-extrapolation adapter; preserve the supplied grid values.
assert(strcmp(method,'linear') && strcmp(extrapolation,'none'));
axes=cellfun(@(a)double(a(:)),axes,'UniformOutput',false);
f=@(varargin)interpn(axes{:},values,varargin{:},'linear',NaN);
end
