function validate_diagnostic_points()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
[~,execution]=auv_prepare_step_parameters(auv_parameters());h=execution.side_hydro;original=execution.side_parameters;
foil=struct('chord',.3,'span',.5,'thickness',.02,'area_each',.15,'area_each_user_override',false);
rand('state',814);n=72;v=[12;.5;.2];omega=[.3;-.2;.1];points=rand(3,n)-.5;velocities=(rand(3,n)-.5)*.1;immersion=rand(n,1);depth=(rand(n,1)-.2)*2;
R=eye(3);cases=0;
for trial=1:8
 P=original;
 names={'foil_CL','foil_CD','foil_xcp_from_mac_m','foil_alpha_deg','foil_CD_alpha_deg','foil_xcp_alpha_deg'};
 if trial>=2 && trial<=7
  name=names{trial-1};P.hydro.(name)(3)=P.hydro.(name)(3)+.001;
 elseif trial==8,P.hydro.foil_table_enforce_symmetry=false;end
 [tau,aux,details]=v14_diag_foil_points(v,omega,points,R,h,foil,0,immersion,P,depth,velocities,true);
 for j=1:n
  [a,b,d]=v14_foil_point(v,omega,points(:,j),R,h,foil,0,immersion(j),P,depth(j),velocities(:,j),true);
  assert(isequal(typecast(a(:),'uint64'),typecast(tau(:,j),'uint64')),'Point wrench bits changed');
  assert(isequal(typecast(b(:),'uint64'),typecast(aux(:,j),'uint64')),'Point auxiliary bits changed');
  assert(strcmp(jsonencode(d),jsonencode(details(j))),'Point diagnostics changed');cases=cases+1;
 end
end
report=struct('passed',true,'cases',cases,'table_configurations',8,'wrench_and_aux_bits_equal',true,'all_diagnostics_equal',true,'live_model_modified',false);
fid=fopen(fullfile(deploy,'results/diag4_points_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
