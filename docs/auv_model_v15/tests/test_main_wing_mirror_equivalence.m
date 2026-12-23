function report=test_main_wing_mirror_equivalence()
% Independent pre-fix quadrature, including asymmetric motion and oblique waves.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
reference=fullfile(root,'tests','reference','symmetry_before');addpath(reference);cleanup=onCleanup(@()rmpath(reference)); %#ok<NASGU>
P=auv_parameters();P.model.compiled_kernels_enable=false;rng(313);differences=zeros(120,2);
for k=1:120
 Q=P;c=auv_command();c.fold_front_deg=50*rand;c.fold_rear_deg=50*rand;c.main_flap_deg=4*(rand(4,1)-.5);c.foil_incidence_deg=8*(rand(4,1)-.5);
 x=zeros(12,1);x(3)=.3*randn;x(4:6)=[.4;.3;4].*(rand(3,1)-.5);x(7:12)=[1;.1;.3;.1;.05;.08].*randn(6,1);
 if mod(k,3)==0,Q.wave.height_m=.03;Q.wave.period_s=1.1;Q.wave.wavelength_m=.7;Q.wave.direction_n=[.6;.8;0];Q.wave.reference_position_n=[1;2;0];Q.main_wings.near.gain_Lw(:)=.3;Q.main_wings.near.gain_Dw(:)=.1;end
 Q=auv_parameters(Q);[a,~]=auv_force_main_wings(x,c,Q,.1*k);[b,~]=auv_main_wings_before_symmetry(x,c,Q,.1*k);
 differences(k,:)=[max(abs(a-b)),norm(a-b)/max(1,norm(b))];
end
assert(max(differences(:,1))<1e-6 && max(differences(:,2))<1e-7);
report=struct('passed',true,'cases',120,'max_absolute_error',max(differences(:,1)),'max_relative_error',max(differences(:,2)));disp(report);
save(fullfile(root,'output','lateral_onset_v14','quadrature_reference.mat'),'differences','report');
end
