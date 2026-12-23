function auv_build_compiled_kernels()
% 从V14当前公式生成MEX，只编译数值运算；不改变模型参数、积分和机构边界。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
folder=fullfile(root,'accelerators');generated=fullfile(folder,'generated_v14');
if ~exist(generated,'dir'),mkdir(generated);end
addpath(generated,'-begin');cleanup=onCleanup(@()rmpath(generated));
P=auv_parameters();c=auv_command();a=auv_force_context(zeros(12,1),c,P);
K=auv_compiled_force_parameters(P);cmd=struct('main_flap_deg',c.main_flap_deg);
cfg=coder.config('mex');cfg.TargetLang='C++';cfg.GenerateReport=false;
cfg.IntegrityChecks=false;cfg.ResponsivenessChecks=false;
% 主翼原公式逐字提取；GUI诊断仍由机构脚本按原公式生成。
source=fileread(fullfile(root,'model','forces','auv_force_main_wings.m'));
first=strfind(source,'a=auv_force_context(state,command,P);');
last=strfind(source,'    if nargout<2,continue;end');
polar_first=strfind(source,'function [CL,CD]=main_wing_polar(');
polar_source=source(polar_first(1):end);
body=source(first(1):last(1)-1);
body=strrep(body,'a=auv_force_context(state,command,P);','');
body=strrep(body,"detail=struct('status','provisional_unvalidated','integration','distributed_wet_area','wings',struct());",'');
body=strrep(body,'auv_main_wing_quadrature(','auv_main_quadrature_compiled(');
body=strrep(body,'auv_wave_environment(','auv_wave_compiled(');
body=strrep(body,'~isempty(m.reference_speed_m_s)','~isnan(m.reference_speed_m_s)');
body=strrep(body,'GLf=n.gain_Lf(j);GDf=n.gain_Df(j);',...
    'coder.varsize(''GDf'',[1 Inf],[false true]);GLf=n.gain_Lf(j);GDf=n.gain_Df(j);');
% 两侧翼面结构在Coder中分别定型，避免不同几何字段合并。
body=strrep(body,"foil=P.geom.(side).wing;",'if j<=2,foil=P.geom.front.wing;else,foil=P.geom.rear.wing;end;');
write_source(fullfile(generated,'auv_main_force_compiled.m'),...
    ['function tau=auv_main_force_compiled(state,command,P,time,a)' newline body newline ...
    'end' newline 'end' newline 'function value=limit(value,bound)' newline ...
    'value=min(max(value,-bound),bound);' newline 'end' newline polar_source]);
source=fileread(fullfile(root,'model','auv_main_wing_quadrature.m'));
source=strrep(source,'auv_main_wing_quadrature(','auv_main_quadrature_compiled(');
source=strrep(source,'auv_wave_environment(','auv_wave_compiled(');
% 原全湿参考点缓存包含异构cell，编译版本直接生成同样的全部高斯点。
start=strfind(source,'persistent keys values cursor');finish=strfind(source,'nodes=[-sqrt(3/5),0,sqrt(3/5)];weights=[5/9,8/9,5/9];');
source=[source(1:start(1)-1),source(finish(end):end)];
source=strrep(source,'cursor=mod(cursor,8)+1;keys(cursor,:)=key;values(cursor,:)={points,area_weights,load_weights};','');
source=strrep(source,'points(end+1,:)=point;area_weights(end+1,1)=w;load_weights(end+1,1)=w*profile;',...
    'points=[points;point];area_weights=[area_weights;w];load_weights=[load_weights;w*profile];');
source=strrep(source,'out(end+1,:)=previous+(current-previous)*dp/(dp-dc);',...
    'out=[out;previous+(current-previous)*dp/(dp-dc)];');
source=strrep(source,'out(end+1,:)=current;','out=[out;current];');
write_source(fullfile(generated,'auv_main_quadrature_compiled.m'),source);
source=fileread(fullfile(root,'model','auv_wave_environment.m'));
write_source(fullfile(generated,'auv_wave_compiled.m'),strrep(source,'auv_wave_environment(','auv_wave_compiled('));
T=coder.typeof(K);
T.Fields.main_wings.Fields.flap.Fields.input_mode=coder.typeof('x',[1 16],[false true]);
clear auv_main_wings_v14_mex
codegen('-config',cfg,'auv_main_force_compiled','-args',{zeros(12,1),cmd,T,0,a},...
    '-d',fullfile(generated,'build_main'),'-o',fullfile(folder,'auv_main_wings_v14_mex'));
source=fileread(fullfile(root,'model','forces','auv_force_struts.m'));
first=strfind(source,'a=auv_force_context(state,command,P);g=a.geometry;');
body=source(first(1):end);
body=strrep(body,'a=auv_force_context(state,command,P);','');
write_source(fullfile(generated,'auv_struts_compiled.m'),...
    ['function [tau,detail]=auv_struts_compiled(state,P,a)' newline body]);
clear auv_struts_v14_mex
codegen('-config',cfg,'auv_struts_compiled','-args',{zeros(12,1),T,a},...
    '-d',fullfile(generated,'build_struts'),'-o',fullfile(folder,'auv_struts_v14_mex'));
manifest=struct();manifest_file=fullfile(folder,'compiled_kernel_manifest.mat');
if exist(manifest_file,'file')==2,saved=load(manifest_file,'manifest');manifest=saved.manifest;end
paths={'model/forces/auv_force_main_wings.m','model/auv_main_wing_quadrature.m',...
    'model/auv_wave_environment.m','model/auv_compiled_force_parameters.m',...
    'model/auv_wing_strip_quadrature.m','model/auv_fold_exposure.m','model/auv_mechanism_exposure.m',...
    'accelerators/generated_v14/auv_main_force_compiled.m',...
    'accelerators/generated_v14/auv_main_quadrature_compiled.m',...
    'accelerators/generated_v14/auv_wave_compiled.m'};
entry=struct('paths',{paths},'contents',{{}});
for k=1:numel(paths),entry.contents{k}=fileread(fullfile(root,paths{k}));end
manifest.auv_main_wings_v14_mex=entry;
paths={'model/forces/auv_force_struts.m','model/auv_compiled_force_parameters.m',...
    'model/auv_fold_exposure.m','model/auv_mechanism_exposure.m',...
    'accelerators/generated_v14/auv_struts_compiled.m'};
entry=struct('paths',{paths},'contents',{{}});
for k=1:numel(paths),entry.contents{k}=fileread(fullfile(root,paths{k}));end
manifest.auv_struts_v14_mex=entry;
save(fullfile(folder,'compiled_kernel_manifest.mat'),'manifest');
clear auv_compiled_kernels_ready
fprintf('V14 compiled kernels built. Run test_compiled_kernels before use.\n');
end
function write_source(file,source)
% 本机Coder使用GBK；生成文件的运行时错误文本使用ASCII，原脚本中文说明完整保留。
source=regexprep(source,'''[^''\r\n]*[^\x00-\x7F][^''\r\n]*''','''V14 numeric kernel validation failed.''');
fid=fopen(file,'w','n','UTF-8');assert(fid>=0,'V14:BuildFile','Cannot write generated source.');
cleanup=onCleanup(@()fclose(fid));
fprintf(fid,'%s',source);
end
