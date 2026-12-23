function validate_water_roundoff_regression()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
report=struct('passed',true,'max_state_error',0,'max_curve_error',0,'max_diagnostic_error',0,'max_dashboard_error',0,'max_side_error',0,'max_previous_path_state_error',0,'reference_s',0,'fast_s',0,'cases',0);
for scenario=1:10
 Q=P;u=c;y=x;dt=.02;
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
 end
 Q=auv_parameters(Q);[Q,e]=auv_prepare_step_parameters(Q);sideQ=Q;sideQ.execution=e;
 [ta,da]=auv_force_side_wings(y,u,sideQ,.1);[tb,db]=v14_side_wings(y,u,sideQ,.1);
 se=max(max(abs(ta-tb)),compare(da,db,'side'));report.max_side_error=max(report.max_side_error,se);assert(se<1e-7);
 xr=y;cr=u;Pr=Q;tm=0;tic;
 for k=1:8
  [xr,dr]=auv_step(xr,cr,dt,Pr,tm);tm=tm+dt;cr=dr.command;Pr.transition=dr.transition_next;
  states(:,k)=xr;curves(:,k)=[dr.total_wrench_b;dr.total_wrench_b+dr.inertial_wrench_b;dr.body_acceleration;dr.flood.water.mass_kg;dr.flood.pump_flows_m3_s;cr.fold_front_deg];
 end
 reference_time=toc;tic;[xf,df,s,Pf,tf]=v14_fast_batch(y,u,dt,Q,0,8);fast_time=toc;
 % Isolate batching from the already deployed single-sample native path.
 xp=y;cp=u;Pp=Q;tp=0;
 for k=1:8
  [xp,dp]=v14_fast_step(xp,cp,dt,Pp,tp,k==8);Pp.transition=dp.transition_next;cp=dp.command;tp=tp+dt;
  previous_error=max(abs(xp-s{k}.state));assert(previous_error<1e-12);
  report.max_previous_path_state_error=max(report.max_previous_path_state_error,previous_error);
 end
 state_error=0;curve_error=0;
 for k=1:8
  state_error=max(state_error,max(abs(s{k}.state-states(:,k))));
  curve=[s{k}.wrench;s{k}.model_wrench;s{k}.acceleration;s{k}.water_mass_kg;s{k}.pump_flows_m3_s;s{k}.fold_front_deg];
  curve_error=max(curve_error,max(abs(curve-curves(:,k))));
 end
 diagnostic_error=compare(dr,df,'diagnostics');dashboard_error=compare(v14_dashboard(xr,cr,Pr,dr,tm),v14_dashboard(xf,df.command,Pf,df,tf),'dashboard');
 disp(struct('case',scenario,'state',state_error,'curve',curve_error,'diagnostics',diagnostic_error,'dashboard',dashboard_error));
 % Water-shape matrix finite differences amplify last-bit RK4 differences.
 % Keep the state bound strict and allow 10 micro-units in recorded forces.
 assert(state_error<1e-8 && curve_error<1e-5 && diagnostic_error<1e-6 && dashboard_error<1e-6);
 assert(isequal(dr.command,df.command)||compare(dr.command,df.command,'command')<1e-10);
 report.max_state_error=max(report.max_state_error,state_error);report.max_curve_error=max(report.max_curve_error,curve_error);
 report.max_diagnostic_error=max(report.max_diagnostic_error,diagnostic_error);report.max_dashboard_error=max(report.max_dashboard_error,dashboard_error);
 report.reference_s=report.reference_s+reference_time;report.fast_s=report.fast_s+fast_time;report.cases=scenario;
 disp(struct('case',scenario,'state',state_error,'curve',curve_error,'diagnostics',diagnostic_error,'dashboard',dashboard_error,'side',se,'reference_s',reference_time,'fast_s',fast_time));
end
report.speedup=report.reference_s/report.fast_s;
fid=fopen(fullfile(deploy,'results/water_roundoff_regression.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
function err=compare(a,b,path)
err=0;
if isstruct(a)
 assert(isequal(sort(fieldnames(a)),sort(fieldnames(b))),['fields ' path]);names=fieldnames(a);
 for j=1:numel(names),n=names{j};err=max(err,compare(a.(n),b.(n),[path '.' n]));end
elseif isnumeric(a)||islogical(a)
 assert(isequal(size(a),size(b)),['shape ' path]);assert(isequal(isnan(a),isnan(b)),['NaN ' path]);assert(isequal(isinf(a),isinf(b)),['Inf ' path]);
 v=abs(double(a(:))-double(b(:)));v(~isfinite(v))=0;if ~isempty(v),err=max(v);end
 if err>1e-6,disp(struct('path',path,'error',err));end
elseif iscell(a)
 assert(isequal(size(a),size(b)),['cell shape ' path]);for j=1:numel(a),err=max(err,compare(a{j},b{j},[path '{' num2str(j) '}']));end
else,assert(isequal(a,b),['text ' path]);end
end
