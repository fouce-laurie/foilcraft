function P=auv_parameters(overrides)
% V15唯一参数汇总入口：几何、环境、惯性、各机构受力和数值设置。
% 通用约定：世界系为NED（北/东/下），艇体系为前/右/下；后缀_b为艇体系向量。
% 位置均相对于固定原点O；安装点/几何中心/质量重心/浮心是不同物理量。
% 未单列单位的系数和倍率均无量纲；true/false表示开/关，user_override=true保留手动值。
% 接口：P=auv_parameters()取默认值；P=auv_parameters(overrides)覆盖已有字段后同步派生量。
%% 1. 几何与安装位置（m，角度rad）
P.geom.hull.L = 3.50600016; % 艇体包络总长 [m]；用于几何显示和艇体附加质量近似。
P.geom.hull.W = 0.474511696; % 艇体包络总宽 [m]；用于附加质量及默认空气迎流面积。
P.geom.hull.H = 0.38953608400000006; % 艇体包络总高 [m]；用于附加质量及默认空气迎流面积。
P.geom.main_wing_installation_deg = [4;4;4;4]; % 四片主翼固定安装角 [deg]；顺序[左前;右前;左后;右后]，0°弦线平行艇体X轴，正角前缘抬起；仅在此设置，不接受操纵指令。
P.geom.lateral_symmetry_enable = true; % 左右几何对称处理开关 [-]；true使显示几何镜像并对浮力网格积分作对称处理，横滚时浮心仍可横移。
P.geom.hull.center_b = [-0.3369999199999998;0;-0.034718772164999995]; % 艇体几何包络中心的艇体系坐标 [x;y;z] [m]；用于附加质量，不是质量重心。
P.geom.front.hinge_b = [0.2156405880000003;0;0.14334758183500002]; % 前收放机构主连杆铰点的艇体系坐标 [m]。
P.geom.front.secondary_hinge_b = [0.2543205880000001;0;0.097477481835]; % 前收放机构副连杆铰点的艇体系坐标 [m]；与主连杆分别计算附加质量和阻力。
P.geom.front.arm.L = 1.0000000272477247; % 前机构单根连杆长度 [m]；由铰点沿连杆局部x方向量取。
P.geom.front.arm.W = 0.008; % 前机构连杆矩形截面局部y向宽度 [m]；用于附加质量和分布阻力。
P.geom.front.arm.H = 0.06; % 前机构连杆矩形截面局部z向高度 [m]；用于附加质量和分布阻力。
P.geom.front.arm.zero_angle = -0.003801909055523898; % 前连杆零指令构型的几何角偏置 [rad]；与实际收放角相加后生成姿态。
P.geom.front.wing.span = 0.7416685519999999; % 前左右两片主水翼合计的有效展长 [m]；单片展长为本值/2，不是外缘总跨度。
P.geom.front.wing.chord = 0.14; % 前主水翼弦长 [m]；2026-11-16按用户要求与后翼尺寸互换，用于单片面积、显示缩放和附加质量。
P.geom.front.wing.area_each = .5*P.geom.front.wing.span*P.geom.front.wing.chord; % 前主水翼单片有效面积 [m^2]；默认=span*chord/2，供新受力逻辑使用。
P.geom.front.wing.area_each_user_override = false; % 前翼单片面积覆盖开关 [-]；true保留手动area_each，false按展长和弦长自动重算。
P.geom.front.wing.thickness = 0.015783911; % 前主水翼几何包络厚度 [m]；与后翼尺寸互换，用于湿几何、显示和附加质量。
P.geom.front.wing.half_span = 0.20624929496703048; % 前机构左右翼片参考点距机构中线的横向安装偏距 [m]；用于定位，独立于wing.span/2。
P.geom.front.wing.offset_tip_b = [0.05748269924507321;0;0.028579702982772726]; % 前连杆末端至双翼中间参考点的固定艇体系偏移 [m]；不随连杆姿态旋转。
P.geom.front.wing.offset_tip_local = [0;0;0]; % 前连杆末端至双翼参考点的连杆局部偏移 [m]；随连杆旋转，当前定位公式使用x/z分量。
P.geom.front.wing.reference_center_b = [1.2731160872450737;0.000211043540187153;0.16812538481777273]; % 原始CAD中前双翼中间参考点的艇体系坐标 [m]；用于CAD显示对齐，不是受力结果。
P.geom.front.wing.cad_original_chord = 0.06566145821139249; % 原始CAD前主翼弦长 [m]；作为新弦长显示缩放的基准。
P.geom.front.wing.chord_follows_arm = false; % 前主翼基准弦向是否随连杆转动 [-]；false保持艇体基准弦向，再叠加翼片角。
P.geom.rear.hinge_b = [-1.0842563119999997;0;0.143347481835]; % 后收放机构主连杆铰点的艇体系坐标 [m]。
P.geom.rear.secondary_hinge_b = [-1.1229363119999998;0;0.097477481835]; % 后收放机构副连杆铰点的艇体系坐标 [m]；与主连杆分别计算附加质量和阻力。
P.geom.rear.arm.L = 1.0000000268675395; % 后机构单根连杆长度 [m]；由铰点沿连杆局部x方向量取。
P.geom.rear.arm.W = 0.008; % 后机构连杆矩形截面局部y向宽度 [m]；用于附加质量和分布阻力。
P.geom.rear.arm.H = 0.06; % 后机构连杆矩形截面局部z向高度 [m]；用于附加质量和分布阻力。
P.geom.rear.arm.zero_angle = -0.00380180905624931; % 后连杆零指令构型的几何角偏置 [rad]；与实际收放角相加后生成姿态。
P.geom.rear.wing.span = 0.7416685519999999; % 后左右两片主水翼合计的有效展长 [m]；单片展长为本值/2，不是外缘总跨度。
P.geom.rear.wing.chord = 0.2; % 后主水翼弦长 [m]；2026-11-16按用户要求与前翼尺寸互换，用于单片面积、显示缩放和附加质量。
P.geom.rear.wing.area_each = .5*P.geom.rear.wing.span*P.geom.rear.wing.chord; % 后主水翼单片有效面积 [m^2]；默认=span*chord/2，供新受力逻辑使用。
P.geom.rear.wing.area_each_user_override = false; % 后翼单片面积覆盖开关 [-]；true保留手动area_each，false按展长和弦长自动重算。
P.geom.rear.wing.thickness = 0.015783914000000003; % 后主水翼几何包络厚度 [m]；与前翼尺寸互换，用于湿几何、显示和附加质量。
P.geom.rear.wing.half_span = 0.2062493312988591; % 后机构左右翼片参考点距机构中线的横向安装偏距 [m]；用于定位，独立于wing.span/2。
P.geom.rear.wing.offset_tip_b = [0.06336523238776953;0;0.0025797049297391263]; % 后连杆末端至双翼中间参考点的固定艇体系偏移 [m]；不随连杆姿态旋转。
P.geom.rear.wing.offset_tip_local = [0;0;0]; % 后连杆末端至双翼参考点的连杆局部偏移 [m]；随连杆旋转，当前定位公式使用x/z分量。
P.geom.rear.wing.reference_center_b = [-2.02088387961223;0.00021104345939318425;0.14212538676473913]; % 原始CAD中后双翼中间参考点的艇体系坐标 [m]；用于CAD显示对齐，不是受力结果。
P.geom.rear.wing.cad_original_chord = 0.06566163288702018; % 原始CAD后主翼弦长 [m]；作为新弦长显示缩放的基准。
P.geom.rear.wing.chord_follows_arm = false; % 后主翼基准弦向是否随连杆转动 [-]；false保持艇体基准弦向，再叠加翼片角。
P.geom.prop.offset_rear_tip_b = [-0.24803895449999996;0;7.69400000000012e-05]; % 收放尾推参考点相对后连杆末端的固定艇体系偏移 [m]；改变作用点，不改变推力轴。
P.geom.prop.offset_rear_tip_local = [0;0;0]; % 收放尾推参考点相对后连杆末端的连杆局部偏移 [m]；随机构转动，当前定位使用x/z分量。
P.geom.prop.length = 0.323969029; % 收放尾推舱体包络长度 [m]；用于显示、附加质量和横流阻力面积。
P.geom.prop.housing_diameter = 0.108; % 收放尾推舱体外径 [m]；用于附加质量、轴向/横流阻力面积和显示。
P.geom.prop.diameter = 0.12; % 收放推进器桨盘等效直径D [m]；用于rho*D^4和rho*D^5推力/反扭矩计算。
P.geom.midwing.span = 0.41568312652896955; % 每片中部固定侧翼的有效展长 [m]；此处为单侧值。
P.geom.midwing.chord = 0.10034995383532616; % 中部固定侧翼弦长 [m]；用于面积、湿面积积分和附加质量。
P.geom.midwing.thickness = 0.01782504764726643; % 中部固定侧翼几何厚度 [m]；用于湿面积过渡和附加质量。
P.midwing.mount_angle = deg2rad(18); % 固定侧翼左右镜像安装的下反角大小 [rad]；左右分别按相反符号旋转。
P.midwing.position_port_b = [-0.13029662688418386;-0.35301302228828294;0.1742324893448075]; % 左舷固定侧翼几何/受力基准点的艇体系坐标 [m]。
P.midwing.position_starboard_b = [-0.13029662688418386;0.35301302228828294;0.1742324893448075]; % 右舷固定侧翼几何/受力基准点的艇体系坐标 [m]。
P.midwing.root_port_b = [-0.11072559999999942;-0.185868364;0.11923261733500001]; % 左舷固定侧翼翼根几何参考点的艇体系坐标 [m]；用于构型显示。
P.midwing.fixed_incidence_port = 0.10794574214773236; % 左舷侧翼固定几何安装角 [rad]；已进入局部旋转矩阵。
P.midwing.root_starboard_b = [-0.11072559999999942;0.185868364;0.11923261733500001]; % 右舷固定侧翼翼根几何参考点的艇体系坐标 [m]；用于构型显示。
P.midwing.fixed_incidence_starboard = 0.10794574214773236; % 右舷侧翼固定几何安装角 [rad]；已进入局部旋转矩阵。
P.midwing.rotation.enable = true; % 中部左右侧翼整片转动控制开关 [-]；false仅保留原安装角，忽略配平增量和指令。
P.midwing.rotation.trim_deg = [0;0]; % 左/右侧翼整片转动的静态配平增量 [deg]；相对各自原安装角，与实时指令相加，默认0保持原构型。
P.midwing.rotation.min_deg = [-15;-15]; % 左/右侧翼总转动增量下限 [deg]；限制trim+指令，不含原安装角；设计暂定，待机构/CAD确认。
P.midwing.rotation.max_deg = [15;15]; % 左/右侧翼总转动增量上限 [deg]；设计暂定，待机构/CAD确认，非失速攻角阈值。
% 整翼暂绕各自position_*_b处的局部+y展向轴转动；正角为前缘抬起、增大正向来流攻角；真实转轴待CAD确认。
% 当前为给定转角的准静态构型控制，不含舵机动态、转动速率水动力或转动加速度反作用；不增加侧翼重复质量。
P.fixed_prop.offset_from_folding_b = [0;0;-0.18]; % 上尾推相对原折叠尾推的艇体系安装偏移 [m]；暂定正上方0.18 m，随机构平移、保持纵向轴，待CAD/手测确认。
P.layout.prop_pair_lowered_enable = false; % 双推进器整体下移开关；沿艇体+Z下移一组间距，上尾推到达下尾推原位置。
P.layout.prop_pair_applied_shift_b = zeros(3,1); % 自动派生的已应用平移 [m]；用于重复同步/恢复时消除累加，不手动设置。
P.fixed_prop.position_b = zeros(3,1); % 上尾推零折叠角参考位置 [m，艇体系，自动派生]；仅作CAD显示基准，实际位置由auv_geometry计算，请修改offset_from_folding_b。
P.fixed_prop.length = 0.323969029; % 上尾推舱体包络长度 [m]；用于显示、附加质量和横流阻力面积。
P.fixed_prop.housing_diameter = 0.108; % 上尾推舱体外径 [m]；用于附加质量、阻力面积和显示。
P.fixed_prop.mount_b = zeros(3,1); % 上尾推安装支架零角参考连接点 [m，自动派生]；暂取原折叠尾推中心，实际支架端点随机构移动。
P.piston.stroke_max_m = 0.2; % 单活塞有效行程 [m]；为0.6 m筒长的三分之一，达到此行程时等效向上力为max_force_N。
P.piston.cylinder_length_m = 0.6; % 活塞筒长度 [m]；与有效行程分别设置，用于显示，不据此额外增加质量或排水体积。
P.piston.cylinder_diameter_m = 0.1; % 活塞缸体显示包络直径 [m]；不据此额外增加质量或排水体积。
P.piston.max_force_N = 48.52/3; % 单活塞0.2 m有效满行程的最大等效向上力 [N]；原48.52 N的三分之一，保留原单位行程标定斜率。
P.piston.emerged_fraction_cutoff = .5; % 活塞调节载荷归零的艇身STL体积出水率 [-，0~1]；达到50%归零，行程保留，不叠加通气口门槛。
P.piston.front_position_b = [0.700;0;0.040]; % 前活塞等效浮力作用点及显示中心的艇体系坐标 [m]；用于r×F。
P.piston.rear_position_b = [-1.674414686385;0;0.040]; % 后活塞等效浮力作用点及显示中心的艇体系坐标 [m]；用于r×F。
% 当前生效的基础浮力设计（固定封闭排水网格）。
P.env.rho=1050; % 水密度 [kg/m^3]；用于几何浮力、附加质量和水动力，沿用V12。
P.env.g=9.80665; % 重力加速度 [m/s^2]；用于重力和基础浮力。
P.buoy.mesh_path=fullfile(fileparts(fileparts(mfilename('fullpath'))),'data','vehicle_displacement.stl'); % 封闭排水STL文件的完整路径 [文本]；用于浸没体积和浮心积分。
P.buoy.mesh_length_scale=1; % STL坐标到米的比例因子 [-]；原网格已用米，故为1。
P.buoy.body_origin_mesh=[2.09;0;-.16]; % 艇体固定原点O在缩放后STL坐标中的位置 [m]；网格坐标减本向量得到艇体系坐标。
P.buoy.waterline_depth=0; % 世界NED系自由液面z坐标 [m]；位于其下方的部分为浸没部分。
P.model.maximum_rk4_step=.005; % 四元数RK4内部最大积分子步 [s]；采样周期较大时自动分成多步。
P.model.sample_time=.02; % 默认仿真采样周期 [s]；用于GUI默认步进设置。
P.model.initial_depth_m=1; % GUI新建会话参考点初始深度 [m，NED]；默认满舱从1m全浸起步，避免水面满舱初态先剧烈下落；可在GUI初态表改写。
P.model.geometry_acceleration_enable=true; % V14原构型公式编译加速；false恢复原MATLAB公式。
P.model.flood_geometry_acceleration_enable=true; % V14同一截水多面体的编译体积/惯量计算；false恢复凸包原算法。
P.model.exact_acceleration_enable=true; % 使用本副本的等价几何/附加质量/侧翼MEX内核；不可用时自动使用MATLAB实现，不改变积分步长。
P.model.compiled_kernels_enable=true; % V14主翼/连杆数值MEX开关 [-]；缺失或源码过期自动回退MATLAB，不改变积分点、公式或边界。
P.model.gui_refresh_period_s=.5; % GUI绘图及表格刷新间隔 [墙钟s]；独立于积分与历史采样，避免每个积分采样都重绘。
P.model.gui_animation_period_s=.05; % 艇体动画目标20Hz；表格/曲线沿用独立刷新间隔。仅显示插值，不改变求解/历史状态。
P.buoy.lookup_enable=true; % 默认使用已有STL切片的体积与一阶矩查表；false用于直接STL对照。
P.buoy.lookup_path=fullfile(fileparts(fileparts(mfilename('fullpath'))),'data','buoyancy_lookup.mat'); % V14本地三维浮力表 [路径]；俯仰、横滚与浸没高度。
P.buoy.lookup_outside_policy='mesh'; % 超出表格姿态范围时回退到实际姿态STL，禁止钳位伪造浮力。
P.buoy.lookup_boundary_blend_deg=1; % 表外衔接带宽 [deg]；在V和V*rB层面平滑过渡。
%% 1.1 波浪环境预留（默认静水，不产生额外载荷）
P.wave.height_m=0; % 波高H [m，峰谷差]；0表示无入射波，此时波浪响应项应直接置零。
P.wave.period_s=[]; % 固定空间点的入射波周期T [s]，不是遭遇周期；H>0时必须指定，目前不假定数值。
P.wave.wavelength_m=[]; % 入射波波长lambda [m]；H>0时必须指定，并由后续波况设计保证与周期/水深相容。
P.wave.direction_n=[1;0;0]; % 波传播的水平世界NED系方向 [-]；脚本归一化，z分量必须为0。
P.wave.phase0_rad=0; % 参考时刻、参考位置的入射波初相位 [rad]；波面向上位移采用正弦约定。
P.wave.reference_position_n=zeros(3,1); % 波相位参考位置的世界NED坐标 [m]；平面波仅用水平分量。
P.wave.reference_time_s=0; % 波相位参考时刻 [s]；统一使用绝对仿真时间。
%% 2. 质量、惯量、附加质量与收放运动
P.mass.hull = 130.66; % 艇体组合体质量 [kg]；已包含未单独计质量的固定附件。
P.mass.front_arm = 2.98663; % 前机构两根连杆合计质量 [kg]；在刚体模型中作为前连杆组合体。
P.mass.front_wing = 6.93692; % 前左右主翼组合体质量 [kg]；作为一组质量分布，惯量按左右姿态平均。
P.mass.rear_arm = 3.53888; % 后机构两根连杆合计质量 [kg]；在刚体模型中作为后连杆组合体。
P.mass.rear_wing = 12.87227; % 后左右主翼组合体质量 [kg]；按V12约定包含电机/收放尾推质量。
P.mass.prop = 0; % 收放尾推额外独立质量 [kg]；当前为0，其质量已并入后翼组合体，避免重复。
P.mass.hull_cg_b = [-0.42735324394036;0;0.0176165774673719]; % 艇体组合体重心的艇体系坐标 [m]；V12配重设计假设，非CAD实测，整艇重心另行组装。
P.mass.inertia_front_arm = diag([0.000474;0.31409;0.31365]); % 前连杆组合体关于自身参考点、局部坐标表达的3x3惯量 [kg*m^2]；CAD汇总/暂定。
P.mass.inertia_rear_arm = diag([0.000823;0.35254;0.35175]); % 后连杆组合体关于自身参考点、局部坐标表达的3x3惯量 [kg*m^2]；CAD汇总/暂定。
P.mass.inertia_prop = diag([0;0;0]); % 收放尾推额外独立局部惯量 [kg*m^2]；当前为零，原惯量已并入后翼组合体。
P.mass.inertia_midwing = diag([0;0;0]); % 单片固定侧翼额外独立局部惯量 [kg*m^2]；当前为零，原惯量已并入艇体组合体。
P.mass.inertia_body_reference = diag([2.33;58.11;58.06]); % 艇体在hull_reference_mass下的参考惯量 [kg*m^2]；对角顺序Ixx/Iyy/Izz。
P.mass.inertia_geometry_scaling_enable=false; % 惯量几何缩放开关 [-]；false仅按质量比例，true同时按指定几何尺度变换。
P.mass.inertia_geometry_scale=ones(3,3); % 惯量几何缩放比例矩阵 [-，3x3]；列为艇体/前翼/后翼，行为各自局部x/y/z方向。
P.mass.inertia_front_wing_reference = diag([0.025141;0.008991;0.032454]); % 前翼组合体在front_wing_reference_mass下的局部参考惯量 [kg*m^2]。
P.mass.inertia_rear_wing_reference = diag([0.027594;0.12750;0.15097]); % 后翼组合体在rear_wing_reference_mass下的局部参考惯量 [kg*m^2]。
P.mass.hull_reference_mass = 130.66; % 艇体参考惯量对应的基准质量 [kg]；用于当前质量/参考质量缩放。
P.mass.front_wing_reference_mass = 2.93692; % 前翼参考惯量对应的原始基准质量 [kg]；不等同于当前组合体总质量。
P.mass.rear_wing_reference_mass = 5.87227; % 后翼参考惯量对应的原始基准质量 [kg]；不等同于当前组合体总质量。
P.mass.inertia_body = P.mass.inertia_body_reference*(P.mass.hull/P.mass.hull_reference_mass); % 当前艇体局部惯量 [kg*m^2]；默认按质量比例派生，覆盖开关开启时保留手动值。
P.mass.inertia_front_wing = P.mass.inertia_front_wing_reference*(P.mass.front_wing/P.mass.front_wing_reference_mass); % 当前前翼组合体局部惯量 [kg*m^2]；默认按质量比例派生。
P.mass.inertia_rear_wing = P.mass.inertia_rear_wing_reference*(P.mass.rear_wing/P.mass.rear_wing_reference_mass); % 当前后翼组合体局部惯量 [kg*m^2]；默认按质量比例派生。
P.mass.declared_total = P.mass.hull + P.mass.front_arm + P.mass.front_wing + P.mass.rear_arm + P.mass.rear_wing + P.mass.prop; % 部件求和的干艇质量 [kg]；同步时还计非零侧翼和上尾推，不含实时舱水；总质量由矩阵入口另行组装。
% MA倍率顺序：1艇体，2/3前主/副杆，4/5后主/副杆，6/7前左/右翼，
% 8/9后左/右翼，10/11左/右固定侧翼，12收放尾推舱，13上尾推舱，14固定垂直鳍。
P.added_mass.component_scale=ones(14,1); % 14个构件附加质量的独立倍率 [-，14x1]；顺序见上方注释，0可关闭对应构件MA。
P.added_mass.strip_count=12; % 连杆/翼面条带积分分段数 [正整数，1~64]；越大积分越细。
P.added_mass.surface_smoothing=0.02; % 附加质量局部浸没比例过渡的最小全宽 [m]；沿用V12工程近似。
P.added_mass.residual_fraction=0; % 构件完全出水后保留的附加质量比例 [-，0~1]；默认0。
P.added_mass.fin_thickness=0.008; % 固定垂直鳍的附加质量几何厚度 [m]；暂定值，独立于舵受力开关。
P.transition.MA_dot_enable = true; % 附加质量变化率项总开关 [-]；true计算并施加-MA_dot*nu_r。
P.transition.MA_dot_auto_enable = true; % MA_dot自动计算开关 [-]；true按位置、姿态和收放变化求全导数。
P.transition.MA_dot_fd_step = 1e-5; % 自动MA_dot有限差分的时间扰动步长 [s]。
P.transition.fold_accel_f=0; % 前机构显式收放角加速度 [rad/s^2]；用于规定运动及机构惯性反作用。
P.transition.fold_accel_r=0; % 后机构显式收放角加速度 [rad/s^2]；用于规定运动及机构惯性反作用。
P.transition.fold_accel_limit=deg2rad(240); % 收放加速度规划限值 [rad/s^2，未标定]；当前步进函数不自动裁剪显式加速度。
P.transition.fold_trajectory_enable=false; % 规定五次多项式收放轨迹开关 [-]；false按初始角、角速度和角加速度推进。
P.transition.fold_trajectory_coeff=zeros(2,6); % 收放轨迹系数 [2x6]；前/后机构为行，列对应t^0~t^5，系数单位依次rad、rad/s至rad/s^5。
P.transition.fold_trajectory_time=0; % 已累计的收放轨迹相位时间 [s]；与当前子步时间相加后查询轨迹。
P.transition.fold_trajectory_duration=1; % 收放轨迹持续时间 [s]；到达终点后规定角速度/角加速度归零。
P.transition.fold_rate_f = 0; % 前机构显式实际收放角速度 [rad/s]；默认0，不从手动改角度推断。
P.transition.fold_rate_r = 0; % 后机构显式实际收放角速度 [rad/s]；默认0，不从手动改角度推断。
P.transition.fold_rate_limit = deg2rad(120); % 前后收放角速度绝对值上限 [rad/s]；用于运动推进及矩阵/受力构型保护。
P.transition.MA_dot = zeros(6,6); % 额外固定附加质量变化率补偿 [6x6]；平移块kg/s、耦合块kg*m/s、转动块kg*m^2/s。
P.midwing.mass_each=0; % 单片固定侧翼额外独立计入的质量 [kg]；当前为0，原质量已并入艇体组合体。
P.env.current_n=zeros(3,1); % 世界NED系恒定海流速度 [北;东;下] [m/s]；旋转至艇体系后计算相对来流。
P.fold.delta_min=0; % 前后收放机构实际角度共同下限 [rad]；当前为收起端0°。
P.fold.delta_max=deg2rad(50); % 前后收放机构实际角度共同上限 [rad]；当前为展开端50°。
P.fold.synchronized=true; % 前后机构同步开关 [-]；默认以前机构为共同规定轨迹，后机构复制实际角度/速度/加速度，镜像由几何处理。
P.mass.inertia_body_user_override=false; % 艇体惯量手动覆盖开关 [-]；true禁止自动质量/几何缩放，使用inertia_body。
P.mass.inertia_front_wing_user_override=false; % 前翼惯量手动覆盖开关 [-]；true保留inertia_front_wing。
P.mass.inertia_rear_wing_user_override=false; % 后翼惯量手动覆盖开关 [-]；true保留inertia_rear_wing。
%% 3. 推进器与舵机构
% 兼容原输入名fixed_prop/fixed_prop_rpm：现在指上尾推，已不再固定在艇身。
P.prop.enable = true; % 收放推进器推力模型开关 [-]；不控制舱体阻力或附加质量。
P.prop.direct_thrust_enable = false; % 直接推力模式开关 [-]；true用direct_thrust_N替代转速换算，仍保留浸没修正。
P.prop.direct_thrust_N = 0; % 直接推力模式的有符号轴向推力 [N]；正向沿axis_b，不由转速推算反扭矩。
P.prop.axis_b = [1;0;0]; % 推进器安装轴单位方向 [x;y;z] [-，艇体系]；当前前向，推力线不随后连杆旋转。
P.prop.rpm_min = -6000; % 转速输入下限 [rpm]；负值表示反转，沿用V12暂定值。
P.prop.rpm_max = 4000; % Maximum forward RPM for each tail propeller.
P.prop.T_min = -500; % 转速模型轴向推力下限 [N]；负值为反推，直接推力模式不使用此限幅。
P.prop.T_max = 2200; % 转速模型轴向推力上限 [N]。
P.prop.deadband = 2; % 转速模型推力死区 [N]；|T|小于此值时推力置零，不同时清零反扭矩。
P.prop.KT1 = -0.199098; % Compatibility slot. The active RPM model uses the specified KT/KQ fit.
P.prop.KT2 = -0.0108505; % Compatibility slot. The active RPM model uses the specified KT/KQ fit.
P.prop.KT_min = 0.04; % 多项式推力系数KT的裁剪下限 [-]。
P.prop.KT_max = 0.36; % 多项式推力系数KT的裁剪上限 [-]。
P.prop.KQ0 = 0.08549; % Compatibility slot. The active RPM model uses the specified KT/KQ fit.
P.prop.empirical_enable = false; % Compatibility slot. The active RPM model uses the specified KT/KQ fit.
P.prop.empirical_pitch_deg = 32; % 0.7R处等效桨叶角 [deg，工程假设]，并非实测螺距；控制随来流卸载速度。
P.prop.empirical_drag_floor_fraction = .15; % 最小叶片阻力/静水叶片阻力 [-，工程假设]，保持非负耗散。
P.prop.lmodel.enable = false; % Compatibility slot. The active RPM model uses the specified KT/KQ fit.
P.prop.lmodel.pitch_deg = 23.2; % 参考桨等效桨叶角 [deg]，来自论文案例，非本艇实测几何。
P.prop.lmodel.CL_max = .5749; % 论文L-model参考拟合的升力幅值 [-]；归一化前系数。
P.prop.lmodel.CD_min = .0273; % 论文参考拟合的最小叶片阻力系数 [-]；归一化前系数。
P.prop.lmodel.CD_max = 1.0383; % 论文参考拟合的最大叶片阻力系数 [-]；归一化前系数。
P.prop.lmodel.lift_offset_deg = -1.6157; % 论文升力曲线独立角度偏移oL [deg]。
P.prop.lmodel.drag_offset_deg = 1.9309; % 论文阻力曲线独立角度偏移oD [deg]。
P.prop.lmodel.normalize_bollard_enable = false; % 默认直接使用参考L-model的升阻力系数。
P.prop.KT0 = 0.326122; % Compatibility slot. The active RPM model uses the specified KT/KQ fit.
P.prop.advance_fit.enable = false; % 二次进速拟合供显式启用静水归一化的旧配置使用。
P.prop.advance_fit.linear_loss = 0.9388; % 3000 rpm深浸L-model仿真在0<=J<=0.8的推力损失一次项。
P.prop.advance_fit.quadratic_loss = 0.0631; % 同一仿真拟合的推力损失二次项，待实艇标定。
P.prop.wake_fraction = 0; % 桨盘轴向伴流分数 [-，未标定]；Va=(1-w)*局部轴向相对水速，默认不假设艇体尾流。
P.prop.J_max = 1.4; % 进速系数J的绝对值上限 [-]；计算KT前裁剪至[-J_max,J_max]。
P.prop.reverse_efficiency = 0.70; % 反转时推力与反扭矩共同乘的效率倍率 [-]。
P.prop.oblique_inflow_factor = 0.25; % 横向来流折算至等效轴向进速的权重 [-]；不会改变推力轴方向。
P.prop.thrust_scale = 1; % Compatibility slot. The active RPM model uses the specified KT/KQ fit.
P.prop.torque_scale = 1; % Compatibility slot. The active RPM model uses the specified KT/KQ fit.
P.prop.counter_rotating_enable = true; % 同轴对转残余反扭矩修正开关 [-]；true将Q乘residual_torque_fraction。
P.prop.residual_torque_fraction = 0; % 对转后净反扭矩与原Q之比 [-]；0理想相消，1不相消。
names=fieldnames(P.prop);
% 以下逐字段复制双推进器共同的默认特性；仅复制初值，之后两套参数可独立覆盖。
% P.fixed_prop.enable：上尾推推力模型开关 [-]；不控制舱体阻力或附加质量。
% P.fixed_prop.direct_thrust_enable：直接推力模式开关 [-]；true用direct_thrust_N替代转速换算，仍保留浸没修正。
% P.fixed_prop.direct_thrust_N：直接推力模式的有符号轴向推力 [N]；正向沿axis_b，不由转速推算反扭矩。
% P.fixed_prop.axis_b：推进器安装轴单位方向 [x;y;z] [-，艇体系]；当前前向，推力线不随后连杆旋转。
% P.fixed_prop.rpm_min：转速输入下限 [rpm]；负值表示反转，沿用V12暂定值。
% P.fixed_prop.rpm_max：转速输入上限 [rpm]；正值表示正转，沿用V12暂定值。
% P.fixed_prop.T_min：转速模型轴向推力下限 [N]；负值为反推，直接推力模式不使用此限幅。
% P.fixed_prop.T_max：转速模型轴向推力上限 [N]；沿用V12理想推进器假设。
% P.fixed_prop.deadband：转速模型推力死区 [N]；|T|小于此值时推力置零，不同时清零反扭矩。
% P.fixed_prop.KT0：无量纲推力系数KT(J)=KT0+KT1*J+KT2*J^2的常数项 [-]。
% P.fixed_prop.KT1：推力系数随进速系数J变化的一次项系数 [-]，待台架标定。
% P.fixed_prop.KT2：推力系数随进速系数J变化的二次项系数 [-]，待台架标定。
% P.fixed_prop.KT_min：多项式推力系数KT的裁剪下限 [-]。
% P.fixed_prop.KT_max：多项式推力系数KT的裁剪上限 [-]。
% P.fixed_prop.KQ0：无量纲反扭矩系数 [-]；用于Q=rho*D^5*KQ0*n*|n|，n为rev/s。
% P.fixed_prop.empirical_enable/empirical_pitch_deg/empirical_drag_floor_fraction/wake_fraction：上尾推独立经验模型参数，定义同P.prop。
% P.fixed_prop.lmodel.*：上尾推独立L-model开关、参考参数和静水归一化选项，定义同P.prop.lmodel。
% P.fixed_prop.J_max：进速系数J的绝对值上限 [-]；计算KT前裁剪至[-J_max,J_max]。
% P.fixed_prop.reverse_efficiency：反转时推力与反扭矩共同乘的效率倍率 [-]。
% P.fixed_prop.oblique_inflow_factor：横向来流折算至等效轴向进速的权重 [-]；不会改变推力轴方向。
% P.fixed_prop.thrust_scale：上尾推推力倍率 [-]；默认1。
% P.fixed_prop.torque_scale：转速模型反扭矩共同倍率 [-]；在对转残余比例修正之前使用。
% P.fixed_prop.counter_rotating_enable：同轴对转残余反扭矩修正开关 [-]；true将Q乘residual_torque_fraction。
% P.fixed_prop.residual_torque_fraction：对转后净反扭矩与原Q之比 [-]；0理想相消，1不相消。
for j=1:numel(names),P.fixed_prop.(names{j})=P.prop.(names{j});end % 上尾推共有特性默认沿用P.prop；位置、尺寸和额外质量在各自字段单独设置。
P.fixed_prop.diameter=0.12; % 上尾推桨盘等效直径D [m]；用于推力和反扭矩换算。
P.fixed_prop.mass_kg=0; % 上尾推额外独立质量 [kg]；当前无额外质量数据，不在原质量合计上擅自增加。
P.fixed_prop.inertia_b=zeros(3); % 上尾推关于自身参考点、艇体系表达的3x3惯量 [kg*m^2]；当前额外值为零。
P.fixed_prop.drag_enable=true; % 上尾推舱体水阻开关 [-]；独立于推进器推力enable。
P.fixed_prop.CD_axial=0.12; % 上尾推舱体轴向阻力系数 [-]；沿用V12工程估计，待标定。
P.fixed_prop.CD_cross=0.12; % 上尾推舱体横流阻力系数 [-]；横向面积按舱长*外径计算，待标定。
P.rudder.enable = true; % 垂直尾舵水动力开关 [-]；独立边界已接入，默认启用，自身离水时水动力归零。
P.rudder.wet_lift_exponent = 1; % 垂直舵湿比例升力指数 [-]；初版线性折减，[CFD/水池待标定]。
P.rudder.wet_drag_exponent = 1; % 垂直舵湿比例阻力指数 [-]；初版线性折减，[CFD/水池待标定]。
P.rudder.position_b = [-1.8917291225318018;0;-0.2615392779328326]; % 垂直尾舵受力基准点/固定垂直鳍附加质量参考点 [m，艇体系]；沿用V12投影形心。
P.rudder.area = 0.025; % 垂直尾舵有效受力面积 [m^2]；暂定，独立于整片鳍的CAD面积记录。
P.rudder.CL_alpha = 3.6; % 垂直尾舵侧向升力系数对有效攻角的斜率 [1/rad]；待标定。
P.rudder.CD0 = 0.018; % 垂直尾舵基准阻力系数 [-]；用于CD0+induced_drag_factor*CY^2。
P.rudder.CY_max = 0.90; % 垂直尾舵侧向升力系数CY的绝对值上限 [-]。
P.rudder.induced_drag_factor = 0.10; % 垂直尾舵诱导阻力项CY^2的系数 [-]；待标定。
P.rudder.delta_limit = deg2rad(25); % 垂直尾舵指令偏角绝对值上限 [rad]。
P.rudder.axis_b = [0;0;1]; % 垂直尾舵零位转轴方向 [-]；垂直尾舵为艇体系，小尾舵使用后机构局部基准并随其旋转。
P.rudder.chord0_b = [1;0;0]; % 垂直尾舵零偏角弦向单位方向 [-]；与axis_b共同确定舵面受流平面。
P.rudder.chord = 0.23283612799999998; % 垂直尾舵弦长 [m]；用于自由面修正和浸没包络。
P.rudder.span = 0.266977984; % 整片固定垂直鳍展长 [m]；用于垂直鳍附加质量及尾舵浸没包络。
%% 4. 艇体阻尼、四片主水翼参数及固定侧翼参数
P.hydro.Dlin_diag = [3.00;5.00;3.00;10.30;24.72;12.00]/1.90; % 艇体局部六向线性阻尼系数 [u,v,w,p,q,r]；前三项N*s/m，后三项N*m*s/rad；沿用V12的/1.90折算。
P.hydro.Dquad_diag = [4.00;55.00;42.00;16.00;36.00;24.00]/1.90; % 艇体局部六向二次阻尼系数 [u,v,w,p,q,r]；前三项N*s^2/m^2，后三项N*m*s^2/rad^2；未标定。
P.hydro.Dquad_diag(3) = .5*P.env.rho*(pi/4*P.geom.hull.L*P.geom.hull.W)*1.0; % 艇体Z向改用0.5*rho*A_z*Cd；A_z按椭圆平面轮廓估算，Cd暂取1.0，约685.98N*s^2/m^2；待CFD/拖曳试验标定，不含翼/杆/推进舱。
P.hydro.hull_damping_fraction = 1; % 艇体局部线性/二次阻尼的共同倍率 [-]；当前1，不含翼/杆/推进舱重复阻力。
P.hydro.hull_damping_reference_b = [0.03492;0;-0.01921]; % 艇体X/Y局部阻力及直接转动阻尼的原固定参考点 [m，艇体系]；Z平移阻力单独使用P.geom.hull.center_b，速度和力矩同点平移，独立于质量重心。
P.hydro.min_speed = 0.05; % 翼面升阻力的低速启用基准 [m/s]；侧翼采用平滑启用，舵面采用低速截止。
P.hydro.underwater_drag_enable = true; % 翼面深水弦向/法向阻力开关 [-]；关闭时仍按自由面权重恢复近水面阻力，不控制展向阻力。
P.hydro.glide_KL_min = 0.35; % 基础近自由面修正的最低升力保留倍率 [-]；供侧翼/舵面对应分支使用。
P.hydro.glide_KD_surface = 1.35; % 基础自由面处的阻力放大倍率 [-]；1表示不放大。
P.hydro.glide_KL_depth = 1.5; % 基础升力修正随无量纲深度mu=H/chord恢复的特征尺度 [-]。
P.hydro.glide_KD_depth = 1.5; % 基础阻力修正随无量纲深度mu=H/chord恢复的特征尺度 [-]。
%% 4.1 中部侧翼水动力参数
% 中部固定侧翼：几何/固定安装见第1节；默认共用CL/CD表并受自身CL_max约束。
P.hydro.midwing.enable = true; % [已接入] 固定侧翼水动力启用标志 [-]；仅控制固定侧翼，不控制四片新主翼。
P.hydro.midwing.use_common_table = true; % [已接入] 固定侧翼是否使用公共CL/CD表 [-]；false用本翼斜率、基准阻力和诱导阻力参数。
P.hydro.midwing.use_pressure_center_table = false; % 固定侧翼是否使用公共压力中心表 [-]；默认false，主翼资料不足以标定侧翼压力中心。
P.hydro.midwing.incidence = 0; % [已接入] 固定侧翼默认等效安装攻角/附加攻角 [rad]；固定侧翼在几何安装角之外叠加。
P.hydro.midwing.CL_alpha = 4.2; % [已接入] 固定侧翼局部线性升力系数斜率 [1/rad]；关闭公共表时使用。
P.hydro.midwing.CD0 = 0.018; % [已接入] 固定侧翼零升力基准阻力系数 [-]；局部阻力模型参数，待标定。
P.hydro.midwing.K = 0.09; % [已接入] 固定侧翼诱导阻力系数 [-]；用于CD0+K*CL^2及自由面修正。
P.hydro.midwing.CL_max = 0.90; % [已接入] 固定侧翼升力系数CL的绝对值上限 [-]。
P.hydro.midwing.alpha_stall = deg2rad(15); % [已接入] 固定侧翼局部模型失速攻角 [rad]；用于大攻角衔接/经验修正。
P.hydro.midwing.CM0 = 0; % [已接入] 固定侧翼局部俯仰力偶系数 [-]；力偶尺度为动压*面积*弦长。
P.hydro.midwing.Cy = 0.60; % [已接入] 固定侧翼展向来流阻力系数 [-]；按局部y向速度独立计算。
% [已有资料整理/待核验] 表内采用攻角/CL/CD/压力中心数据；
% 表外用Viterna型近似，避免线性外推，不能作为本艇实测标定。
P.hydro.foil_alpha_deg = [-15 -14 -13 -12 -11 -10 -9 -8 -7 -6 -5 -4 -2 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15]; % 公共升力系数表的攻角轴 [deg]；与foil_CL逐项配对，目前用于固定侧翼。
P.hydro.foil_CL = [-1.365 -1.260 -1.155 -1.050 -0.945 -0.840 -0.735 -0.620 -0.525 -0.420 -0.315 -0.210 0 0.210 0.315 0.420 0.525 0.630 0.735 0.840 0.945 1.050 1.155 1.260 1.365 1.470 1.575 1.680 1.785]; % 公共升力系数CL表 [-]；对应foil_alpha_deg，原资料整理值，非本艇已标定结果。
P.hydro.foil_CD_alpha_deg = [-18 -12 -6 0 6 12 18]; % 公共阻力系数表的攻角轴 [deg]；与foil_CD逐项配对。
P.hydro.foil_CD = [0.115 0.070 0.038 0.026 0.038 0.070 0.115]; % 公共阻力系数CD表 [-]；对应foil_CD_alpha_deg，暂定/待回查资料。
P.hydro.foil_xcp_alpha_deg = [-15 -14 -13 -12 -11 -10 -9 -8 -7 -6 -5 -4 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15]; % 公共压力中心位置表的攻角轴 [deg]；与foil_xcp_from_mac_m配对。
P.hydro.foil_xcp_from_mac_m = [17.6 17.3 17.1 16.8 16.4 15.9 15.3 14.4 13.3 11.6 8.7 2.9 37.6 31.8 28.9 27.2 26.0 25.2 24.6 24.1 23.7 23.4 23.1 22.9 22.7 22.5 22.4 22.6]/1000; % 压力中心距平均气动弦MAC前缘的弦向距离 [m]；原mm数据/1000，不是艇体系绝对位置。
P.hydro.foil.mac_le_offset = 0.0123; % MAC前缘相对翼根前缘的局部弦向偏移 [m]；启用压力中心表时与xcp相加。
P.hydro.foil_table_enable = true; % 公共极曲线表总开关 [-]；配合各翼use_common_table，关闭后使用各翼局部参数。
P.hydro.foil_CD90 = 1.28; % 大攻角外推的90°平板法向阻力系数 [-]；Viterna型表外近似参数，未标定。
P.hydro.foil_table_enforce_symmetry = true; % 公共表对称处理开关 [-]；true将CL处理为攻角奇函数、CD为偶函数。
P.hydro.foil_speed_blend_width = 0.20; % 翼面低速升阻力平滑启用区间宽度 [m/s]；从min_speed开始恢复。
%% 4.2 四片主水翼新模型：近水面文档叠加 + 深水经验式
% 四元素向量统一按：前左、前右、后左、后右。几何S/b/c仍读取第1节，不重复定义。
% [CAD/手测]表示应提取实际几何或测量；[CFD/水池]表示应标定水动力；[设计暂定]可先运行但不是报告实测值。
% 近水面沿用文档公式结构，不将AR=6报告的曲线直接当成本艇低展弦比翼的标定结果。
P.main_wings.enable=true(4,1); % 四片主翼受力开关 [-]；[设计暂定] 不影响质量、惯量或附加质量。
P.main_wings.reference_speed_m_s=[]; % 近水面参考航速U [m/s]；空按局部无波相对速度更新工作点，填标量则固定动压；[工况设置] 文档复现应固定U并匹配来流。
P.main_wings.min_speed_m_s=.05; % 弦平面升阻力计算的最低速度 [m/s]；[设计暂定] 低于本值只保留展向阻力。
P.main_wings.integration.velocity_variation_limit=.10; % 翼面转动/收放速度差相对中心来流的上限 [-]；超过则恢复精细积分。
P.main_wings.integration.strip_enable=true; % V14解析湿区矩与稀疏条带载荷；false恢复原密集积分。
P.main_wings.integration.chord_subdivisions=2; % 每片主翼弦向基础积分分区数 [整数]；条带模式每区一个载荷形心；精细模式每区采用三点高斯规则。
P.main_wings.integration.span_subdivisions=4; % 每片主翼展向基础积分分区数 [整数]；控制局部来流/浸深分辨率，可经收敛检查增大。
% 主翼载荷按非负弦向幂函数分配，均匀展向；全浸均匀流时归一化合力中心匹配quarter_chord_offset_c。
% 这是由原整翼作用点重构的暂定分布，并非CFD压力场；湿区不重新归一化，不重复乘整体浸没率。
P.main_wings.alpha_zero_rad=zeros(4,1); % 襟翼零位时的零升力攻角 [rad]；[CFD/水池] 暂按对称翼为0，不代用旧5°附加攻角。
P.main_wings.alpha_limit_rad=deg2rad(15)*ones(4,1); % 小扰动模型的暂定有效攻角上限 [rad]；[CFD/水池] 超出使用有界平板备选并标记，非失速标定。
P.main_wings.CL_limit=1.785*ones(4,1); % 经验静态升力系数绝对上限 [-]；[CFD/水池] 暂借旧限幅，不限制文档谐波增量。
P.main_wings.CD0=[.015;.015;.018;.018]; % 零升力基准阻力系数 [-]；[CFD/水池] 暂沿用V12前/后翼估计，已独立于历史字段。
P.main_wings.CD90=1.28*ones(4,1); % 大攻角备选模型的平板法向阻力系数 [-]；[CFD/水池] 暂估，不作为文档结论。
P.main_wings.lift_slope_scale=ones(4,1); % Helmbold升力斜率修正倍率 [-]；[CFD/水池] 默认1，考虑实际翼型/干扰时标定。
P.main_wings.oswald_efficiency=.8*ones(4,1); % 阻力极曲线的展向效率e [-]；[CFD/水池] 暂定0.8，K=1/(pi*e*AR)。
P.main_wings.flap_chord_ratio=.25*ones(4,1); % 后缘襟翼弦长比cf/c [-]；[CAD/手测] 暂定0.25，必须按新襟翼铰轴实际位置更新。
P.main_wings.flap_span_ratio=.8*ones(4,1); % 每片翼上襟翼展长比bf/b [-]；[CAD/手测] 暂定0.8，不是左右两翼合计展长。
P.main_wings.flap_efficiency=.8*ones(4,1); % 薄翼理论襟翼效能的经验修正倍率 [-]；[CFD/水池] 暂定0.8，包含缝隙/三维效应的待定影响。
P.main_wings.quarter_chord_offset_c=.25*ones(4,1); % 四分之一弦参考点相对现有翼参考中心的局部+x偏移/弦长 [-]；[CAD/手测] 暂把参考中心视为半弦点，须核实前缘与参考点。
P.main_wings.CM0=zeros(4,1); % 四分之一弦处、绕局部+y为正的固有俯仰力偶系数 [-]；[CFD/水池] 暂置0，仅力臂矩已计算，不能据此认为真实力偶为0。
P.main_wings.CM_delta_per_rad=zeros(4,1); % 四分之一弦处固有力偶对襟翼偏角的导数 [1/rad]；[CFD/水池] 暂置0，需整翼力矩数据，不是铰链力矩。
P.main_wings.span_drag_coefficient=.8*ones(4,1); % 展向来流阻力系数 [-]；[CFD/水池] 暂定0.8，参考面积为弦长*厚度。
% docs/水翼升阻力调整：主翼按湿区局部攻角直接使用分段极曲线。
P.main_wings.polar.CL_break_deg=[-60 -16 16 36];
P.main_wings.polar.CL_coeff=[...
 -0.719902623 -0.0119141679646 0.0010015046156 -5.93573675702e-5 2.23473140782e-6 -2.89218007453e-8;...
 -0.755197396194 -0.0490843400942 0.018121115851 -0.00120463877931 3.7931035138e-5 -4.58439623249e-7;...
  1.14741476833 -0.0218305499905 -0.00907859064455 0.00133623468596 -6.14437597755e-5 9.27815896779e-7;...
  0.907254303974 -0.00544014801609 0.000781400778414 -5.08191857417e-5 9.15362188508e-7 -5.53920533698e-9];
