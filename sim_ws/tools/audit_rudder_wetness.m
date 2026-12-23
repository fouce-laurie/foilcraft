function audit_rudder_wetness()
% Diagnostic use of original V14 rudder force code at recorded frozen states.
here=fileparts(mfilename('fullpath'));base=fileparts(here);project=fullfile(base,'native','auv_model_v14');deploy=fullfile(project,'stonefish_v14');
addpath(project);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
folder=fullfile(base,'verification','20261115_controller_checks');items=jsondecode(fileread(fullfile(folder,'rudder_audit_inputs.json')));records=cell(numel(items),1);
P=auv_parameters();P.transition.fold_rate_f=0;P.transition.fold_rate_r=0;
for k=1:numel(items)
 item=items(k);c=auv_command(item.command);[tau,detail]=auv_force_rudders(item.state(:),c,P,item.time);
 records{k}=struct('label',item.label,'time',item.time,'wrench_b',tau,'detail',detail);
end
file=fopen(fullfile(folder,'rudder_wetness_audit.json'),'w');fprintf(file,'%s',jsonencode(records));fclose(file);
end
