function report=test_wing_strip_stress()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();rng(1440);errors=zeros(80,2);samples=cell(80,1);
for k=1:80
 Q=P;c=auv_command();x=zeros(12,1);x(4:6)=[.7;.7;1].*(rand(3,1)-.5);
 x(7:12)=[.5+2*rand;.2*randn;.2*randn;.4*randn;.4*randn;.4*randn];
 c.fold_front_deg=50*rand;c.fold_rear_deg=50*rand;c.foil_incidence_deg=12*(rand(4,1)-.5);
 c.side_wing_rotation_deg=10*(rand(2,1)-.5);c.main_flap_deg=8*(rand(4,1)-.5);
 Q.transition.fold_rate_f=.3*randn;Q.transition.fold_rate_r=.3*randn;
 a=auv_force_context(x,c,Q);x(3)=-a.normal'*a.geometry.r_fwl+.05*randn;
 if mod(k,3)==0,x(3)=3;end
 samples{k}=struct('x',x,'c',c,'Q',Q);
 R=Q;R.main_wings.integration.strip_enable=false;R.surface.foil_strip_enable=false;
 [f,~]=auv_force_main_wings(x,c,Q,.2);[ref,~]=auv_force_main_wings(x,c,R,.2);
 errors(k,1)=norm(f-ref)/max(1,norm(ref));
 f=auv_force_side_wings(x,c,Q,.2);ref=auv_force_side_wings(x,c,R,.2);
 errors(k,2)=norm(f-ref)/max(1,norm(ref));
end
report=struct('maximum_relative_wrench_error',max(errors),'median_relative_wrench_error',median(errors),'errors',errors);disp(rmfield(report,'errors'));
save(fullfile(root,'output','wing_strip_v14','stress.mat'),'report','samples');
assert(all(max(errors)<.025),'V14:StripStress','Large-gradient wing error exceeds 2.5 percent.');
end