P.main_wings.polar.CD_break_deg=[-60 -28 -16 8 24 40 64];
P.main_wings.polar.CD_coeff=[...
 1.056069805 -0.021238704659 -0.000294296583582 1.22574686125e-5 -1.5052491554e-7;...
 0.318887382158 -0.0221483469673 0.0020081804993 -0.000191836697659 4.95738124983e-6;...
 0.113587654491 -0.0225600491741 0.00196134677279 -7.97289712901e-5 1.33270021129e-6;...
 0.0418668616274 0.00750592441422 -0.00121380406082 0.000251471922268 -9.18914320678e-6;...
 0.279037117096 0.01123970847 0.0030967486065 -0.000251722514568 6.48011814951e-6;...
 0.645265699254 0.0231830284512 9.42314629874e-5 1.14505872671e-5 -5.85634328842e-7;...
 1.21992920806 0.0151095176246 -0.000586143729005 2.36372485792e-5 -4.67962419296e-7];
P.main_wings.near_full_hc=1.25; % 近水面满权重的最大浸深比h/c [-]；[设计暂定+CFD/水池] 借报告浸深范围选初值，不是报告提出的模态边界。
P.main_wings.deep_full_hc=3; % 深水满权重的最小浸深比h/c [-]；[设计暂定+CFD/水池] 之间三次平滑过渡，未证明h/c=3已无自由面影响。
P.main_wings.report_hc_range=[.75 1.25]; % 原报告浸深比记录 [-]；四分之一弦到静水面距离/弦长，仅供超范围诊断，不是本艇验证范围。
P.main_wings.flap.input_mode='harmonic'; % 襟翼输入解释 [文本]；harmonic: command为均值并叠加下列正弦；quasi_static: command为瞬时角，忽略动态相位，不把任意指令当幅值。
P.main_wings.flap.amplitude_deg=zeros(4,1); % 襟翼正弦摆动幅值delta_a [deg]；[工况设置] 默认0，静水固定襟翼，独立于command均值。
P.main_wings.flap.frequency_hz=ones(4,1); % 襟翼摆动频率 [Hz]；[工况设置] 暂定1Hz，幅值0时无摆动，不是报告通用最优频率。
P.main_wings.flap.phase_deg=zeros(4,1); % 襟翼正弦初相位 [deg]；[工况设置] 相对time_origin_s，与波浪不同频时不代表恒定相位差。
P.main_wings.flap.time_origin_s=0; % 四翼共同襟翼运动参考时刻 [s]；[工况设置] 绝对仿真时间，跨步不重置。
P.main_wings.flap.limit_deg=20*ones(4,1); % 襟翼最大绝对偏角 [deg]；[CAD/手测] 暂定20°，约束abs(均值)+幅值，不是已测机构能力。
P.main_wings.near.lift_scale=ones(4,1); % 近水面平均升力及暂估襟翼升力导数倍率 [-]；[CFD/水池] 暂1，不等于自由液面已无影响。
P.main_wings.near.drag_scale=ones(4,1); % 近水面平均阻力及暂估襟翼阻力导数倍率 [-]；[CFD/水池] 暂1，需对应浸深数据。
P.main_wings.near.mean_CL_offset=zeros(4,1); % 近水面平均CL相对经验静水基准的修正 [-]；[CFD/水池] 暂0，含共同作用平均值偏差。
P.main_wings.near.mean_CD_offset=zeros(4,1); % 近水面平均CD相对经验静水基准的修正 [-]；[CFD/水池] 暂0，尤其应检查襟翼摆动及波浪导致的均值变化。
P.main_wings.near.gain_Lf=nan(4,1); % 襟翼升力增益GLf [1/rad]；[CFD/水池] NaN用薄翼/有限翼低频导数暂估，填写值须匹配频率、U、h/c和几何。
P.main_wings.near.gain_Df=nan(4,1); % 襟翼阻力增益GDf [1/rad]；[CFD/水池] NaN用阻力极曲线局部导数暂估，有符号导数可转换为增益与相位。
P.main_wings.near.phase_Lf_rad=zeros(4,1); % 襟翼升力响应相位 [rad]；[CFD/水池] 暂0为准静态估计，超前正/滞后负，不是报告实测相位。
P.main_wings.near.phase_Df_rad=zeros(4,1); % 襟翼阻力响应相位 [rad]；[CFD/水池] 暂0，需随摆动频率标定。
P.main_wings.near.gain_Lw=nan(4,1); % 波浪升力增益GLw [-，按H/c归一化]；[CFD/水池] 未知用NaN，H=0跳过，近水面H>0必须填写。
P.main_wings.near.gain_Dw=nan(4,1); % 波浪阻力增益GDw [-，按H/c归一化]；[CFD/水池] 未知用NaN，不把未知误写成零响应。
P.main_wings.near.phase_Lw_rad=zeros(4,1); % 波浪升力响应相位 [rad]；[CFD/水池] 暂0，输入相位必须取当前翼片位置的入射波面。
P.main_wings.near.phase_Dw_rad=zeros(4,1); % 波浪阻力响应相位 [rad]；[CFD/水池] 暂0，需对应遭遇频率和顶/顺浪工况。
P.main_wings.near.calibrated=false; % 对应近水面工况已标定的人工记录 [-]；默认false，true也不代表整艇或深水模型完成验证。
%% 4.3 连通灌水空间与前后两台排水泵（实物尺寸未提供，几何/泵数据暂定）
% 干质量仍唯一取P.mass/P.midwing/P.fixed_prop。满舱中性只反算初始容量，不在运行中强制B=W。
% 用户确认实际为无隔板完整连通空间；口位判断采用准静态液面，质量/动量另由纵向晃荡模态计算；真实内部几何仍需CAD替换。
P.flood.enable=true; % 连通舱灌排水及质量耦合总开关 [-]；默认启用，关闭后仍按STL几何算浮力。
P.flood.preserve_dry_cg=false; % 纵向舱水动态允许重心迁移；仅关闭内部动态时可恢复旧的固定干艇重心简化。
P.flood.internal.enable=true; % Li变质量/内部运动框架及Siddall排水惯性思路的降阶扩展，总开关。
P.flood.internal.slosh_enable=true; % 无隔板连通舱纵向一模态；不计算横向晃荡和局部撞壁压力。
P.flood.internal.flow_enable=true; % 前后泵实际流量为连续状态，启停后允许短暂惯性余流。
P.flood.internal.initial_state=zeros(4,1); % [纵向模态坐标m;模态坐标速度m/s;前泵流量m³/s;后泵流量m³/s]；实际位移经舱容约束映射。
P.flood.internal.reference_center_b=nan(3,1); % 满舱基准水重心 [m，艇体系]；默认沿用旧版零折叠干艇等效重心，非实测CAD。
P.flood.internal.reference_center_user_override=false; % true时使用已录入的满舱基准水重心；false按零折叠构型派生，之后不随收放追踪。
P.flood.internal.damping_ratio=.30; % 纵向模态阻尼比 [-]，暂定待水池辨识。
P.flood.internal.maximum_mass_fraction=.80; % 矩形舱首模态质量比例上限 [-]；该水量包含在原舱水内。
P.flood.internal.fill_blend_fraction=.08; % 空/满舱附近模态质量平滑退场的容量比例 [-]，暂定。
P.flood.internal.minimum_frequency_rad_s=.4; % 极浅水频率数值下限 [rad/s]。
P.flood.internal.travel_fraction=.35; % 模态坐标软限位及实际等效质量偏移上限的舱长比例；另受当前水量的重心几何上限约束。
P.flood.internal.stop_frequency_rad_s=12; % 超过限位后立方恢复项的频率尺度 [rad/s]，暂定。
P.flood.internal.inactive_return_rad_s=4; % 无模态质量时内部记忆回零速率 [rad/s]，不产生艇体载荷。
P.flood.internal.pump_head_m=[8;8]; % 等效泵名义压头 [m水柱]，暂定；并非实测泵曲线。
P.flood.internal.pump_response_s=[.25;.25]; % 额定工况等效流量响应时间 [s]，包含未分辨的电机/水流惯性，待测。
P.flood.internal.pump_linear_loss_fraction=.5; % 线性/二次压损中线性部分的占比 [-]，暂定。
P.flood.internal.dry_flow_decay_s=.05; % 吸空后无载流量记忆衰减时间 [s]；实际喷水立即受供水限制。
P.flood.two_phase.enable=true; % 可调泵吸气降阶模型；新增19:22状态，关闭恢复原18维物理。
P.flood.two_phase.initial_state=[0;0;1;1]; % [前/后吸气影响记忆;前/后引水程度]，均为0~1；非泵腔实际储气体积。
P.flood.two_phase.background_air_fraction=[0;0]; % 吸口全浸时入口气体体积分数；待含气率测量。
P.flood.two_phase.lock_fraction=[.15;.15]; % 吸气影响达到此值时水相扬程降至0；工程试算值，非本泵失效阈值。
P.flood.two_phase.recovery_fraction=[.02;.02]; % 低于该含气影响才允许引水恢复，形成迟滞；待测。
P.flood.two_phase.head_exponent=[2;2]; % 水相扬程衰减曲线指数，待泵气液试验标定。
P.flood.two_phase.ingestion_time_s=[.15;.15]; % 吸气影响累积时间，待测。
P.flood.two_phase.purge_time_s=[1;1]; % 重新浸水运行后的排气时间，待测。
P.flood.two_phase.loss_time_s=[.25;.25]; % 气塞时引水程度衰减时间，待测。
P.flood.two_phase.reprime_time_s=[2;2]; % 排气后引水恢复时间，待测。
P.flood.two_phase.reprime_enable=[true;true]; % 暂允许重新浸水后的经验引水恢复；不能自吸且无灌泵条件时设false。
P.flood.two_phase.gas_head_scale=[1;1]; % 纯气压升相对密度缩放后的倍率，待测；不等于有自吸能力。
P.flood.two_phase.minimum_inertance_fraction=.2; % 两相惯量/电机响应相对原水相的下限，待测。
P.flood.two_phase.slosh_surface_gain=0; % 纵向模态位移到吸口液面高差的经验增益；默认0，实测后启用。
P.flood.two_phase.gas_jet_enable=true; % 将实际排出的空气动量计入喷流反作用。
% 载荷边界：仅上口自身动量忽略；两泵只要实际排水即计相对喷流，不按上口浸没关闭。
% 部分露出沿用vent.boundary_width_m和开口姿态投影平滑过渡；两泵独立启停见command.pump_front_enable/pump_rear_enable。
% 水量更新质量/惯量；主方程仅保留固定水量下的姿态水形变化率，避免忽略绝对动量通量后产生虚假减重推力。
P.flood.capacity_mode='neutral_initial'; % 容量来源 [文本]；neutral_initial按满浸排水质量-干质量反算；geometry按等效舱几何容量。
P.flood.geometry.center_b=P.geom.hull.center_b; % 等效连通舱中心 [m，艇体系]；[CAD待定] 暂借艇体包络中心，不是已测水重心。
P.flood.geometry.dimensions_m=[2.5;.35;NaN]; % 等效长宽高 [m]；[CAD待定] 长宽暂定，高度在neutral_initial模式按反算容量派生；geometry模式必须全部指定。
P.flood.capacity_m3=NaN; % 连通可容水体积 [m^3，派生]；扣除设备的实际形状尚未知，满舱中性标定不等于已提取内部CAD。
P.flood.full_displacement_m3=NaN; % STL全浸没体积 [m^3，派生]；只读取现有STL，不修改文件或浮心算法。
P.flood.full_water_mass_kg=NaN; % 满舱水质量 [kg，派生]；rho*capacity，不是固定150kg排水目标。
P.flood.initial_fill_fraction=1; % 初始舱水占容量的比例 [-，0~1]；默认水下满舱，运行中按状态更新。
P.flood.initial_water_volume_m3=NaN; % 初始水量 [m^3，派生]；capacity*initial_fill_fraction，不能每一步重新初始化。
P.flood.atmosphere_pressure_Pa=101325; % 大气压 [Pa]；[环境暂定] 用于舱内等温理想气体的低阶压力闭合。
P.flood.initial_air_pressure_Pa=101325; % 部分装水初始气体压力 [Pa]；[工况设置] 满舱无气时不参与计算。
P.flood.air_relaxation_s=.05; % 连续通气气量的松弛时间 [s]；[试验/两相CFD待定] 压力由当前气量/气相容积计算并逐渐趋近大气压，不瞬时重置。
P.flood.flow_guard_s=.02; % 水量/气量耗尽的数值保护时间 [s]；应不小于最大RK4子步的4倍，避免负水量/负气量。
P.flood.mass_rate_fd_s=1e-5; % 舱水质量矩阵全导数的中心差分时间 [s]；数值参数，包含水量和姿态变化。
P.flood.volume_tolerance_m3=1e-8; % 满舱/空舱判定体积容差 [m^3]；数值参数，不是可排残水体积。
P.flood.pressure_tolerance_Pa=1e-3; % 孔口压差的数值零容差 [Pa]；抑制气量/空隙体积相消误差被平方根流量关系放大。
P.flood.vent.position_b=zeros(3,1); % 顶部通气/进水口中心 [m，派生或CAD覆盖]；自动取等效舱中心X/Y处艇壳上表面，实际口位仍待CAD确认。
P.flood.vent.hull_top_enable=true; % 自动定位时用排水STL的局部艇壳顶部；false恢复旧等效舱顶部。positions_user_override=true时完全保留手动位置。
P.flood.vent.riser_enable=false; % 顶部通气孔沿艇体-Z升高开关；开启后升高0.8 m，关闭恢复基准口位。
P.flood.vent.riser_height_m=.8; % 通气孔升高量 [m]，沿艇体向上；不改变泵口与排水STL。
P.flood.vent.base_position_b=zeros(3,1); % 派生的未升高基准口位 [m]，用于重复应用/切换时避免累计平移。
P.flood.vent.applied_riser_height_m=0; % 上次已应用的派生平移量 [m]；非额外操纵参数。
P.flood.vent.outward_normal_b=[0;0;-1]; % 上端开口朝外单位方向 [-，艇体系]；[CAD待定] 暂朝艇体上方。
P.flood.vent.diameter_m=.10; % 上端开口等效直径 [m]；[CAD/手测待定] 暂0.10，不表示实际开口尺寸。
P.flood.vent.discharge_coefficient=.62; % 上口液体/气体孔口流量系数 [-]；[流量试验/CFD待定] 暂0.62，忽略波浪冲击与复杂两相阻塞。
P.flood.vent.counterflow_scale=.1; % 上口水气逆向交换的经验倍率 [-]；[两相CFD/灌水试验待定] 暂0.1，允许上口浸水且接触舱内空气时进水排气，不保证真实灌满时间。
P.flood.vent.boundary_width_m=.01; % 上口浸水/通气的最小平滑全宽 [m]；[边界标定暂定] 与姿态投影开口尺寸共同决定。
P.flood.pumps.pickup_positions_b=zeros(3,2); % 前/后泵吸入口 [m，3x2，派生或CAD覆盖]；不能当作舱水重心。
P.flood.pumps.outlet_positions_b=zeros(3,2); % 前/后泵排出口 [m，3x2，派生或CAD覆盖]；用于各自喷流力臂。
P.flood.pumps.outlet_directions_b=repmat([0;0;1],1,2); % 前/后泵相对出流方向 [-，3x2]；[CAD待定] 暂沿艇体向下，反作用向上。
P.flood.pumps.rated_flow_m3_s=[.005;.005]; % 前/后泵满指令有效排水流量 [m^3/s]；[用户授权暂定，待实测] 各300L/min，纯水满流量反力各约53.48N；实际流量仍由排水惯性和吸气状态决定，未标定泵曲线。
P.flood.pumps.outlet_diameters_m=[.025;.025]; % 前/后排口等效直径 [m]；等规格方案各25mm，在相同实际纯水流量下反力相等；吸空后不强制等力，CAD/台架待确认。
P.flood.pumps.pickup_diameters_m=[.025;.025]; % 前/后吸入口等效直径 [m]；[CAD/手测待定] 用于吸入口含水率，不是另一个外部通海口。
P.flood.pumps.pickup_clearance_m=.002; % 吸入口距等效舱底的高度 [m]；[CAD待定] 理想化吸水口暂取2mm，决定可吸残水。
P.flood.pumps.longitudinal_fraction=[.4;-.2]; % 两泵相对等效舱中心的纵向位置/舱长 [-]；吸口和排口均由原[.3;-.3]前移0.25m，间距仍1.5m；等力深水20s抬头工况验证，非全工况保证，CAD待定。
P.flood.positions_user_override=false; % 开口/吸口/排口位置覆盖开关 [-]；false按等效舱重算，true保留CAD/实测位置。
P.flood.source='equivalent_connected_volume_unvalidated'; % 来源记录 [文本]；等效几何、额定流量和气液闭合均待实际数据替换。
%% 4.4 滞留水基础模块（独立调用，出水边界及主积分接入留待统一设计）
P.retained_water.enable=false; % 滞留水基础计算开关 [-]；默认关闭，且未登记为主方程力项，防止缺少质量矩阵配套时只加重力。
P.retained_water.names={'hull_front','hull_middle','hull_rear'}; % 外部携水区域名称 [1xN文本]；初版前/中/后三个等效区域，可扩展至水翼/机构。
P.retained_water.positions_b=P.geom.hull.center_b+[.3*P.geom.hull.L,0,-.3*P.geom.hull.L;0,0,0;0,0,0]; % 外部携水等效作用点 [m，3xN，艇体系]；[CAD/手测待定] 暂取艇体前/中/后位置，运行时可显式传入移动位置。
P.retained_water.capacity_m3=.001*ones(3,1); % 各区最大外部携水体积 [m^3，Nx1]；[称重/两相CFD待定] 暂各1L，仅作容量保护，不代表实际携水量。
P.retained_water.initial_volume_m3=zeros(3,1); % 各区初始外部携水体积 [m^3，Nx1]；默认0，由显式初始化或后续携水边界赋值。
P.retained_water.drain_time_s=2*ones(3,1); % 各区滴落/流失的指数时间常数 [s，Nx1]；[排水试验/CFD待定] 暂2s，Qout=V/T。
P.retained_water.inflow_relative_velocity_b=zeros(3,3); % 补入外部携水的水相对作用点速度 [m/s，3xN]；[CFD待定] 暂0，实际补水时需给出入流动量。
P.retained_water.outflow_relative_velocity_b=zeros(3,3); % 滴落瞬间水相对作用点速度 [m/s，3xN]；[高速摄影/CFD待定] 暂0，不虚构喷流反推。
P.retained_water.volume_tolerance_m3=1e-10; % 外部水量非负/容量检查容差 [m^3]；仅消除浮点误差，不是实物残水。
P.retained_water.flow_guard_s=.02; % 补水接近容量时的流量保护时间 [s]；未来积分步长应不大于其1/4，避免超出容量。
%% 4.5 舱内滞留水剩余动态载荷（与原舱水共用体积，不重复重量/惯量）
P.cabin_retained.enable=false; % 内部晃荡/内壁冲击的CFD剩余载荷开关 [-]；未提供动态模型前保持关闭，不虚构已标定载荷。
P.cabin_retained.model=[]; % 动态剩余模型函数句柄： [tau_extra,zdot]=model(state,command,P,time,z,water)，力矩关于O；[两相CFD/水池待标定]。
P.cabin_retained.state_count=0; % 动态模型内部状态维数 [整数]；描述晃荡历史，不是第二份水量；由辨识模型确定。
P.cabin_retained.initial_state=zeros(0,1); % 内部动态状态初值 [模型规定单位，state_count x 1]；只在初始化时补齐，不每步重置。
P.cabin_retained.model_data=[]; % CFD辨识模型系数/数据 [模型规定单位]；参数统一放此处，不能在受力脚本猜填。
P.cabin_retained.source='CFD_or_tank_identification_pending'; % 模型及系数来源记录 [文本]；基线必须已含准静态舱水及既定泵载荷。
%% 5. 自由面、附件阻力与空气阻力
P.transition.strut_drag_enable = true; % 四根连杆分布水阻总开关 [-]；不影响连杆质量或附加质量。
P.transition.stowed_shield_enable = true; % 收起遮挡：连杆及其小尾舵不独立受流，连杆外部附加质量同时折减；中间出露比例暂用归一化展开角smoothstep，待槽体CAD校准。不遮挡主翼/双尾推，不改变实体质量。
P.transition.strut_CD_axial = 0.08; % 连杆局部x轴顺杆方向的阻力系数 [-]；对应截面积W*H，工程估计。
P.transition.strut_CD_normal_y = 1.2; % 连杆局部y向横流阻力系数 [-]；对应投影面积L*H，待标定。
P.transition.strut_CD_normal_z = 1.2; % 连杆局部z向横流阻力系数 [-]；对应投影面积L*W，待标定。
P.transition.strut_area_scale = 1; % 四根连杆阻力有效面积共同倍率 [-]；用于面积修正，不修改实体尺寸。
P.transition.motor_drag_enable = true; % 收放尾推舱体阻力开关 [-]；独立于收放推进器推力开关。
P.transition.motor_CD = 0.12; % 收放尾推舱体轴向阻力系数 [-]；沿用V12理想流线舱假设。
P.transition.motor_CD_cross = 0.12; % 收放尾推舱体横流阻力系数 [-]；投影面积使用舱长*外径。
P.transition.motor_area = pi*(0.5*P.geom.prop.housing_diameter)^2; % 收放尾推舱体轴向迎流面积 [m^2]；默认按外径圆面积派生。
P.transition.prop_immersion_enable = true; % 双推进器推力/反扭矩浸没修正开关 [-]；包括直接推力模式的浸没修正。
P.prop_loss.coefficient = 0.675; % Minsaas经验式幅值系数 [-]：beta_T=1-a*(1-b*h/R)^p；取ITTC/Smogeli所列版本，非实艇标定值。
P.prop_loss.depth_coefficient = 0.769; % Coefficient of h/R in the supplied immersion fit.
P.prop_loss.exponent = 1.258; % Minsaas经验式幂指数p [-]；含平均出入水及Wagner影响，不另乘桨盘湿面积倍率。
P.prop_loss.zero_depth_ratio = -0.48; % Minsaas零推力分支的h/R界限 [-]；该界限以下beta_T=0，仍可能有少量桨盘浸水。
P.prop_loss.full_depth_ratio = 1.3; % Minsaas无浸深损失分支的h/R界限 [-]；该界限以上beta_T=1。
P.prop_loss.torque_exponent = 0.8; % 扭矩损失beta_Q=beta_T^m的指数m [-]；沿用ITTC开桨近似，当前对转/带罩机构需台架或CFD校核。
P.hydro.directional_enable=false; % 额外艇体方向导数载荷开关 [-]；默认false，与局部阻尼分开计算。
% 方向导数矩阵的单位按[A11,A12;A21,A22]说明；v为横向速度，r为偏航角速度。
P.hydro.directional_matrix=zeros(2); % [Y;N]=A*[v;r]*|u|/Uref*浸没率的2x2矩阵；四元素单位依次为N*s/m、N*s/rad、N*s、N*m*s/rad。
P.hydro.directional_reference_speed=1; % 方向导数所用的参考纵向速度Uref [m/s]；用于|u|/Uref归一化。
P.air.enable = true; % 露出艇体空气阻力开关 [-]；按STL未浸没比例连续计算。
P.air.CD = 0.85; % 艇体等效空气阻力系数 [-]；沿用V12暂定值，未建独立风速模型。
P.air.reference_area = P.geom.hull.W*P.geom.hull.H; % 艇体空气迎流参考面积 [m^2]；默认按艇宽*艇高计算，再乘露出比例。
P.air.position_b = [0;0;0]; % 艇体等效空气阻力作用点 [m，艇体系]；用于局部速度和力矩。
% 小尾舵姿态随后杆转动，按自身位置及弦长/等效展长计算浸没率。
% 小尾舵主动操舵要求滑翔请求、前后同步完全展开及艇身跨水面；不使用旧2m/s门槛。
P.glide_tail.enable = true; % 小尾舵水动力开关 [-]；默认启用；策略不允许时回中，保留实际湿部件的被动力。
P.glide_tail.wet_lift_exponent = 1; % 小尾舵湿比例升力指数 [-]；工程初值，[CFD/水池待标定]。
P.glide_tail.wet_drag_exponent = 1; % 小尾舵湿比例阻力指数 [-]；工程初值，[CFD/水池待标定]。
P.glide_tail.fold_tolerance_rad = deg2rad(.25); % 完全展开到位角容差 [rad]；相对P.fold.delta_max，[机构手测待定]。
P.glide_tail.sync_tolerance_rad = deg2rad(.25); % 前后实际展开角一致性容差 [rad]；[机构手测待定]，不增加空档补偿策略。
P.glide_tail.mount_fraction = 0.75; % 红色小尾舵中心在后支杆上的站位：距上铰点/杆长 [-]；用户同意按图暂估75%，不是杆端外伸附件，待实测。
P.glide_tail.mount_offset_local = [0;0;0]; % 小尾舵中心相对上述站位的后支杆局部偏移 [m]；暂0，待CAD/实测。
P.glide_tail.area = 0.018; % 滑行小尾舵有效受力面积 [m^2]；暂定，独立于整片鳍的CAD面积记录。
P.glide_tail.CL_alpha = 3.2; % 滑行小尾舵侧向升力系数对有效攻角的斜率 [1/rad]；待标定。
P.glide_tail.CD0 = 0.018; % 滑行小尾舵基准阻力系数 [-]；用于CD0+induced_drag_factor*CY^2。
P.glide_tail.CY_max = 0.80; % 滑行小尾舵侧向升力系数CY的绝对值上限 [-]。
P.glide_tail.induced_drag_factor = 0.10; % 滑行小尾舵诱导阻力项CY^2的系数 [-]；待标定。
P.glide_tail.delta_limit = deg2rad(25); % 滑行小尾舵指令偏角绝对值上限 [rad]。
P.glide_tail.axis_b = [1;0;0]; % 滑行小尾舵零位转轴方向 [-]；垂直尾舵为艇体系，小尾舵使用后机构局部基准并随其旋转。
P.glide_tail.chord0_b = [0;0;-1]; % 滑行小尾舵零偏角弦向单位方向 [-]；与axis_b共同确定舵面受流平面。
P.glide_tail.chord = 0.10; % 滑行小尾舵弦长 [m]；用于自由面修正和浸没包络。
P.surface.enable=true; % 受力分支的局部浸没/自由面修正开关 [-]；基础STL浮力和已保留MA仍按实际几何计算。
P.surface.foil_integration_enable=true; % 固定侧翼分布湿面积积分开关 [-]；false退回V12单点受力分支，不接通主翼旧受力。
P.surface.foil_empirical_enable=true; % 侧翼积分分支的经验自由面极曲线修正开关 [-]；不控制基础浮力。
P.surface.foil_strip_velocity_variation_limit=.10; % 侧翼旋转来流相对变化上限 [-]；超过则恢复精细积分。
P.surface.foil_strip_enable=true; % V14固定侧翼解析湿面积/形心与条带载荷开关；false恢复原积分。
P.surface.foil_quadrature_subdivisions=2; % 侧翼弦向/展向积分的基础分段数 [整数，1~12]；条带模式弦向取该值、展向取其2倍；精细模式自由面附近加密。
P.surface.foil_depth_coefficient=20; % 侧翼经验自由面升力深度修正系数k [-]；用于KB=(k*mu^2+1)/(k*mu^2+2)。
P.surface.foil_wave_drag_scale=1; % 侧翼经验自由面兴波阻力倍率 [-]；0关闭该附加波阻项。
P.env.rho_air=1.225; % 空气密度 [kg/m^3]；用于艇体露出部分的空气阻力。
P.unified.near_surface_drag_depth=.40; % 侧翼深水阻力关闭时、近自由面恢复阻力的无量纲深度尺度 [-，以mu=H/chord计]。
P.midwing.area_each=P.geom.midwing.span*P.geom.midwing.chord; % 单片固定侧翼有效受力面积 [m^2]；默认=单侧展长*弦长。
P.midwing.area_each_user_override=false; % 侧翼面积覆盖开关 [-]；true使用手动面积，false按尺寸自动重算。
P.transition.motor_area_user_override=false; % 收放尾推轴向阻力面积覆盖开关 [-]；true保留motor_area，false按外径重算。
P.air.reference_area_user_override=false; % 空气参考面积覆盖开关 [-]；true保留手动值，false按艇宽*艇高重算。
P.test.vertical_disturbance.enable=false; % 默认关闭外加垂向扰动，观察自然排水与浮态；true按下方幅值/周期开启试验。
P.test.vertical_disturbance.amplitude_N=600; % 惯性系Z向正弦力峰值 [N]；保留当前强扰动试验设置，enable=false时不施加。
P.test.vertical_disturbance.period_s=1; % 扰动周期 [s]；按绝对仿真时间连续计算，不在采样步重置相位。
P.test.vertical_disturbance.phase_deg=0; % 初相位 [deg]；默认从零力平滑开始，正力为向下。
P.test.external_wrench_b=zeros(6,1); % 试验外载荷 [X;Y;Z;K;M;N]，艇体系且关于O；前三项N、后三项N*m，默认零。
%% 6. 方程入口与按机构登记的外部载荷
P.dynamics.matrix_model=@auv_6dof_matrices; % 基本矩阵计算函数句柄 [-]；默认按当前构型调用auv_6dof_matrices组装惯性。
P.dynamics.mass_matrix=[]; % 可选固定6x6质量矩阵覆盖；空表示使用matrix_model，平移块kg、耦合块kg*m、转动块kg*m^2。
P.dynamics.coriolis_model=[]; % 固定mass_matrix模式下的可选科氏矩阵回调 [-]；空表示该模式C=0，默认构型模式另算CRB/CA。
P.dynamics.force_model=@auv_force_moment; % 外部机构载荷汇总函数句柄 [-]；默认调用auv_force_moment。
% 每类机构一个脚本；同机构内部逐个部件计算并汇总，保留分项诊断。
P.dynamics.force_terms=struct('name',{'buoyancy','gravity','pistons','propellers','hull_damping','struts','side_wings','main_wings','internal_pump','rudders','air_drag','external','cabin_retained'},... % 每机构登记一次；舱内滞留水仅补CFD剩余动态项，不叠加完整舱水反力。
    'model',{@auv_force_buoyancy,@auv_force_gravity,@auv_force_pistons,@auv_force_propellers,@auv_force_hull_damping,@auv_force_struts,@auv_force_side_wings,@auv_force_main_wings,@auv_force_internal_pump,@auv_force_rudders,@auv_force_air_drag,@auv_force_external,@auv_force_retained_water});
