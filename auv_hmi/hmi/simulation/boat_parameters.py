"""Decode the engineering settings sent by Profile.parameters using the same P slots."""

from hmi.protocol.parameters import DIRECTIONS, NUMERIC


def actual_field(target):
    name = target.removeprefix('target_')
    return 'actual_' + name if name.startswith('servo_') or name == 'level' else name


def decode_settings(profile, group, params):
    def option(byte, choices):
        if byte >= len(choices):
            raise ValueError(f'{group} 选项值 {byte} 无效')
        return choices[byte]

    # The boat retains the complete wire payload in configs even without engineering scales.
    values = {}
    for editor, pos, width in NUMERIC.get(group, ()):
        rule = profile.control_rule(editor)
        if rule is not None:
            values[editor] = rule.decode(params[pos - 1:pos - 1 + width])
    if group == 'Drainage':
        values['comboDrainageDirection'] = option(params[0], ('排水', '进水'))
    elif group.endswith('Protection'):
        values['combo' + group + 'Enabled'] = option(params[0], ('禁用', '启用'))
    elif group == 'Deployment':
        values['comboDeploymentMode'] = option(params[0], ('自动', '手动'))
        if params[0] == 1:
            values['comboDeploymentDirection'] = option(params[1], ('正转', '反转'))
        else:
            rule = profile.control_rule('editDeploymentAngle')
            if rule is not None:
                values['editDeploymentAngle'] = rule.decode(params[1])
    elif group == 'ConfigurationChange':
        values['comboConfigurationChangeTransition'] = option(params[0], DIRECTIONS)
    elif group not in NUMERIC:
        raise ValueError(f'模拟艇暂未支持 {group} 参数配置')
    return values
