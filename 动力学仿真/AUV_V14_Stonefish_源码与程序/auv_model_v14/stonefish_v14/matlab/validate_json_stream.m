function validate_json_stream()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
rand('state',17);randn('state',17);numbers=randn(20000,1).*10.^(floor(rand(20000,1)*601)-300);
numbers=[numbers;0;-0.0;realmin;realmax;eps(0);NaN;Inf;-Inf];
tests={numbers,reshape(1:24,[2,3,4]),true(2,3),cell(0,1),{1,'中文',false;NaN,[],[1 2]},struct('text',{sprintf('引号"、反斜杠\\、换行\n制表\t'),char(1:31)},'value',{-0.0,1})};
data=jsondecode(fileread(fullfile(deploy,'results','water_roundoff_packets.json')));packet=data.reference(1);tests{end+1}=packet;
for k=1:numel(tests)
 a=jsondecode(v14_json_tree(tests{k}));b=jsondecode(v14_json_stream(tests{k}));assert(exact(a,b));
end
previous=zeros(1,20);candidate=previous;v14_json_tree(packet);v14_json_stream(packet);
for k=1:20,tic;v14_json_tree(packet);previous(k)=toc;tic;v14_json_stream(packet);candidate(k)=toc;end
previous=sort(previous);candidate=sort(candidate);a=(previous(10)+previous(11))/2;b=(candidate(10)+candidate(11))/2;
report=struct('passed',true,'cases',numel(tests),'random_doubles',numel(numbers),'decoded_bits_and_shapes_equal',true,'negative_zero_preserved',true,'previous_median_s',a,'candidate_median_s',b,'speedup',a/b);
fid=fopen(fullfile(deploy,'results/json_stream_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
function same=exact(a,b)
same=strcmp(class(a),class(b))&&isequal(size(a),size(b));if ~same,return;end
if isstruct(a)
 fields=fieldnames(a);same=isequal(fields,fieldnames(b));if ~same,return;end
 for k=1:numel(a),for j=1:numel(fields),if ~exact(a(k).(fields{j}),b(k).(fields{j})),same=false;return;end;end;end
elseif iscell(a)
 for k=1:numel(a),if ~exact(a{k},b{k}),same=false;return;end;end
elseif isa(a,'double'),same=isequal(typecast(a(:),'uint64'),typecast(b(:),'uint64'));
else,same=isequaln(a,b);end
end