if nargin>0
 % 旧会话的已移除字段先迁移；其他未知参数仍由合并入口拒绝。
 overrides=auv_prune_legacy_parameters(overrides);
 P=merge_parameters(P,overrides);
end
for prop_name={'prop','fixed_prop'}
 q=P.(prop_name{1});
 validateattributes(q.empirical_enable,{'numeric','logical'},{'scalar','binary'});
 P.(prop_name{1}).empirical_enable=logical(q.empirical_enable);
 validateattributes(q.advance_fit.enable,{'numeric','logical'},{'scalar','binary'});
 P.(prop_name{1}).advance_fit.enable=logical(q.advance_fit.enable);
 validateattributes(q.advance_fit.linear_loss,{'numeric'},{'scalar','real','finite','nonnegative'});
 validateattributes(q.advance_fit.quadratic_loss,{'numeric'},{'scalar','real','finite','nonnegative'});
 for flag_name={'enable','normalize_bollard_enable'}
  validateattributes(q.lmodel.(flag_name{1}),{'numeric','logical'},{'scalar','binary'});
  P.(prop_name{1}).lmodel.(flag_name{1})=logical(q.lmodel.(flag_name{1}));
 end
 validateattributes(q.lmodel.pitch_deg,{'numeric'},{'scalar','real','finite','>=',5,'<=',80});
 validateattributes(q.lmodel.CL_max,{'numeric'},{'scalar','real','finite','positive'});
 validateattributes(q.lmodel.CD_min,{'numeric'},{'scalar','real','finite','nonnegative'});
 validateattributes(q.lmodel.CD_max,{'numeric'},{'scalar','real','finite','>=',q.lmodel.CD_min});
 validateattributes(q.lmodel.lift_offset_deg,{'numeric'},{'scalar','real','finite'});
 validateattributes(q.lmodel.drag_offset_deg,{'numeric'},{'scalar','real','finite'});
 if q.empirical_enable && q.lmodel.enable && q.lmodel.normalize_bollard_enable
  theta=deg2rad(q.lmodel.pitch_deg);
  cl_static=q.lmodel.CL_max*sin(2*(theta-deg2rad(q.lmodel.lift_offset_deg)));
  cd_static=q.lmodel.CD_min+(q.lmodel.CD_max-q.lmodel.CD_min)*sin(theta-deg2rad(q.lmodel.drag_offset_deg))^2;
  assert(cl_static>1e-8 && cd_static>1e-8,'V14:LModelNormalization',...
   'L-model静水升阻力必须为正才能归一化；请检查桨叶角、偏移和幅值。');
 end
 validateattributes(q.empirical_pitch_deg,{'numeric'},{'scalar','real','finite','>=',5,'<=',80});
 validateattributes(q.empirical_drag_floor_fraction,{'numeric'},{'scalar','real','finite','>=',0,'<=',1});
 validateattributes(q.wake_fraction,{'numeric'},{'scalar','real','finite','>=',0,'<',1});
 for positive_name={'KT0','KQ0','thrust_scale','torque_scale'}
  validateattributes(q.(positive_name{1}),{'numeric'},{'scalar','real','finite','positive'});
 end
 validateattributes(q.oblique_inflow_factor,{'numeric'},{'scalar','real','finite','nonnegative'});
 validateattributes(q.reverse_efficiency,{'numeric'},{'scalar','real','finite','>=',0,'<=',1});
 validateattributes(q.T_min,{'numeric'},{'scalar','real','finite','<=',0});
 validateattributes(q.T_max,{'numeric'},{'scalar','real','finite','>=',0});
