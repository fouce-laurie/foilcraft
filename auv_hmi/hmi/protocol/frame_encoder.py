"""PC → Jetson, V1.1 64 字节遥控帧。字节范围按协议从 1 起算。"""

FRAME_SIZE = 64
T1, T2, T3, T4 = TELEMETRY_KINDS = (0x90, 0x91, 0x92, 0x93)
POINT_SIZE, POINTS_PER_PAGE = 6, 9
PARAM_SIZE = 31
EMPTY_PARAMS = bytes(PARAM_SIZE)
BENCH_AXES = (0x80,) * 4
SWITCH_CODES = range(0x60, 0x7A)
MISSION_ROUTE_CODE = 0x38
COMBO_CODES = range(0x20, MISSION_ROUTE_CODE + 1)
# Tables 25–28: P30=FF is a query, all other request octets must be zero.
CONFIG_QUERY_FLAG = 0xFF
CONFIG_QUERY_PARAMS = bytes(29) + bytes((CONFIG_QUERY_FLAG, 0))
CONFIG_READBACK_WIDTH = {0x24: 3, 0x25: 2, 0x26: 3, 0x32: 1}


def crc16(data):
    """CRC-16/MODBUS (init FFFF, reflected polynomial A001, xorout 0)."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xA001 if crc & 1 else 0)
    return crc


def octets(values, length, label):
    if not isinstance(values, (bytes, bytearray, tuple, list, memoryview)):
        raise ValueError(f'{label}需要 {length} 字节')
    if len(values) != length or any(type(v) is not int or not 0 <= v <= 255 for v in values):
        raise ValueError(f'{label}需要 {length} 个 0～255 的整数')
    return bytes(values)


def validate_control_fields(switch_code, combo_code, params):
    if switch_code and (switch_code not in SWITCH_CODES or combo_code):
        raise ValueError('开关功能码无效或两类指令同时有效')
    if combo_code and combo_code not in COMBO_CODES:
        raise ValueError('未知组合功能码')
    if combo_code == MISSION_ROUTE_CODE and (not params[0] or any(params[1:])):
        raise ValueError('任务航线给定需要 1～255 的航线号，其余注入字节应为零')
    if not combo_code and any(params):
        raise ValueError('空闲帧和开关帧的参数区应为零')
    if combo_code in CONFIG_READBACK_WIDTH and params[29] and params != CONFIG_QUERY_PARAMS:
        raise ValueError('配置指令 P30 为 00H，查询时 P30 为 FFH 且其余参数应为零')
    if combo_code in (0x24, 0x25, 0x26) and params[0] not in (0, 1):
        raise ValueError('保护使能位只接受 00H 或 01H')


def encode_control(counter, axes, *, switch_code=0, combo_code=0, params=EMPTY_PARAMS):
    header = octets((counter, switch_code, combo_code), 3, '循环码和功能码')
    payload = octets(params, PARAM_SIZE, '组合参数')
    validate_control_fields(switch_code, combo_code, payload)
    frame = bytearray(FRAME_SIZE)
    frame[:3] = bytes((0xEB, 0x90, header[0]))
    frame[3:7] = octets(axes, 4, '摇杆轴')
    frame[7:9] = header[1:]
    frame[9:40] = payload
    frame[40:42] = crc16(frame[1:40]).to_bytes(2, 'little')
    return bytes(frame)


def encode_command(counter, axes, code, params=EMPTY_PARAMS):
    """Use code=0 for axes/heartbeat only."""
    if code in SWITCH_CODES:
        return encode_control(counter, axes, switch_code=code, params=params)
    return encode_control(counter, axes, combo_code=code, params=params)


def encode_telemetry(kind, counter, payload):
    """Build a downlink frame from B04–B62 for a bench peer or a recorded sample."""
    if kind not in TELEMETRY_KINDS:
        raise ValueError('未知遥测帧头')
    body = octets((0xEB, kind, counter), 3, '帧头和循环码') + octets(payload, 59, '遥测载荷')
    return body + crc16(body).to_bytes(2, 'little')


def encode_path_frame(counter, sequence, total, points, *, sequence_base):
    """EB 93. sequence is B04. Each item contains six encoded N/E/D bytes."""
    if (type(sequence_base) is not int or sequence_base not in (0, 1)
            or type(sequence) is not int or type(total) is not int
            or not 0 <= sequence - sequence_base < total <= 255):
        raise ValueError('路径分包序号或总包数无效')
    slots = tuple(points)
    if len(slots) > POINTS_PER_PAGE:
        raise ValueError('一包最多 9 个路径点')
    payload = bytearray(59)
    payload[:3] = bytes((sequence, total, len(slots)))
    payload[3:3 + POINT_SIZE * len(slots)] = b''.join(octets(p, POINT_SIZE, '路径点') for p in slots)
    return encode_telemetry(T4, counter, payload)
