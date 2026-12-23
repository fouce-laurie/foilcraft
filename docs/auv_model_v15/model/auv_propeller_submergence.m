function s=auv_propeller_submergence(position_n,axis_n,diameter,P,time)
% 双尾推共用的桨盘边界与Minsaas平均浸深损失查询；不产生独立力项。
% 所需参数：P.prop_loss.*经验式系数；P.transition.prop_immersion_enable损失开关。
% 所需参数：P.surface.enable边界总开关；P.wave.*、P.buoy.waterline_depth [m]。
% 输入：桨轴中心世界NED位置[m]、世界轴单位方向、桨直径[m]、绝对时间[s]。
% h沿世界竖直向下为正；h/R用于经验式，桨盘湿面积仅作诊断，不重复乘入推力。
% 来源：Smogeli (2006)式(2.75)、(2.77)，ITTC 7.5-02-03-01.5 (2008)式(1)~(5)。
% https://assor.folk.ntnu.no/PhD%20Thesis/Smogeli_PhD_Thesis.pdf
% https://ittc.info/media/4070/75-02-03-015.pdf
% 暂未建动态通气/恢复滞回、双桨干扰；倾斜桨盘与波浪按中心处水平面近似。
wave=auv_wave_environment(position_n,time,P);R=diameter/2;
h=position_n(3)-wave.surface_z_n;ratio=h/R;
axis_n=axis_n(:)/norm(axis_n);
vertical_radius=R*sqrt(max(0,1-axis_n(3)^2));
if vertical_radius<1e-12
    wet=double(h>=0);
else
    u=min(max(h/vertical_radius,-1),1);
    wet=(acos(-u)+u*sqrt(max(0,1-u*u)))/pi;
end
if ratio<P.prop_loss.zero_depth_ratio
    beta=0;
elseif ratio>=P.prop_loss.full_depth_ratio
    beta=1;
else
    % Saturate when the base of the fractional power reaches zero.
    base=max(0,1-P.prop_loss.depth_coefficient*ratio);
    beta=1-P.prop_loss.coefficient*base^P.prop_loss.exponent;
    beta=min(max(beta,0),1);
end
if ~P.surface.enable,wet=1;end
if ~P.surface.enable || ~P.transition.prop_immersion_enable,beta=1;end
s=struct('shaft_depth_m',h,'submergence_ratio',ratio,'disk_wet_fraction',wet,...
    'beta_T',beta,'beta_Q',beta^P.prop_loss.torque_exponent,...
    'surface_z_n',wave.surface_z_n,'vertical_radius_m',vertical_radius);
end
