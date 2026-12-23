function report=test_equivalent_kernels()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
ref=fullfile(root,'tests','reference','before_equivalent_v14');addpath(ref);clean=onCleanup(@()rmpath(ref));
assert(auv_compiled_kernels_ready('auv_geometry_v14_mex'));assert(auv_compiled_kernels_ready('auv_flood_geometry_v14_mex'));
P=auv_parameters();rng(1411);max_geom=0;max_matrix=0;max_center=0;max_inertia=0;max_level=0;exact_geom=true;
for k=1:360
 Q=P;c=auv_command();c.fold_front_deg=75*rand;c.fold_rear_deg=75*rand;
 c.foil_incidence_deg=24*(rand(4,1)-.5);Q.geom.main_wing_installation_deg=c.foil_incidence_deg;c.side_wing_rotation_deg=30*(rand(2,1)-.5);
 Q.transition.fold_rate_f=.5*randn;Q.transition.fold_rate_r=.5*randn;
 if mod(k,7)==0,Q.env.rho=990+100*rand;Q.geom.front.arm.L=P.geom.front.arm.L*(.9+.2*rand);Q.midwing.rotation.trim_deg=[2;-3];Q=auv_parameters(Q);end
 if mod(k,8)==0,c.foil_incidence_deg=c.foil_incidence_deg';c.side_wing_rotation_deg=c.side_wing_rotation_deg';end
 actual=auv_geometry(c,Q);expected=auv_geometry_before_equivalent(c,Q);names=fieldnames(expected);
 assert(isequal(fieldnames(actual),names));exact_geom=exact_geom && isequaln(actual,expected);
 for j=1:numel(names),name=names{j};max_geom=max(max_geom,max(abs(double(actual.(name))-double(expected.(name))),[],'all'));end
 x=zeros(12,1);x(4:6)=pi*(2*rand(3,1)-1);x(7:12)=[1;.1;.2;.03;-.05;.1];
 fraction=rand;
 switch mod(k,12)
  case 0,fraction=0;
  case 1,fraction=1;
  case 2,fraction=1e-8;
  case 3,fraction=1-1e-8;
  case 4,x(4:5)=0;
  case 5,x(4:5)=[1e-8;1e-8];
  case 6,x(4:5)=[pi/2;0];
  case 7,x(4:5)=[0;pi/2];
 end
 Q.flood.preserve_dry_cg=mod(k,2)==0;volume=fraction*Q.flood.capacity_m3;
 a=auv_flood_mass_properties(x,Q,volume,[],c);b=auv_flood_mass_properties_before_equivalent(x,Q,volume,[],c);
 max_matrix=max(max_matrix,norm(a.M-b.M,'fro')/max(1,norm(b.M,'fro')));
 max_center=max(max_center,norm(a.geometric_center_b-b.geometric_center_b));
 max_inertia=max(max_inertia,max(abs(a.inertia_O-b.inertia_O),[],'all'));
 max_level=max(max_level,abs(a.surface_level_b-b.surface_level_b));
 assert(a.mass_kg==b.mass_kg && a.volume_m3==b.volume_m3);
 assert(norm(a.M-a.M','fro')<1e-12 && min(eig(a.M))>-1e-10);
end
assert(max_geom<1e-12 && max_matrix<2e-12 && max_center<1e-9 && max_inertia<1e-9 && max_level<1e-12,'V14:EquivalentKernel','Equivalent geometry/water mismatch');
% Changes to all kernel inputs must be reflected without clearing persistent caches.
for k=1:6
 Q=P;Q.flood.geometry.center_b=Q.flood.geometry.center_b+[.01*k;-.003*k;.002*k];
 Q.flood.geometry.dimensions_m(1)=Q.flood.geometry.dimensions_m(1)*(1+.02*k);
 Q.env.rho=1000+10*k;Q=auv_parameters(Q);x=zeros(12,1);x(4:5)=[.13;-.07];c=auv_command();
 a=auv_flood_mass_properties(x,Q,.4*Q.flood.capacity_m3,[],c);b=auv_flood_mass_properties_before_equivalent(x,Q,.4*Q.flood.capacity_m3,[],c);
 assert(norm(a.M-b.M,'fro')<1e-9);
end
report=struct('passed',true,'cases',360,'geometry_exact',exact_geom,'geometry_max_abs',max_geom,...
 'mass_matrix_max_relative',max_matrix,'geometric_center_max_m',max_center,'inertia_max_abs',max_inertia,'level_max_m',max_level);
disp(report);save(fullfile(root,'output','equivalent_optimization_v14','kernel_validation.mat'),'report');
end
