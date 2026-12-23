function result=endsWith(s,pattern,varargin)
result=numel(s)>=numel(pattern) && strcmp(s(end-numel(pattern)+1:end),pattern);
end
