function auv_build_main_diagnostics_kernel()
% Compile the complete original main-wing diagnostics, including all points.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
folder=fullfile(root,'accelerators');generated=fullfile(folder,'generated_v14_diagnostics');
binary_dir=fullfile(folder,'diagnostics_rt_v15');if ~exist(binary_dir,'dir'),mkdir(binary_dir);end
if ~exist(generated,'dir'),mkdir(generated);end
shared=fullfile(folder,'generated_v14');addpath(generated,shared,'-begin');
cleanup=onCleanup(@()rmpath(generated,shared)); %#ok<NASGU>
file=fullfile(root,'model','forces','auv_force_main_wings.m');source=fileread(file);
first=strfind(source,'a=auv_force_context(state,command,P);g=a.geometry;');
source=['function [tau,detail]=auv_main_detail_compiled(state,command,P,time,a)' newline source(first(1):end)];
source=strrep(source,'a=auv_force_context(state,command,P);','');
source=strrep(source,'for j=1:4','for j=coder.unroll(1:4)');
source=strrep(source,'auv_main_wing_quadrature(','auv_main_quadrature_compiled(');
source=strrep(source,'auv_wave_environment(','auv_wave_compiled(');
source=strrep(source,'~isempty(m.reference_speed_m_s)','~isnan(m.reference_speed_m_s)');
source=strrep(source,'GLf=n.gain_Lf(j);GDf=n.gain_Df(j);',...
 'coder.varsize(''GDf'',[1 Inf],[false true]);GLf=n.gain_Lf(j);GDf=n.gain_Df(j);');
source=strrep(source,'foil=P.geom.(side).wing;','if j<=2,foil=P.geom.front.wing;else,foil=P.geom.rear.wing;end;');
source=regexprep(source,'''[^''\r\n]*[^\x00-\x7F][^''\r\n]*''','''V14 numeric validation failed.''');
file=fullfile(generated,'auv_main_detail_compiled.m');fid=fopen(file,'w','n','UTF-8');assert(fid>=0);fprintf(fid,'%s',source);fclose(fid);
P=auv_parameters();c=auv_command();K=auv_compiled_force_parameters(P);a=auv_force_context(zeros(12,1),c,P);
T=coder.typeof(K);T.Fields.main_wings.Fields.flap.Fields.input_mode=coder.typeof('x',[1 16],[false true]);
cfg=coder.config('mex');cfg.TargetLang='C++';cfg.GenerateReport=false;cfg.IntegrityChecks=false;cfg.ResponsivenessChecks=false;
clear auv_main_diagnostics_v14_mex
codegen('-config',cfg,'auv_main_detail_compiled','-args',{zeros(12,1),struct('main_flap_deg',c.main_flap_deg),T,0,a},...
 '-d',fullfile(generated,'build_main_detail'),'-o',fullfile(binary_dir,'auv_main_diagnostics_v14_mex'));
addpath(binary_dir,'-begin');rehash;
paths={'model/forces/auv_force_main_wings.m','model/auv_main_wing_quadrature.m','model/auv_compiled_force_parameters.m',...
 'model/auv_wave_environment.m','model/auv_wing_strip_quadrature.m','model/auv_build_main_diagnostics_kernel.m',...
 'accelerators/generated_v14/auv_main_quadrature_compiled.m','accelerators/generated_v14/auv_wave_compiled.m',...
 'accelerators/generated_v14_diagnostics/auv_main_detail_compiled.m'};
entry=struct('paths',{paths},'contents',{{}},'binary_path','accelerators/diagnostics_rt_v15/auv_main_diagnostics_v14_mex.mexw64');for j=1:numel(paths),entry.contents{j}=fileread(fullfile(root,paths{j}));end
file=fullfile(folder,'compiled_kernel_manifest.mat');data=load(file,'manifest');manifest=data.manifest;
manifest.auv_main_diagnostics_v14_mex=entry;save(file,'manifest');clear auv_compiled_kernels_ready
fprintf('V14 complete main-wing diagnostics compiled.\n');
end
