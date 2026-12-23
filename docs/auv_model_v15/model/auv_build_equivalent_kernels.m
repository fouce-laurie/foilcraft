function auv_build_equivalent_kernels()
% Compile equivalent geometry and box-water moments; keep existing wing kernels.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();folder=fullfile(root,'accelerators');
binary_dir=fullfile(folder,'fixed_installation_v14');if ~exist(binary_dir,'dir'),mkdir(binary_dir);end
generated=fullfile(folder,'generated_v14_equivalent');if ~exist(generated,'dir'),mkdir(generated);end
addpath(generated,'-begin');clean=onCleanup(@()rmpath(generated)); %#ok<NASGU>
cfg=coder.config('mex');cfg.TargetLang='C++';cfg.GenerateReport=false;
cfg.IntegrityChecks=false;cfg.ResponsivenessChecks=false;
source=fileread(fullfile(root,'model','auv_geometry.m'));
first=strfind(source,'df=deg2rad(command.fold_front_deg);');last=strfind(source,'cursor=mod(cursor,4)+1;');
tail=strfind(source,'function geom=orient_main_wings');
body=source(first(1):last(end)-1);
Q=P;Q.model.geometry_acceleration_enable=false;prototype=auv_geometry(c,Q);
fields=fieldnames(prototype);initial='geom=struct(';
for j=1:numel(fields)
 name=fields{j};value=prototype.(name);kind='zeros';if islogical(value),kind='false';end
 if j>1,initial=[initial ','];end %#ok<AGROW>
 initial=[initial '''' name ''',' kind '(' num2str(size(value,1)) ',' num2str(size(value,2)) ')']; %#ok<AGROW>
end
initial=[initial ');'];
source=['function geom=auv_geometry_compiled(command,P)' newline initial newline body newline 'end' newline source(tail(end):end)];
file=fullfile(generated,'auv_geometry_compiled.m');fid=fopen(file,'w','n','UTF-8');assert(fid>=0);fprintf(fid,'%s',source);fclose(fid);
K=auv_geometry_numeric_parameters(P);cmd=struct('fold_front_deg',c.fold_front_deg,'fold_rear_deg',c.fold_rear_deg,...
 'foil_incidence_deg',c.foil_incidence_deg(:),'side_wing_rotation_deg',c.side_wing_rotation_deg(:));
clear auv_geometry_v14_mex auv_flood_geometry_v14_mex
codegen('-config',cfg,'auv_geometry_compiled','-args',{cmd,K},'-d',fullfile(generated,'build_geometry'),...
 '-o',fullfile(binary_dir,'auv_geometry_v14_mex'));
codegen('-config',cfg,'auv_flood_geometry','-args',{zeros(3,1),zeros(3,1),0},...
 '-d',fullfile(generated,'build_water'),'-o',fullfile(binary_dir,'auv_flood_geometry_v14_mex'));
manifest=struct();file=fullfile(folder,'compiled_kernel_manifest.mat');
if exist(file,'file')==2,data=load(file,'manifest');manifest=data.manifest;end
paths={'model/auv_geometry.m','model/auv_geometry_numeric_parameters.m','accelerators/generated_v14_equivalent/auv_geometry_compiled.m'};
manifest.auv_geometry_v14_mex=entry(root,paths);
manifest.auv_geometry_v14_mex.binary_path='accelerators/fixed_installation_v14/auv_geometry_v14_mex.mexw64';
manifest.auv_flood_geometry_v14_mex=entry(root,{'model/auv_flood_geometry.m'});
manifest.auv_flood_geometry_v14_mex.binary_path='accelerators/fixed_installation_v14/auv_flood_geometry_v14_mex.mexw64';
save(file,'manifest');clear auv_compiled_kernels_ready auv_geometry auv_flood_mass_properties
fprintf('V14 equivalent geometry/water kernels built.\n');
end

function e=entry(root,paths)
e=struct('paths',{paths},'contents',{{}});
for j=1:numel(paths),e.contents{j}=fileread(fullfile(root,paths{j}));end
end
