"""Map a simulated device query to the feedback used by the overview screen."""
from math import isclose

from hmi.application.tuning_device import TuningReply
from hmi.simulation.fields import SERVO_PARTS
from hmi.protocol.parameters import TARGETS


# Raw telemetry units match the tuning form. In particular, speed is m/s here.
OVERVIEW = {
    'Depth': {'editDepthSetpoint': 'depth'},
    'Speed': {'editSpeedLongitudinal': 'speed'},
    'Heading': {'editHeadingSetpoint': 'heading'},
    'NavigationMode': {'editNavigationModeLongitude': 'longitude', 'editNavigationModeLatitude': 'latitude'},
    'TimeoutProtection': {'editTimeoutProtectionThreshold': 'timeout'},
    'AttitudeProtection': {'editAttitudeProtectionPitch': 'pitch_limit', 'editAttitudeProtectionRoll': 'roll_limit'},
    'PropulsorSpeed': {'editPropulsorSpeedPropulsor1': 'rpm_front', 'editPropulsorSpeedPropulsor2': 'rpm_rear'},
}

# These are device-reported settings, rather than sensor readings. Retain only
# fields the simulator has explicitly received, never schema defaults.
CONFIG_FIELDS = {
    'Drainage': ('comboDrainageDirection', 'editDrainageTargetLevel', 'editDrainageSpeed'),
    'Deployment': ('comboDeploymentMode', 'comboDeploymentDirection'),
    'DepthProtection': ('comboDepthProtectionEnabled', 'editDepthProtectionLevel1', 'editDepthProtectionLevel2'),
    'TimeoutProtection': ('comboTimeoutProtectionEnabled',),
    'AttitudeProtection': ('comboAttitudeProtectionEnabled',),
    'NavigationMode': ('comboNavigationModeMode',),
    'DriveMode': ('comboDriveModeMode',),
}


def command_measurements(group, values):
    """Steady-state simulation for supplied engineering values with a measured channel."""
    mapping = OVERVIEW.get(group, {})
    if group == 'ServoAngles':
        mapping = {f'editServoAnglesServo{i}': part for i, part in enumerate(SERVO_PARTS, 1)}
    elif group == 'Buoyancy':
        mapping = {'editBuoyancyParam1': 'volume_forward', 'editBuoyancyParam2': 'volume_aft'}
    elif group == 'Deployment' and values.get('comboDeploymentMode') == '自动' and 'editDeploymentAngle' in values:
        return dict.fromkeys(('forward_deployment', 'aft_deployment'), values['editDeploymentAngle'])
    elif group == 'ConfigurationChange' and 'comboConfigurationChangeTransition' in values:
        start, end = values['comboConfigurationChangeTransition'].split(' → ')
        return {'mode': {'current': start, 'target': end}}
    return {channel: values[field] for field, channel in mapping.items() if field in values}


def deployment_feedback(values, parts):
    if values.get('comboDeploymentMode') == '手动':
        return ''
    values.pop('comboDeploymentDirection', None)
    angles = {side: parts[f'{side}_deployment'][0] for side in ('forward', 'aft') if f'{side}_deployment' in parts}
    if len(angles) == 2 and isclose(angles['forward'], angles['aft'], rel_tol=0, abs_tol=1e-6):
        values['editDeploymentAngle'] = angles['forward']
        return ''
    if angles:
        def reading(side):
            return f'{angles[side]:g}°' if side in angles else '待接收'
        return f'收放实测　前 {reading("forward")}　后 {reading("aft")}'
    return ''


def feedback_reply(group, state, reported):
    values = dict(reported)
    detail = ''
    if group in TARGETS:
        fields = TARGETS[group][1]
        result = {editor: state.overview[key] for editor, key in fields.items()
                  if state is not None and state.overview.get(key) is not None}
        return TuningReply(values=result, detail='已回填艇端目标' if result else '等待该组艇端目标遥测')
    if state is not None:
        overview = state.overview
        for field, key in OVERVIEW.get(group, {}).items():
            if overview.get(key) is not None:
                values[field] = overview[key]
        if group == 'NavigationMode' and state.position is not None:
            values.setdefault('editNavigationModeLongitude', state.position[0])
            values.setdefault('editNavigationModeLatitude', state.position[1])
        if group == 'Deployment':
            detail = deployment_feedback(values, state.parts)
        elif group == 'ConfigurationChange' and 'mode' in overview:
            mode = overview['mode']
            if 'target' in mode:
                values['comboConfigurationChangeTransition'] = f'{mode["current"]} → {mode["target"]}'
            else:
                detail = f'当前模态为{mode["current"]}，构型稳定'
    if not values and not detail:
        detail = '等待该组遥测'
    return TuningReply(values=values, detail=detail)
