function report=validate_phase3_candidate(candidate,report_name)
% Compare every raw double and every snapshot field with the deployed binary.
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
reference=@v14_phase2_reference_step;fast=str2func(candidate);
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
report=struct('passed',true,'candidate',candidate,'cases',0,'samples',0,'identical_rejections',0,'bitwise_equal',true,'max_state_error',0,'max_curve_error',0,'reference_s',0,'candidate_s',0);
report.reference_sha256=binary_hash(which('v14_phase2_reference_step'));
report.candidate_sha256=binary_hash(which(candidate));
report.rhs_sha256=binary_hash(which('v14_native_rhs'));report.rhs_bitwise_equal=true;
for scenario=1:18
 Q=P;u=c;y=x;dt=.02;time=0;
 switch scenario
 case 1,y(3)=4;u.folding_prop_rpm=2000;u.fixed_prop_rpm=1500;u.pump_front=1;u.pump_rear=.5;
 case 2,y(3)=.05;y(4:6)=[.12;-.1;.2];y(13:14)=P.flood.capacity_m3*.5;y(7:12)=[1;.03;-.04;.05;.06;-.07];
 case 3,y(3)=2;u.fold_front_deg=30;u.fold_rear_deg=30;Q.transition.fold_rate_f=.03;Q.transition.fold_accel_f=.1;
 case 4,y(3)=.05;y(4:6)=[.6;-.3;.2];u.side_wing_rotation_deg=[2;-3];u.main_flap_deg=[2;-1;-3;1];u.rudder_deg=4;u.glide_rudder_deg=-3;
 case 5,y(3)=-2;y(13)=0;y(14)=P.flood.capacity_m3;Q.surface.foil_strip_enable=false;
 case 6,y(3)=.1;y(4)=1.4;y(5)=.7;y(13:14)=P.flood.capacity_m3*.5;Q.wave.height_m=.02;Q.wave.period_s=2;Q.wave.wavelength_m=6;
 case 7,y(3)=2;u.fold_front_deg=54.95;Q.transition.fold_rate_f=1;Q.transition.fold_accel_f=2;Q.transition.fold_rate_limit=1.01;
 case 8,y(3)=2;Q.transition.fold_trajectory_enable=true;Q.transition.fold_trajectory_duration=1;Q.transition.fold_trajectory_time=.45;Q.transition.fold_trajectory_coeff=[0 0 0 10 -15 6;0 0 0 10 -15 6]*.5;dt=.025;
 case 9,y(3)=.1;y(7)=-1.5;y(13:14)=P.flood.capacity_m3*.5;Q.hydro.midwing.enable=false;
 case 10,y(3)=4;y(7)=1.5;Q.surface.enable=false;Q.hydro.midwing.use_pressure_center_table=false;
 case 11,y(3)=.1;y(4)=.2;y(5)=pi/2;y(13:14)=P.flood.capacity_m3*.5;
 case 12,y(3)=.1;y(4)=-.2;y(5)=-pi/2;y(13:14)=P.flood.capacity_m3*.5;
 case 13,y(3)=.1;y(4)=.1;y(13)=P.flood.capacity_m3*1e-6;y(14)=P.flood.capacity_m3-y(13);
 case 14,y(3)=.1;y(4)=.1;y(13)=P.flood.capacity_m3*(1-1e-7);y(14)=P.flood.capacity_m3-y(13);
 case 15,y(3)=3;Q.fold.synchronized=false;u.fold_front_deg=23;u.fold_rear_deg=34;Q.transition.fold_rate_f=.1;Q.transition.fold_rate_r=-.07;Q.geom.main_wing_installation_deg=[2;3;-2;-3];Q.env.rho=1031;Q.mass.hull=Q.mass.hull+1;
 case 16,y(3)=3;y(7)=1.5;Q.surface.foil_empirical_enable=false;Q.main_wings.flap.input_mode='harmonic';Q.main_wings.flap.amplitude_deg=[1;2;3;4];Q.main_wings.flap.frequency_hz=ones(4,1);
 case 17
  path=fullfile(deploy,'results/phase3_before_session.json');
  if exist(path,'file'),s=jsondecode(fileread(path));y=s.state;u=auv_command(s.command);time=s.time;dt=s.dt;
  else,y(3)=3;y(5)=.004;y(7)=-.013;y(11)=.003;end
 case 18,y(3)=4;u.folding_prop_rpm=2000;u.fixed_prop_rpm=1500;u.pump_front=1;u.pump_rear=.5;
 end
 Q=auv_parameters(Q);params=auv_rhs_pack_parameters(auv_rhs_numeric_parameters(Q));assert(numel(params)==1728);
 T=auv_load_buoyancy_lookup(Q.buoy.lookup_path);
 settings=[Q.env.rho;Q.env.g;Q.buoy.waterline_depth;double(Q.geom.lateral_symmetry_enable);Q.buoy.lookup_boundary_blend_deg];
 t=Q.transition;motion=[Q.fold.delta_min;Q.fold.delta_max;t.fold_rate_limit;double(t.fold_trajectory_enable);t.fold_trajectory_time;t.fold_trajectory_duration;double(Q.fold.synchronized);t.fold_trajectory_coeff(:)];
 values=auv_rhs_pack_command(u,t);water=[Q.flood.capacity_m3;Q.flood.volume_tolerance_m3];
 environment=auv_rhs_geometric_environment(y,Q);
 [fr,wr,Mr]=v14_phase2_reference_rhs(y,values,params,time,environment);
 [ff,wf,Mf]=v14_native_rhs(y,values,params,time,environment);
 report.rhs_bitwise_equal=report.rhs_bitwise_equal && exact(fr,ff) && exact(wr,wf) && exact(Mr,Mf);
 xr=y;xf=y;vr=values;vf=values;mr=motion;mf=motion;
 before=0;after=0;equal=true;
 for batch=1:4
  args={params,time,dt,Q.model.maximum_rk4_step,T,settings};
  tic;
  try,[sr,tr,vr,mr,dr]=reference(xr,vr,args{:},mr,water,8);
  catch reference_error
   before=before+toc;rejected=false;
   try,[~,~,~,~,~]=fast(xf,vf,args{:},mf,water,8);
   catch candidate_error
    rejected=strcmp(regexprep(reference_error.message,'^\w+: ',''),regexprep(candidate_error.message,'^\w+: ',''));
   end
   assert(rejected,'Candidate must preserve reference rejection');report.identical_rejections=report.identical_rejections+1;break;
  end
  before=before+toc;
  tic;[sf,tf,vf,mf,df]=fast(xf,vf,args{:},mf,water,8);after=after+toc;
  equal=equal && exact(sr,sf) && exact(tr,tf) && exact(vr,vf) && exact(mr,mf) && exact(dr,df);
  report.max_state_error=max(report.max_state_error,max(abs(sr(:)-sf(:))));report.max_curve_error=max(report.max_curve_error,max(abs(tr(:)-tf(:))));
  report.samples=report.samples+8;
  xr=sr(:,end);xf=sf(:,end);for k=1:8,time=time+dt;end
 end
 report.bitwise_equal=report.bitwise_equal && equal;report.cases=scenario;
 report.reference_s=report.reference_s+before;report.candidate_s=report.candidate_s+after;
 disp(struct('case',scenario,'bitwise_equal',equal,'reference_s',before,'candidate_s',after,'speedup',before/after));
end
function value=binary_hash(path)
fid=fopen(path,'rb');assert(fid>=0);bytes=fread(fid,Inf,'*uint8');fclose(fid);value=hash('sha256',char(bytes'));
end
report.speedup=report.reference_s/report.candidate_s;report.passed=report.bitwise_equal && report.rhs_bitwise_equal;
fid=fopen(fullfile(deploy,'results',report_name),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
assert(report.passed,'Optimized binary must preserve every tested output bit');
end
function same=exact(a,b)
same=strcmp(class(a),class(b)) && isequal(size(a),size(b));if ~same,return;end
if isstruct(a)
 fields=fieldnames(a);same=isequal(fields,fieldnames(b));if ~same,return;end
 for j=1:numel(fields),n=fields{j};if ~exact(a.(n),b.(n)),same=false;return;end;end
elseif isa(a,'double')
 same=isequal(typecast(a(:),'uint64'),typecast(b(:),'uint64'));
else,same=isequaln(a,b);
end
end
