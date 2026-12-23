function result=startsWith(s,pattern,varargin)
result=strncmp(s,pattern,numel(pattern));
end
