function geom=auv_geometry(command,P)
% 构型只依赖角度、机构速率和安装参数，与时间/速度/舱水量无关。
if isfield(P,'evaluation') && isfield(P.evaluation,'command')
 c=P.evaluation.command;context=P.evaluation.context;
 if command.fold_front_deg==c.fold_front_deg && command.fold_rear_deg==c.fold_rear_deg && ...
  isequal(command.side_wing_rotation_deg,c.side_wing_rotation_deg) && ...
  P.transition.fold_rate_f==context.fold_rates(1) && P.transition.fold_rate_r==context.fold_rates(2)
  geom=context.geometry;return;
 end
end
% Stationary configurations already have an exact MATLAB cache; compile only
% moving mechanisms, where rebuilding the geometry is the measured hot path.
use_mex=(P.transition.fold_rate_f~=0 || P.transition.fold_rate_r~=0) && ...
 P.model.exact_acceleration_enable && P.model.geometry_acceleration_enable && ...
 auv_compiled_kernels_ready('auv_geometry_v14_mex');
persistent keys values cursor
if isfield(P,'execution')
 % 静态参数已在本步入口完整比较；每次仍精确比较全部动态构型输入。
 key={use_mex,P.execution.id,[command.fold_front_deg,command.fold_rear_deg,...
  P.geom.main_wing_installation_deg(:)',command.side_wing_rotation_deg(:)',...
  P.transition.fold_rate_f,P.transition.fold_rate_r]};
else
key={use_mex,command.fold_front_deg,command.fold_rear_deg,P.geom.main_wing_installation_deg,...
 command.side_wing_rotation_deg,P.geom,P.midwing,P.fixed_prop.offset_from_folding_b,...
 P.rudder.position_b,P.transition.fold_rate_f,P.transition.fold_rate_r};
end
if isempty(cursor),keys=cell(4,1);values=cell(4,1);cursor=0;end
for cache_index=1:4
 if isequaln(key,keys{cache_index}),geom=values{cache_index};return;end
end
if use_mex
 if isfield(P,'execution') && isfield(P.execution,'geometry_parameters')
  K=P.execution.geometry_parameters;
 else,K=auv_geometry_numeric_parameters(P);end
 K.transition.fold_rate_f=P.transition.fold_rate_f;K.transition.fold_rate_r=P.transition.fold_rate_r;
 cmd=struct('fold_front_deg',command.fold_front_deg,'fold_rear_deg',command.fold_rear_deg,...
  'foil_incidence_deg',P.geom.main_wing_installation_deg(:),'side_wing_rotation_deg',command.side_wing_rotation_deg(:));
 geom=auv_geometry_v14_mex(cmd,K);
 cursor=mod(cursor,4)+1;keys{cursor}=key;values{cursor}=geom;return;
