function validate_diagnostic_reduction_points()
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
 [tau,aux,details]=v14_reduce_foil_points(v,omega,points,R,h,foil,0,immersion,P,depth,velocities,true);
 weights=rand(n,1);weights(1:7:end)=0;wet=sum(weights);imm=.6;
 total=zeros(6,1);summary=zeros(3,1);averages=zeros(1,11);d=details(1);
 fields={'V','Vxz','q','alpha_rad','CL','CD','KL','KD','speed_gate','depth_H_m','mu'};
 for j=1:n
  total=total+tau(:,j);summary(1:2)=summary(1:2)+aux(1:2,j);summary(3)=summary(3)+weights(j)*aux(3,j)/wet;
  row=details(j);averages=averages+weights(j)/wet*[row.V,row.Vxz,row.q,row.alpha_rad,row.CL,row.CD,row.KL,row.KD,row.speed_gate,row.depth_H_m,row.mu];
 end
 for k=1:numel(fields),d.(fields{k})=averages(k);end
 d.immersion=imm;d.lift_N=summary(1);d.alpha_rad=summary(3);
 [a,b,info]=v14_reduce_foil_points(v,omega,points,R,h,foil,0,immersion,P,depth,velocities,true,weights,wet,imm);
 assert(isequal(typecast(a(:),'uint64'),typecast(total(:),'uint64')),'Reduced wrench bits changed');
 assert(isequal(typecast(b(:),'uint64'),typecast(summary(:),'uint64')),'Reduced auxiliary bits changed');
 assert(strcmp(jsonencode(d),jsonencode(info)),'Reduced complete diagnostics changed');

 for j=1:n
  [a,b,d]=v14_foil_point(v,omega,points(:,j),R,h,foil,0,immersion(j),P,depth(j),velocities(:,j),true);
  assert(isequal(typecast(a(:),'uint64'),typecast(tau(:,j),'uint64')),'Point wrench bits changed');
  assert(isequal(typecast(b(:),'uint64'),typecast(aux(:,j),'uint64')),'Point auxiliary bits changed');
  assert(strcmp(jsonencode(d),jsonencode(details(j))),'Point diagnostics changed');cases=cases+1;
 end
end
% Repeated coefficient inputs at different span positions must still produce
% the original individual moments. Check attached flow, pressure-center off,
% span-only flow and disabled hydro against the original point entry.
repeated_comparisons=0;
for trial=1:4
 P=original;h=execution.side_hydro;h.CM0=.01;h.Cy=.4;
 h.use_pressure_center_table=trial~=2;
 v=[12;.5;.2];omega=[0;.2;0];points=[.3*ones(1,n);linspace(-.5,.5,n);.1*ones(1,n)];
 velocities=zeros(3,n);depth=.4*ones(n,1);weights=ones(n,1)/n;wet=sum(weights);imm=.6;immersion=(imm/wet)*weights;
 if trial==3,v=[0;.5;0];omega=zeros(3,1);end
 if trial==4,h.enable=false;end
 total=zeros(6,1);summary=zeros(3,1);averages=zeros(1,11);
 for j=1:n
  [a,b,row]=v14_foil_point(v,omega,points(:,j),R,h,foil,0,immersion(j),P,depth(j),velocities(:,j),true);
  total=total+a;summary(1:2)=summary(1:2)+b(1:2);summary(3)=summary(3)+weights(j)*b(3)/wet;
  if j==1,d=row;end
  averages=averages+weights(j)/wet*[row.V,row.Vxz,row.q,row.alpha_rad,row.CL,row.CD,row.KL,row.KD,row.speed_gate,row.depth_H_m,row.mu];
 end
 for k=1:numel(fields),d.(fields{k})=averages(k);end
 d.immersion=imm;d.lift_N=summary(1);d.alpha_rad=summary(3);
 [a,b,info]=v14_reduce_foil_points(v,omega,points,R,h,foil,0,immersion,P,depth,velocities,true,weights,wet,imm);
 assert(isequal(typecast(a(:),'uint64'),typecast(total(:),'uint64')),'Repeated coefficients changed point moments');
 assert(isequal(typecast(b(:),'uint64'),typecast(summary(:),'uint64')));
 assert(strcmp(jsonencode(d),jsonencode(info)));repeated_comparisons=repeated_comparisons+1;
end
report=struct('passed',true,'cases',cases,'table_configurations',8,'reductions_equal',true,'repeated_coefficient_moments_equal',true,'repeated_coefficient_cases',repeated_comparisons,'wrench_and_aux_bits_equal',true,'all_diagnostics_equal',true,'live_model_modified',false);
fid=fopen(fullfile(deploy,'results/reduce7_points_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
