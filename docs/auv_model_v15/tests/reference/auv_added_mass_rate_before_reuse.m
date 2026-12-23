function rate=auv_added_mass_rate_before_reuse(eta,eta_dot,omega,cmd,P,base,incidence,base_geom)
% 沿同一构型模型求全导数：包括位置、姿态及两个独立折叠角。
% 机构限位附近采用沿时间正向的二阶单边差分，避免裁剪后的半导数。
rate=zeros(6,6);
if norm(eta_dot(1:3))==0 && norm(omega)==0 && cmd.fold_rate_f==0 && cmd.fold_rate_r==0,return;end
h=max(P.transition.MA_dot_fd_step,1e-7);
angles=[cmd.fold_f;cmd.fold_r];rates=[cmd.fold_rate_f;cmd.fold_rate_r];
forward=angles+h*rates;backward=angles-h*rates;
if all(rates==0)
    % Fixed body geometry needs no reconstruction for pose-only differences.
    gp=base_geom;
else
    gp=geometry_state(clip(forward(1),P.fold.delta_min,P.fold.delta_max),...
    clip(forward(2),P.fold.delta_min,P.fold.delta_max),0,0,P,base_geom);
gp=orient_main_wings(gp,incidence);
end
plus=auv_added_mass_before_reuse(pose_offset(eta,eta_dot,omega,h),gp,P);
at_limit=any(forward<P.fold.delta_min | forward>P.fold.delta_max | ...
    backward<P.fold.delta_min | backward>P.fold.delta_max);
if at_limit
    future=angles+2*h*rates;
    g2=geometry_state(clip(future(1),P.fold.delta_min,P.fold.delta_max),...
        clip(future(2),P.fold.delta_min,P.fold.delta_max),0,0,P,base_geom);
    g2=orient_main_wings(g2,incidence);
    twice=auv_added_mass_before_reuse(pose_offset(eta,eta_dot,omega,2*h),g2,P);
    rate=(-3*base+4*plus-twice)/(2*h);
else
    if all(rates==0),gm=base_geom;else
        gm=geometry_state(backward(1),backward(2),0,0,P,base_geom);gm=orient_main_wings(gm,incidence);
    end
    minus=auv_added_mass_before_reuse(pose_offset(eta,eta_dot,omega,-h),gm,P);
    rate=(plus-minus)/(2*h);
end
rate=(rate+rate')/2;
end

function future=pose_offset(eta,eta_dot,omega,time)
% Differentiate physical orientation R*exp(time*S(omega)), not singular Euler rates.
future=eta;future(1:3)=eta(1:3)+time*eta_dot(1:3);
speed=norm(omega);if speed==0 || time==0,return;end
[R,~]=rotm321_and_euler_rate(eta(4),eta(5),eta(6),1e-6);
S=skew3(omega/speed);angle=speed*time;
R=R*(eye(3)+sin(angle)*S+(1-cos(angle))*(S*S));
horizontal=hypot(R(1,1),R(2,1));theta=atan2(-R(3,1),horizontal);
if horizontal>1e-10
    future(4:6)=[atan2(R(3,2),R(3,3));theta;atan2(R(2,1),R(1,1))];
else
    theta=sign(-R(3,1))*pi/2;yaw=eta(6);roll=atan2(R(1,2),R(2,2));
    if theta>0,roll=roll+yaw;else,roll=-roll-yaw;end
    future(4:6)=[roll;theta;yaw];
end
end

function [R,T]=rotm321_and_euler_rate(phi,theta,psi,cth_min)
% ROTM321_AND_EULER_RATE 返回 3-2-1 姿态变换矩阵和欧拉角速率矩阵。
% 对 cos(theta) 设置下限，避免俯仰角接近 ±90 度时数值发散。
cph=cos(phi); sph=sin(phi); cth=cos(theta); sth=sin(theta); cps=cos(psi); sps=sin(psi);
R=[cps*cth,cps*sth*sph-sps*cph,cps*sth*cph+sps*sph;sps*cth,sps*sth*sph+cps*cph,sps*sth*cph-cps*sph;-sth,cth*sph,cth*cph];
cth_safe=sign_nonzero(cth)*max(abs(cth),cth_min); T=[1,sph*sth/cth_safe,cph*sth/cth_safe;0,cph,-sph;0,sph/cth_safe,cph/cth_safe];
end


function g=geometry_state(df,dr,vf,vr,P,base_geom)
c=auv_command();c.fold_front_deg=rad2deg(df);c.fold_rear_deg=rad2deg(dr);
P.transition.fold_rate_f=vf;P.transition.fold_rate_r=vr;g=auv_geometry(c,P);
% 折叠差分只扰动收放角；保持当前侧翼准静态控制构型，避免被默认零指令覆盖。
g.R_mid_port=base_geom.R_mid_port;g.R_mid_starboard=base_geom.R_mid_starboard;
end
function g=orient_main_wings(g,a)
g.R_wfl=g.R_wf*Ry(a(1));g.R_wfr=g.R_wf*Ry(a(2));
g.R_wrl=g.R_wr*Ry(a(3));g.R_wrr=g.R_wr*Ry(a(4));
g.R_wf=g.R_wf*Ry(mean(a(1:2)));g.R_wr=g.R_wr*Ry(mean(a(3:4)));
end
function R=Ry(a),c=cos(a);s=sin(a);R=[c 0 s;0 1 0;-s 0 c];end
function S=skew3(v),S=[0 -v(3) v(2);v(3) 0 -v(1);-v(2) v(1) 0];end

function y=clip(x,a,b),y=min(max(x,a),b);end
function y=sign_nonzero(x),if x<0,y=-1;else,y=1;end;end