end
validateattributes(P.test.vertical_disturbance.enable,{'numeric','logical'},{'scalar','binary'});
P.test.vertical_disturbance.enable=logical(P.test.vertical_disturbance.enable);
validateattributes(P.test.vertical_disturbance.amplitude_N,{'numeric'},{'scalar','real','finite','nonnegative'});
validateattributes(P.test.vertical_disturbance.period_s,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(P.test.vertical_disturbance.phase_deg,{'numeric'},{'scalar','real','finite'});
validateattributes(P.midwing.rotation.enable,{'logical','numeric'},{'scalar','real','finite','binary'});
for rotation_field={'trim_deg','min_deg','max_deg'}
    rotation_name=rotation_field{1};
    validateattributes(P.midwing.rotation.(rotation_name),{'numeric'},{'numel',2,'real','finite'});
    rotation_value=P.midwing.rotation.(rotation_name);
    P.midwing.rotation.(rotation_name)=rotation_value(:);
end
assert(all(P.midwing.rotation.min_deg<=0 & P.midwing.rotation.max_deg>=0),...
    'V14:SideWingLimits','侧翼转角增量限位必须包含零位。');
validateattributes(P.geom.main_wing_installation_deg,{'numeric'},{'real','finite','numel',4});
P.geom.main_wing_installation_deg=P.geom.main_wing_installation_deg(:);
% 机构硬限位；旧会话中保存的55°上限同步收紧到50°。
P.fold.delta_max=min(P.fold.delta_max,deg2rad(50));
P=auv_prop_pair_layout(P);
P=auv_dynamics_parameters(P);
validateattributes(P.cabin_retained.enable,{'numeric','logical'},{'scalar','binary'});
validateattributes(P.cabin_retained.state_count,{'numeric'},{'scalar','integer','nonnegative'});
validateattributes(P.cabin_retained.initial_state,{'numeric'},{'real','finite'});
assert(numel(P.cabin_retained.initial_state)==P.cabin_retained.state_count,'V14:CabinModel','内部模型初态维数不匹配。');
if P.cabin_retained.enable
    assert(P.flood.enable && isa(P.cabin_retained.model,'function_handle'),...
        'V14:CabinModel','启用内部剩余载荷前须保留原灌排水并提供CFD/试验动态模型函数。');
end
for name={'rudder','glide_tail'}
    for exponent={'wet_lift_exponent','wet_drag_exponent'}
        validateattributes(P.(name{1}).(exponent{1}),{'numeric'},{'scalar','real','finite','positive'});
    end
end
validateattributes(P.glide_tail.fold_tolerance_rad,{'numeric'},{'scalar','real','finite','nonnegative'});
validateattributes(P.glide_tail.sync_tolerance_rad,{'numeric'},{'scalar','real','finite','nonnegative'});
validateattributes(P.glide_tail.mount_fraction,{'numeric'},{'scalar','real','finite','>=',0,'<=',1});
validateattributes(P.glide_tail.mount_offset_local,{'numeric'},{'real','finite','numel',3});
P.glide_tail.mount_offset_local=P.glide_tail.mount_offset_local(:);
validateattributes(P.transition.stowed_shield_enable,{'numeric','logical'},{'scalar','binary'});
validateattributes(P.piston.stroke_max_m,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(P.piston.max_force_N,{'numeric'},{'scalar','real','finite','nonnegative'});
validateattributes(P.piston.emerged_fraction_cutoff,{'numeric'},{'scalar','real','finite','>',0,'<=',1});
validateattributes(P.piston.cylinder_length_m,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(P.piston.cylinder_diameter_m,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(P.piston.front_position_b,{'numeric'},{'numel',3,'real','finite'});
validateattributes(P.piston.rear_position_b,{'numeric'},{'numel',3,'real','finite'});
P.piston.front_position_b=P.piston.front_position_b(:); % 前活塞等效浮力作用点及显示中心的艇体系坐标 [m]；用于r×F。
P.piston.rear_position_b=P.piston.rear_position_b(:); % 后活塞等效浮力作用点及显示中心的艇体系坐标 [m]；用于r×F。
validateattributes(P.env.rho,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(P.env.g,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(P.buoy.waterline_depth,{'numeric'},{'scalar','real','finite'});
validateattributes(P.buoy.lookup_enable,{'logical','numeric'},{'scalar','binary'});
validateattributes(P.model.exact_acceleration_enable,{'logical','numeric'},{'scalar','binary'});
validateattributes(P.model.compiled_kernels_enable,{'logical','numeric'},{'scalar','binary'});
validateattributes(P.model.gui_refresh_period_s,{'numeric'},{'scalar','real','finite','>=',.03});
validateattributes(P.model.gui_animation_period_s,{'numeric'},{'scalar','real','finite','>=',.02,'<=',1});
validateattributes(P.model.initial_depth_m,{'numeric'},{'scalar','real','finite'});
validateattributes(P.buoy.lookup_boundary_blend_deg,{'numeric'},{'scalar','real','finite','nonnegative'});
assert(any(strcmp(P.buoy.lookup_outside_policy,{'mesh','error'})),'V14:LookupPolicy','未知浮力表外策略。');
end
function P=merge_parameters(P,overrides)
assert(isstruct(overrides) && isscalar(overrides),'V14:Parameters','参数必须为标量结构体。');
names=fieldnames(overrides);
for j=1:numel(names)
    n=names{j};
    assert(isfield(P,n),'V14:UnknownParameter','V14未定义参数：%s',n);
    if strcmp(n,'force_terms'),P.(n)=overrides.(n);
    elseif isstruct(P.(n)),P.(n)=merge_parameters(P.(n),overrides.(n));
    else,P.(n)=overrides.(n);end
end
end
