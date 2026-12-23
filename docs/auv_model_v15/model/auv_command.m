function command=auv_command(input)
% 按机构输入：推进器、活塞与舵沿用V12；四片主翼使用独立后缘襟翼指令。
% 主翼固定安装角仅由P.geom.main_wing_installation_deg设置。
% foil_incidence_deg、glide_deploy、mode仅保留旧会话/数值通信ABI兼容，不参与物理计算或GUI操纵。
% fixed_prop_rpm保留历史字段名，现指随机构运动的上尾推；folding_prop_rpm指下尾推。
% main_flap_deg顺序为前左/前右/后左/后右，单位deg，向下为正。
% side_wing_rotation_deg为中部左/右侧翼整片转角增量[deg]，绕各自局部+y展向轴，正角前缘抬起。
% 原安装角保留；增量与P.midwing.rotation.trim_deg相加后由总参数限幅，准静态给定构型。
% pump_front_enable/pump_rear_enable为前后独立启停接口[0/1]；pump_front/pump_rear为0~1流量指令。
% 无水边界只关闭实际排水，不重写请求指令；有水恢复后仍按当前启停与流量指令计算。
% harmonic模式为delta_0均值；quasi_static模式为瞬时delta(t)，模式/幅值/频率等统一见P.main_wings.flap。
command=struct('fold_front_deg',0,'fold_rear_deg',0,'folding_prop_rpm',0,...
    'rudder_deg',0,'foil_incidence_deg',zeros(4,1),'fixed_prop_rpm',0,...
    'glide_deploy',0,'glide_rudder_deg',0,'piston_front_m',0,'piston_rear_m',0,...
    'main_flap_deg',zeros(4,1),'side_wing_rotation_deg',zeros(2,1),...
    'pump_front',0,'pump_rear',0,'pump_front_enable',1,'pump_rear_enable',1,'mode','surface');
if nargin==0,return;end
assert(isstruct(input) && isscalar(input),'V14:Command','操纵输入必须为标量结构体。');
fields=fieldnames(input);
for j=1:numel(fields)
    name=fields{j};
    assert(isfield(command,name),'V14:UnknownCommand','未定义操纵输入：%s',name);
    command.(name)=input.(name);
end
names=fieldnames(command);
for j=1:numel(names)
    n=names{j};if strcmp(n,'mode'),continue;end
    if any(strcmp(n,{'foil_incidence_deg','main_flap_deg'})),count=4;
    elseif strcmp(n,'side_wing_rotation_deg'),count=2;else,count=1;end
    if any(strcmp(n,{'pump_front_enable','pump_rear_enable'}))
        validateattributes(command.(n),{'numeric','logical'},{'real','finite','numel',count});
    else
        validateattributes(command.(n),{'numeric'},{'real','finite','numel',count});
    end
end
command.foil_incidence_deg=command.foil_incidence_deg(:);
command.main_flap_deg=command.main_flap_deg(:);
command.side_wing_rotation_deg=command.side_wing_rotation_deg(:);
command.pump_front_enable=double(command.pump_front_enable);
command.pump_rear_enable=double(command.pump_rear_enable);
assert(all([command.pump_front command.pump_rear]>=0 & [command.pump_front command.pump_rear]<=1),...
    'V14:PumpCommand','前后泵流量指令范围为0~1。');
assert(all([command.pump_front_enable command.pump_rear_enable]==0 | ...
    [command.pump_front_enable command.pump_rear_enable]==1),...
    'V14:PumpEnable','前后泵启停接口只能为0或1。');
assert(any(strcmp(command.mode,{'surface','underwater'})),'V14:Mode','无效场景标签。');
assert(all([command.fold_front_deg command.fold_rear_deg]>=0) && ...
    all([command.fold_front_deg command.fold_rear_deg]<=50),'V14:FoldRange','折叠角范围为0–50度。');
% 与其他机构相同：此处校验请求，实际行程由P.piston.stroke_max_m限幅。
assert(all([command.piston_front_m command.piston_rear_m]>=0),...
    'V14:PistonRange','活塞请求行程必须非负，实际行程由总参数限制。');
end
