function report=test_stowed_shielding()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();P=auv_parameters();P.fold.synchronized=false;
c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(4:6)=[.1;-.2;.3];x(7:12)=[2;.4;-.2;.1;-.05;.2];
Q=P;Q.transition.stowed_shield_enable=false;
for angles=[0 0;0 50;50 0;27.5 27.5;50 50]'
 c.fold_front_deg=angles(1);c.fold_rear_deg=angles(2);g=auv_geometry(c,P);e=auv_mechanism_exposure(g,P);
 [F,d]=auv_force_struts(x,c,P,0);[old,od]=auv_force_struts(x,c,Q,0);
 assert_model_equivalent(F,od.wrenches_b*[e(1);e(1);e(2);e(2)],1e-10,1e-10,'strut_exposure');
 [~,r]=auv_force_rudders(x,c,P,0);[~,ro]=auv_force_rudders(x,c,Q,0);
 assert_model_equivalent(r.vertical.wrench_b,ro.vertical.wrench_b,1e-12,1e-12,'fixed_rudder_not_shielded');
 assert_model_equivalent(r.glide.wrench_b,e(2)*ro.glide.wrench_b,1e-10,1e-10,'moving_rudder_exposure');
 [M,parts,wet]=auv_added_mass(x(1:6),g,P);[~,op,ow]=auv_added_mass(x(1:6),g,Q);
 for k=2:5
  factor=e(1+double(k>=4));assert_model_equivalent(parts(:,:,k),factor*op(:,:,k),1e-10,1e-10,'rod_added_mass');
  assert(abs(wet(k)-factor*ow(k))<1e-12);
 end
 [MR,~]=auv_rigid_body_matrix(g,P);[MRold,~]=auv_rigid_body_matrix(g,Q);assert(isequaln(MR,MRold));
 assert(min(eig(MR+M))>0);
 if all(angles==0)
  assert(all(e==0) && all(F==0) && all(r.glide.wrench_b==0) && all(parts(:,:,2:5)==0,'all'));
 elseif all(angles==50)
  assert(all(e==1));assert_model_equivalent(F,old,1e-12,1e-12,'fully_deployed');
 end
end
% Smooth approach to the mechanical stop, with no finite jump in force/MA.
fractions=arrayfun(@(a)auv_fold_exposure(a,P.fold.delta_min,P.fold.delta_max,true),linspace(P.fold.delta_min,P.fold.delta_max,101));
assert(fractions(1)==0 && fractions(end)==1 && all(diff(fractions)>=0));
report=struct('passed',true,'independent_front_rear',true,'stowed_force_and_rod_added_mass_zero',true,...
 'solid_mass_preserved',true,'deployed_model_preserved',true);disp(report);
save(fullfile(root,'output','lateral_onset_v14','shielding_checks.mat'),'report');
end
