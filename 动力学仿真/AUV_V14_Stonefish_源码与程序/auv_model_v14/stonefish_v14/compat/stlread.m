function tr=stlread(filename)
% Binary STL input adapter. All mesh validation/integration stays in model/.
fid=fopen(filename,'rb','ieee-le');assert(fid>=0,'Cannot open STL');
cleanup=onCleanup(@()fclose(fid));fseek(fid,80,'bof');n=fread(fid,1,'uint32');
raw=fread(fid,[50,n],'*uint8');assert(size(raw,2)==n,'Truncated binary STL');
coordinates=typecast(reshape(raw(13:48,:),[],1),'single');
tr=struct('Points',reshape(double(coordinates),3,[])',...
 'ConnectivityList',reshape(1:3*n,3,[])');
end
