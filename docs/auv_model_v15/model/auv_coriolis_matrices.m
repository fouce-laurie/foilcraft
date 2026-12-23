function [CRB,CA]=auv_coriolis_matrices(nu,nu_r,rigid,MA)
CRB=coriolis_rigid(nu,rigid.mass_total,rigid.center_of_gravity_b,rigid.inertia_about_origin);
CA=coriolis_added(nu_r,MA);
end
function C=coriolis_rigid(nu,m,rg,I_O)
% CORIOLIS_RIGID 计算带重心偏置的刚体科氏/向心矩阵。
% 矩阵采用质量中心偏置 rg 的六自由度刚体形式，保证平动和转动
% 速度耦合项不会因把参考点误当作重心而被遗漏。
v=nu(1:3); om=nu(4:6); C=[zeros(3),-m*skew3(v)-m*skew3(om)*skew3(rg);-m*skew3(v)+m*skew3(rg)*skew3(om),-skew3(I_O*om)];
end

function C=coriolis_added(nu,MA)
% 正附加质量矩阵 MA=-水动力导数；科氏项采用负动量反对称矩阵。
% a,b为附加流体线动量/角动量，支持调用者提供完整6x6耦合矩阵。
momentum=MA*nu(:); a=momentum(1:3); b=momentum(4:6);
C=[zeros(3),-skew3(a);-skew3(a),-skew3(b)];
end


function S=skew3(v),S=[0 -v(3) v(2);v(3) 0 -v(1);-v(2) v(1) 0];end
