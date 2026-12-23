function compare_v15_wing_configurations(study)
% Compare the same frozen conditions on the reference and candidate V15 wings.
repo=fileparts(fileparts(fileparts(mfilename('fullpath'))));
deploy=fullfile(repo,'sim_ws/native/auv_model_v14/stonefish_v14');
addpath(fullfile(repo,'docs/auv_model_v15'),fullfile(deploy,'compat'));
auv_v15_prepare_paths();
addpath(fullfile(repo,'sim_ws/src/v14_native_bridge/plant_v15'),fullfile(deploy,'compat/v15'),'-begin');
names={'baseline','span20','span20_camber15'};
poses=jsondecode(fileread(fullfile(study,'frozen_states.json')));
f=fopen(fullfile(study,'wing_loads.csv'),'w');cleanup=onCleanup(@()fclose(f));
fprintf(f,['configuration,condition,speed_mps,fold_deg,front_CL,back_CL,front_AR,back_AR,' ...
 'front_slope_per_rad,back_slope_per_rad,wing_up_N,wing_axial_drag_N,wing_pitch_Nm,' ...
 'wing_wet_fraction,combined_thrust_N,front_flap_deg,back_flap_deg\n']);
trimfile=fopen(fullfile(study,'steady_trim.csv'),'w');trimcleanup=onCleanup(@()fclose(trimfile));
fprintf(trimfile,'configuration,speed_mps,converged,rpm,front_flap_deg,back_flap_deg,required_thrust_N,wing_axial_drag_N,surge_residual,heave_residual,pitch_residual\n');
for k=1:numel(names)
 name=names{k};
 if k==1,P=auv_parameters();
 else,P=auv_parameters(jsondecode(fileread(fullfile(study,[name '.json']))));end
 for speed=[3.5,4.0,4.75,5.5]
  for incidence=[0,6,12]
   x=auv_flood_initialize([0;0;1;0;0;0;speed;zeros(5,1)],P);
   c=auv_command(struct('fold_front_deg',50,'fold_rear_deg',50,...
    'folding_prop_rpm',4000,'fixed_prop_rpm',4000,'main_flap_deg',incidence*ones(4,1)));
   record(name,sprintf('same_flap_%d',incidence),x,c,P,0);
  end
 end
 for n=1:numel(poses)
  row=poses(n);
  Q=P;Q.layout.prop_pair_lowered_enable=row.prop_pair_lowered;
  Q=auv_prop_pair_layout(Q);
  command=auv_command(row.command);
  record(name,row.name,row.state(:),command,Q,row.time);
  verify_kernel(name,row.state(:),command,Q,row.time);
 end
 % Identical level-flight target, dry cabin and matched 20 cm average wing depth.
 % Use all original V15 terms to trim surge, heave and pitch within actuator limits.
 P.layout.prop_pair_lowered_enable=true;P=auv_prop_pair_layout(P);
 for speed=5.0:.25:7.0
  c=auv_command(struct('fold_front_deg',50,'fold_rear_deg',50,...
    'piston_front_m',.04,'piston_rear_m',.04));
  geom=auv_geometry(c,P);
  pitch=atan2(geom.r_fw(3)-geom.r_rw(3),geom.r_fw(1)-geom.r_rw(1));
  R3=[-sin(pitch),0,cos(pitch)];
  x=auv_flood_initialize([0;0;.20-R3*(geom.r_fw+geom.r_rw)/2;0;pitch;0;speed;0;speed*tan(pitch);0;0;0],P);
  x(13:14)=[0;P.flood.capacity_m3];
  original=auv_rhs_numeric_parameters(P);
  packed=auv_rhs_pack_parameters(original);
  buoy=auv_rhs_geometric_environment(x,P);
  options=optimset('Display','off','MaxIter',275,'TolX',1e-6,'TolFun',1e-10);
  candidates=[3.6,7,10;3.95,9,12];
  best=inf;fit=[];
  for i=1:size(candidates,1)
   candidate=fminsearch(@(a) cost(a,c,x,P,packed,buoy),candidates(i,:),options);
   value=cost(candidate,c,x,P,packed,buoy);
   if value<best,best=value;fit=candidate;end
  end
  fit=min(max(fit,[0,-20,-20]),[4,20,20]);
  final=trim_command(c,fit);
  r=trim_residual(final,x,P,packed,buoy);
  wrench=auv_force_main_wings(x,final,P,0);
  [~,prop]=auv_force_propellers(x,final,P,0);
  fprintf(trimfile,'%s,%.6f,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.8g,%.8g,%.8g\n',...
    name,speed,max(abs(r))<.01,fit(1)*1000,fit(2:3),prop.folding.thrust_N+prop.fixed.thrust_N,-wrench(1),r);
 end
end

function verify_kernel(name,x,c,P,time)
reference=auv_dynamics_rhs(x,c,P,time);
numeric=auv_rhs_numeric_parameters(P);
actual=v15_native_mex(x,auv_rhs_pack_command(c,P.transition),...
 auv_rhs_pack_parameters(numeric),time,auv_rhs_geometric_environment(x,P));
error=norm(reference-actual,inf);
fprintf('%s t=%.3f: RHS max abs error %.4g\n',name,time,error);
assert(error<1e-7,'Candidate V15 kernel parity failed.');
end
 function record(name,condition,x,c,P,time)
  [tau,d]=auv_force_main_wings(x,c,P,time);
  [~,pr]=auv_force_propellers(x,c,P,time);
  front=d.wings.front_port;back=d.wings.rear_port;
  normal=[-sin(x(5));sin(x(4))*cos(x(5));cos(x(4))*cos(x(5))];
  fprintf(f,'%s,%s,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g,%.8g\n',...
   name,condition,x(7),c.fold_front_deg,front.CL_deep,back.CL_deep,front.aspect_ratio,back.aspect_ratio,...
   front.lift_slope_per_rad,back.lift_slope_per_rad,-normal'*tau(1:3),-tau(1),tau(5),...
   mean([front.wet_fraction,back.wet_fraction]),pr.folding.thrust_N+pr.fixed.thrust_N,c.main_flap_deg(1),c.main_flap_deg(3));
 end
end

function c=trim_command(c,a)
c.folding_prop_rpm=a(1)*1000;c.fixed_prop_rpm=c.folding_prop_rpm;
c.main_flap_deg=[a(2);a(2);a(3);a(3)];
end

function z=cost(a,c,x,P,packed,buoy)
limited=min(max(a,[0,-20,-20]),[4,20,20]);
r=trim_residual(trim_command(c,limited),x,P,packed,buoy);
z=sum(r.^2)+1e4*sum((a-limited).^2);
end

function r=trim_residual(c,x,P,packed,buoy)
v=auv_rhs_pack_command(c,P.transition);
d=v15_native_mex(x,v,packed,0,buoy);
r=[d(7),[-sin(x(5)),0,cos(x(5))]*d(7:9),5*d(11)];
end
