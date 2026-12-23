function report=test_wing_strip()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();rng(1401);
% Degenerate vertical water cuts: geometry and quadratic chord first moments.
for attitude=[0 pi/2;pi/2 0;0 -pi/2]'
 xx=zeros(12,1);xx(4:5)=attitude;R=P;R.main_wings.integration.strip_enable=false;
 for offset=[-.25,0,.25]
  [pts,aw,lw,g]=auv_main_wing_quadrature(P.geom.front.wing,eye(3),zeros(3,1),xx,P,0,offset);
  [ref,ra,rl,~]=auv_main_wing_quadrature(P.geom.front.wing,eye(3),zeros(3,1),xx,R,0,offset);
  assert(abs(sum(aw)-sum(ra))<1e-10 && abs(sum(lw)-sum(rl))<1e-10);
  assert(norm(pts'*aw-ref'*ra)<1e-10 && norm(pts'*lw-ref'*rl)<1e-10);
 end
end
max_geometry=0;errors=zeros(60,2);details=zeros(60,4);
for k=1:60
 x=zeros(12,1);x(4:6)=[.7;.5;1].*(rand(3,1)-.5);x(7:12)=[1.8;.08;.05;.03;-.02;.08];
 c.fold_front_deg=25*rand;c.fold_rear_deg=25*rand;
 c.foil_incidence_deg=8*(rand(4,1)-.5);c.main_flap_deg=8*(rand(4,1)-.5);
 Q=P;Q.transition.fold_rate_f=.05*(rand-.5);Q.transition.fold_rate_r=.05*(rand-.5);
 a=auv_force_context(x,c,Q);x(3)=-a.normal'*a.geometry.r_fwl+.07*(rand-.5);
 if mod(k,3)==0,x(3)=3;elseif mod(k,3)==1,x(3)=-3;end
 if mod(k,9)==0,Q.surface.enable=false;end
 if mod(k,10)==0,Q.main_wings.quarter_chord_offset_c=-.25*ones(4,1);end
 if mod(k,11)==0,Q.main_wings.quarter_chord_offset_c=zeros(4,1);end
 R=Q;R.main_wings.integration.strip_enable=false;R.surface.foil_strip_enable=false;
 [f,d]=auv_force_main_wings(x,c,Q,.17);[ref,rd]=auv_force_main_wings(x,c,R,.17);
 assert(all(isfinite(f)));
 names=fieldnames(d.wings);
 for j=1:4
  w=d.wings.(names{j});v=rd.wings.(names{j});
  e=abs(w.wet_fraction-v.wet_fraction)+abs(w.wet_load_fraction-v.wet_load_fraction);
  if w.wet_fraction>1e-10
   e=e+norm(w.wet_geometry.wet_centroid_local_m-v.wet_geometry.wet_centroid_local_m);
   e=e+norm(w.wet_geometry.load_centroid_local_m-v.wet_geometry.load_centroid_local_m);
  end
  max_geometry=max(max_geometry,e);
  assert(norm(w.wrench_b(4:6)-w.force_moment_b-w.intrinsic_moment_b)<1e-10);
 end
 errors(k,1)=norm(f-ref)/max(1,norm(ref));
 f=auv_force_side_wings(x,c,Q,.17);ref=auv_force_side_wings(x,c,R,.17);
 errors(k,2)=norm(f-ref)/max(1,norm(ref));
 details(k,:)=[norm(f-ref),norm(ref),x(3),k];
end
assert(all(max(errors)<[.005,.02]),'V14:StripForce','Wing load error exceeds acceptance bound.');
assert(max_geometry<1e-10,'V14:StripGeometry','Polygon moments differ: %.4g',max_geometry);
% Nonzero waves and non-quadratic chord profiles must keep the dense rule.
x=zeros(12,1);x(3)=.02;x(7)=2;c=auv_command();Q=P;
Q.wave.height_m=.01;Q.wave.period_s=2;Q.wave.wavelength_m=6;
Q.main_wings.near.gain_Lw=ones(4,1);Q.main_wings.near.gain_Dw=.1*ones(4,1);
R=Q;R.main_wings.integration.strip_enable=false;
[f,d]=auv_force_main_wings(x,c,Q,.2);[ref,~]=auv_force_main_wings(x,c,R,.2);assert(isequal(f,ref));
Q=P;Q.main_wings.quarter_chord_offset_c=.13*ones(4,1);R=Q;R.main_wings.integration.strip_enable=false;
[f,~]=auv_force_main_wings(x,c,Q,0);[ref,~]=auv_force_main_wings(x,c,R,0);assert(isequal(f,ref));
% Full wet: exact uniform-flow resultant, centroid and independent area override.
x(3)=3;c.main_flap_deg=[3;-2;4;-1];Q=P;R=P;
R.main_wings.integration.strip_enable=false;R.surface.foil_strip_enable=false;
[f,d]=auv_force_main_wings(x,c,Q,0);[ref,~]=auv_force_main_wings(x,c,R,0);assert(norm(f-ref)<1e-10);
q=d.wings.front_port.quadrature;assert(nnz(q.load_weights)>0 && nnz(q.load_weights)<=8);
Q.geom.front.wing.area_each_user_override=true;Q.geom.front.wing.area_each=1.4*P.geom.front.wing.area_each;
Q=auv_parameters(Q);[f,~]=auv_force_main_wings(x,c,Q,0);assert(all(isfinite(f)));
% Both sides of waterline stay continuous; all-dry load is zero.
x(3)=-3;assert(all(auv_force_main_wings(x,c,P,0)==0));assert(all(auv_force_side_wings(x,c,P,0)==0));
x(3)=-.1;x(4)=.18;x(5)=.04;[fa,~]=auv_force_main_wings(x,c,P,0);
x(3)=x(3)+1e-8;[fb,~]=auv_force_main_wings(x,c,P,0);assert(norm(fa-fb)<1e-3);
report=struct('passed',true,'geometry_max_error',max_geometry,'relative_wrench_error_max',max(errors),...
 'relative_wrench_error_median',median(errors),'errors',errors,'side_details',details);
disp(rmfield(report,{'errors','side_details'}));
out=fullfile(root,'output','wing_strip_v14');if ~exist(out,'dir'),mkdir(out);end
save(fullfile(out,'validation.mat'),'report');
end
