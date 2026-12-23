function a=auv_force_context(state,command,P)
% 通用姿态、海流相对速度和构型；不计算任何外部受力。
if isfield(P,'evaluation') && isfield(P.evaluation,'context')
 a=P.evaluation.context;return;
end
p=state(4);t=state(5);y=state(6);
R=[cos(y)*cos(t),cos(y)*sin(t)*sin(p)-sin(y)*cos(p),cos(y)*sin(t)*cos(p)+sin(y)*sin(p);...
sin(y)*cos(t),sin(y)*sin(t)*sin(p)+cos(y)*cos(p),sin(y)*sin(t)*cos(p)-cos(y)*sin(p);...
-sin(t),cos(t)*sin(p),cos(t)*cos(p)];
q=deg2rad([command.fold_front_deg;command.fold_rear_deg]);
v=min(max([P.transition.fold_rate_f;P.transition.fold_rate_r],-P.transition.fold_rate_limit),P.transition.fold_rate_limit);
for k=1:2
 if (q(k)<=P.fold.delta_min && v(k)<0) || (q(k)>=P.fold.delta_max && v(k)>0),v(k)=0;end
end
P.transition.fold_rate_f=v(1);P.transition.fold_rate_r=v(2);
nu=state(7:12);nr=nu;nr(1:3)=nr(1:3)-R'*P.env.current_n(:);
a=struct('R',R,'nu',nu,'nu_r',nr,'geometry',auv_geometry(command,P),'normal',R(3,:)','fold_rates',v);
end
