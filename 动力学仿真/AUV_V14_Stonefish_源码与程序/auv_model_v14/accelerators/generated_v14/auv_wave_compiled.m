function wave=auv_wave_compiled(position_n,time,P)
% 波浪环境：查询给定位置/时刻的入射波面信号；本脚本不计算力与力矩。
% 所需参数：P.wave.height_m [m]、period_s [s]、wavelength_m [m]、direction_n [-]。
% 所需参数：P.wave.phase0_rad [rad]、reference_position_n [m]、reference_time_s [s]。
% 所需参数：P.buoy.waterline_depth [m]，为平静自由液面的NED z坐标。
% 输入：position_n为查询点世界NED坐标 [m]；time为绝对仿真时间 [s]。
% 输出：elevation_m为波面向上位移，surface_z_n为NED波面z坐标；不输出波浪轨道速度。
% H=0时不需要频率或波长，不查询水动力响应表，波浪激励幅值严格为零。
% H>0仅生成规定平面规则波的波面/相位；不代表已建立整艇波浪受力或波面裁剪耦合。
validateattributes(position_n,{'numeric'},{'numel',3,'real','finite'});
validateattributes(time,{'numeric'},{'scalar','real','finite'});
validateattributes(P.buoy.waterline_depth,{'numeric'},{'scalar','real','finite'});
H=P.wave.height_m;validateattributes(H,{'numeric'},{'scalar','real','finite','nonnegative'});
wave=struct('active',false,'height_m',H,'amplitude_m',H/2,'elevation_m',0,...
    'surface_z_n',P.buoy.waterline_depth,'phase_rad',NaN,...
    'absolute_omega_rad_s',NaN,'wavevector_n',zeros(3,1));
if H==0,return;end
assert(~isempty(P.wave.period_s) && ~isempty(P.wave.wavelength_m),...
    'V14:WaveParameters','V14 numeric kernel validation failed.');
validateattributes(P.wave.period_s,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(P.wave.wavelength_m,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(P.wave.direction_n,{'numeric'},{'numel',3,'real','finite'});
validateattributes(P.wave.phase0_rad,{'numeric'},{'scalar','real','finite'});
validateattributes(P.wave.reference_position_n,{'numeric'},{'numel',3,'real','finite'});
validateattributes(P.wave.reference_time_s,{'numeric'},{'scalar','real','finite'});
direction=P.wave.direction_n(:);
assert(direction(3)==0 && norm(direction(1:2))>0,...
    'V14:WaveDirection','V14 numeric kernel validation failed.');
direction=direction/norm(direction);omega=2*pi/P.wave.period_s;
k=2*pi/P.wave.wavelength_m*direction;
phase=omega*(time-P.wave.reference_time_s)...
    -dot(k,position_n(:)-P.wave.reference_position_n(:))+P.wave.phase0_rad;
wave.active=true;wave.phase_rad=phase;wave.absolute_omega_rad_s=omega;
wave.wavevector_n=k;wave.elevation_m=H/2*sin(phase);
wave.surface_z_n=P.buoy.waterline_depth-wave.elevation_m;
end
