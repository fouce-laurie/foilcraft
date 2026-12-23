function [tau,detail]=auv_force_pistons(state,command,P,time) %#ok<INUSD>
% 代表的力：前后浮力调节活塞的等效浮力及其力矩。
% 包含内容：两个活塞随行程变化的准静态向上调节力，以及各自安装点产生的力矩。
% 调用状态：已接入；艇身STL体积出水率达到阈值后本项归零，不读取mode或通气口。
% 前后浮力调节活塞机构：按有效行程缩减原准静态标定的最大力，不增加质量或冲击惯性。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% 所需参数：P.piston.stroke_max_m [m]、max_force_N [N]；front_position_b/rear_position_b [m]。
% 所需参数：P.piston.emerged_fraction_cutoff [-]；P.buoy.*用于原STL几何出水率。
% 输入：state位姿；command.piston_front_m/piston_rear_m [m]，行程不因出水重置。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。

p=state(4);t=state(5);normal=[-sin(t);cos(t)*sin(p);cos(t)*cos(p)];
strokes=[command.piston_front_m,command.piston_rear_m];
positions=[P.piston.front_position_b,P.piston.rear_position_b];
[~,b]=auv_force_buoyancy(state,command,P,time);
emerged=1-b.immersion;enabled=emerged<P.piston.emerged_fraction_cutoff;
names={'front','rear'};tau=zeros(6,1);detail=struct('source','V12/quasistatic_piston',...
    'hull_emerged_fraction',emerged,'cutoff_fraction',P.piston.emerged_fraction_cutoff);
for j=1:2
 stroke=min(max(strokes(j),0),P.piston.stroke_max_m);
 force=double(enabled)*P.piston.max_force_N*stroke/P.piston.stroke_max_m;
 F=-force*normal;r=positions(:,j);part=[F;cross(r,F)];tau=tau+part;
 detail.(names{j})=struct('enabled',enabled,'requested_stroke_m',strokes(j),...
 'stroke_m',stroke,'upward_force_N',force,'position_b',r,'force_n',[0;0;-force],...
 'force_b',F,'moment_b',part(4:6),'wrench_b',part);
end
end
