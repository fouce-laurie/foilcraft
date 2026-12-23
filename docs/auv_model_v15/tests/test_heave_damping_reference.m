function report=test_heave_damping_reference()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=10;
x(9)=-.3;[tau,d]=auv_force_hull_damping(x,c,P,0);
assert(d.immersion==1 && tau(3)>0);
assert(norm(tau(4:6)-cross(P.geom.hull.center_b,tau(1:3)),Inf)<1e-12);
assert(norm(d.heave_reference_b-P.geom.hull.center_b)==0);
% The other five rows of the original damping transform are preserved.
r=P.hydro.hull_damping_reference_b;S=[0 -r(3) r(2);r(3) 0 -r(1);-r(2) r(1) 0];T=[eye(3),-S;zeros(3),eye(3)];
x(7:12)=[1;.2;0;.04;.05;.06];local=T*x(7:12);
old=diag(P.hydro.hull_damping_fraction*(P.hydro.Dlin_diag+P.hydro.Dquad_diag.*abs(local)));
original=T'*old*T;[~,actual]=auv_force_hull_damping(x,c,P,0);
heave=P.geom.hull.center_b;row=[0 0 1 heave(2) -heave(1) 0];v=row*x(7:12);
c3=P.hydro.hull_damping_fraction*(P.hydro.Dlin_diag(3)+P.hydro.Dquad_diag(3)*abs(v));
expected=original-T(3,:)'*old(3,3)*T(3,:)+row'*c3*row;
assert(norm(actual.D-expected,Inf)<1e-11);
% Dissipation and matrix symmetry must hold for coupled velocities.
rng(145);for k=1:30
 x(7:12)=randn(6,1);[f,d]=auv_force_hull_damping(x,c,P,0);
 assert(x(7:12)'*f<=1e-10 && norm(d.D-d.D',Inf)<1e-10);
end
report=struct('passed',true,'heave_reference_b',heave,'old_reference_b',r);disp(report);
end