end
df=deg2rad(command.fold_front_deg);dr=deg2rad(command.fold_rear_deg);
dfdot=P.transition.fold_rate_f;drdot=P.transition.fold_rate_r;
af=df+P.geom.front.arm.zero_angle; ar=dr+P.geom.rear.arm.zero_angle;
Rf=Ry(-af); Rr=Ry(ar)*diag([-1 1 -1]);
dRf=dRy(-af)*(-dfdot);
dRr=dRy(ar)*drdot*diag([-1 1 -1]);
if P.geom.front.wing.chord_follows_arm, Rwf=Rf; else, Rwf=eye(3); end
if P.geom.rear.wing.chord_follows_arm, Rwr=Ry(dr); else, Rwr=eye(3); end
geom.R_f_arm=Rf; geom.R_r_arm=Rr; geom.R_wf=Rwf; geom.R_wr=Rwr; geom.R_prop=eye(3);
geom.front_hinge_b=P.geom.front.hinge_b;
geom.rear_hinge_b=P.geom.rear.hinge_b;
geom.r_fa=P.geom.front.hinge_b+Rf*[P.geom.front.arm.L/2;0;0];
geom.rdot_fa=dRf*[P.geom.front.arm.L/2;0;0];
front_local=[P.geom.front.arm.L+P.geom.front.wing.offset_tip_local(1);0;P.geom.front.wing.offset_tip_local(3)];
front_tip=P.geom.front.hinge_b+Rf*front_local+P.geom.front.wing.offset_tip_b;
geom.r_fwl=front_tip+Rf*[0;-P.geom.front.wing.half_span;0];
geom.r_fwr=front_tip+Rf*[0; P.geom.front.wing.half_span;0];
geom.rdot_fwl=dRf*(front_local+[0;-P.geom.front.wing.half_span;0]);
geom.rdot_fwr=dRf*(front_local+[0; P.geom.front.wing.half_span;0]);
geom.r_fw=0.5*(geom.r_fwl+geom.r_fwr);
geom.R_wfl=Rwf; geom.R_wfr=Rwf;
geom.r_ra=P.geom.rear.hinge_b+Rr*[P.geom.rear.arm.L/2;0;0];
geom.rdot_ra=dRr*[P.geom.rear.arm.L/2;0;0];
rear_local=[P.geom.rear.arm.L+P.geom.rear.wing.offset_tip_local(1);0;P.geom.rear.wing.offset_tip_local(3)];
rear_tip=P.geom.rear.hinge_b+Rr*rear_local+P.geom.rear.wing.offset_tip_b;
geom.r_rwl=rear_tip+Rr*[0;-P.geom.rear.wing.half_span;0];
geom.r_rwr=rear_tip+Rr*[0; P.geom.rear.wing.half_span;0];
geom.rdot_rwl=dRr*(rear_local+[0;-P.geom.rear.wing.half_span;0]);
geom.rdot_rwr=dRr*(rear_local+[0; P.geom.rear.wing.half_span;0]);
geom.r_rw=0.5*(geom.r_rwl+geom.r_rwr);
geom.R_wrl=Rwr; geom.R_wrr=Rwr;
prop_local=[P.geom.rear.arm.L+P.geom.prop.offset_rear_tip_local(1);0;P.geom.prop.offset_rear_tip_local(3)];
geom.r_prop=P.geom.rear.hinge_b+Rr*prop_local+P.geom.prop.offset_rear_tip_b;
geom.rdot_prop=dRr*prop_local;
geom.r_rudder=P.rudder.position_b; geom.rdot_rudder=zeros(3,1);
geom.r_mid_port=P.midwing.position_port_b; geom.r_mid_starboard=P.midwing.position_starboard_b;
geom.mid_port_root_b=P.midwing.root_port_b; geom.mid_starboard_root_b=P.midwing.root_starboard_b;
requested=P.midwing.rotation.trim_deg(:)+command.side_wing_rotation_deg(:);
applied=zeros(2,1);
if P.midwing.rotation.enable
    applied=min(max(requested,P.midwing.rotation.min_deg(:)),P.midwing.rotation.max_deg(:));
end
geom.side_wing_rotation_deg=applied;
geom.side_wing_rotation_requested_deg=requested;
geom.side_wing_rotation_limited=P.midwing.rotation.enable & (applied~=requested);
% 原安装角仅在几何中叠加一次；绕现有参考点的局部展向轴转动，位置保持不变。
geom.R_mid_port=Rx(-P.midwing.mount_angle)*Ry(P.midwing.fixed_incidence_port+deg2rad(applied(1)));
geom.R_mid_starboard=Rx(P.midwing.mount_angle)*Ry(P.midwing.fixed_incidence_starboard+deg2rad(applied(2)));
geom.front_secondary_hinge_b=P.geom.front.secondary_hinge_b;
geom.rear_secondary_hinge_b=P.geom.rear.secondary_hinge_b;
geom.front_rod_tip_b=P.geom.front.hinge_b+Rf*[P.geom.front.arm.L;0;0];
geom.rear_rod_tip_b=P.geom.rear.hinge_b+Rr*[P.geom.rear.arm.L;0;0];
geom.front_secondary_tip_b=P.geom.front.secondary_hinge_b+Rf*[P.geom.front.arm.L;0;0];
geom.rear_secondary_tip_b=P.geom.rear.secondary_hinge_b+Rr*[P.geom.rear.arm.L;0;0];
% 上下双尾推随原后机构同步平移，暂按平行纵向安装；上尾推保持在下尾推上方。
geom.fixed_prop_mount_b=geom.r_prop;
geom.r_fixed_prop=geom.r_prop+P.fixed_prop.offset_from_folding_b(:);
geom.R_fixed_prop=geom.R_prop; geom.rdot_fixed_prop=geom.rdot_prop;
geom=orient_main_wings(geom,deg2rad(P.geom.main_wing_installation_deg));
cursor=mod(cursor,4)+1;keys{cursor}=key;values{cursor}=geom;
end

function geom=orient_main_wings(geom,a)
geom.R_wfl=geom.R_wf*Ry(a(1));geom.R_wfr=geom.R_wf*Ry(a(2));
geom.R_wrl=geom.R_wr*Ry(a(3));geom.R_wrr=geom.R_wr*Ry(a(4));
geom.R_wf=geom.R_wf*Ry(mean(a(1:2)));geom.R_wr=geom.R_wr*Ry(mean(a(3:4)));
end

function R=Rx(a),c=cos(a);s=sin(a);R=[1 0 0;0 c -s;0 s c];end
function R=Ry(a),c=cos(a);s=sin(a);R=[c 0 s;0 1 0;-s 0 c];end
function R=dRy(a),c=cos(a);s=sin(a);R=[-s 0 c;0 0 0;-c 0 -s];end
