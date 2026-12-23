function matrices=auv_6dof_matrices(state,command,P,time)
% V12六自由度惯性装配；外部载荷由auv_force_moment独立汇总。
if nargin<4,time=0;end
q=deg2rad([command.fold_front_deg;command.fold_rear_deg]);
v=min(max([P.transition.fold_rate_f;P.transition.fold_rate_r],-P.transition.fold_rate_limit),P.transition.fold_rate_limit);
for k=1:2
 if (q(k)<=P.fold.delta_min && v(k)<0) || (q(k)>=P.fold.delta_max && v(k)>0),v(k)=0;end
end
P.transition.fold_rate_f=v(1);P.transition.fold_rate_r=v(2);
geom=auv_geometry(command,P);
flood=auv_flood_system(state,command,P,time);
[MRB,rigid]=auv_rigid_body_matrix(geom,P,flood.water);
[MA,parts,wet,pose_radius]=auv_added_mass(state(1:6),geom,P);
p=state(4);t=state(5);y=state(6);
R=[cos(y)*cos(t),cos(y)*sin(t)*sin(p)-sin(y)*cos(p),cos(y)*sin(t)*cos(p)+sin(y)*sin(p);...
sin(y)*cos(t),sin(y)*sin(t)*sin(p)+cos(y)*cos(p),sin(y)*sin(t)*cos(p)-cos(y)*sin(p);...
-sin(t),cos(t)*sin(p),cos(t)*cos(p)];
current=R'*P.env.current_n(:);nu=state(7:12);nu_r=[nu(1:3)-current;nu(4:6)];
[CRB,CA]=auv_coriolis_matrices(nu,nu_r,rigid,MA);
cmd=struct('fold_f',deg2rad(command.fold_front_deg),'fold_r',deg2rad(command.fold_rear_deg),...
    'fold_rate_f',P.transition.fold_rate_f,'fold_rate_r',P.transition.fold_rate_r);
eta_dot=[R*nu(1:3);zeros(3,1)];
MA_dot=zeros(6);
if P.transition.MA_dot_enable
 if P.transition.MA_dot_auto_enable
  MA_dot=auv_added_mass_rate(state(1:6),eta_dot,nu(4:6),cmd,P,MA,deg2rad(P.geom.main_wing_installation_deg),geom,pose_radius);
 end
 MA_dot=MA_dot+P.transition.MA_dot;
end
[tau_joint,MRB_dot,h_joint]=auv_force_joint_reaction(nu,cmd,P,deg2rad(P.geom.main_wing_installation_deg));
matrices=struct('MRB',MRB,'MA',MA,'M',(MRB+MA+MRB'+MA')/2,...
 'CRB',CRB,'CA',CA,'MA_dot',MA_dot,'MRB_dot',MRB_dot,...
 'rigid',rigid,'nu_r',nu_r,'current_b',current,'joint_momentum',h_joint,...
 'tau_joint',tau_joint,'added_mass_parts',parts,'added_mass_wet',wet,...
 'geometry',geom,'command',command,'water_mass_matrix_rate',flood.water_mass_matrix_rate,...
 'water_mass_configuration_rate',flood.water_mass_configuration_rate,'flood',flood);
end
