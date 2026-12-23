#!/usr/bin/env python3
"""Generate offline MCU/NX golden frames and exact command templates. No network."""

from pathlib import Path
import argparse
import json
import math
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from device_io.mcu_gateway import PACKET_TYPES, SCHEMAS, SIZES, encode_body, encode_frame


def examples():
    result = {}
    for name, typ in PACKET_TYPES.items():
        body = {}
        for field, fmt in SCHEMAS[name]:
            count = int(fmt[:-1] or 1)
            value = (
                math.nan
                if fmt[-1] == 'f'
                else 255 if name.endswith('_tx') or field.endswith(('_state', '_request')) else 0
            )
            body[field] = [value] * count if count > 1 else value
        if name == 'mcu_a_rx':
            body.update(depth_m=1.25, depth_valid=1, temperature_c=25.0)
            body['front_buoy_motion_state'] = 255
            body['rear_buoy_motion_state'] = 255
        if name == 'mcu_b_rx':
            body.update(power_state=[255] * 7, overcurrent_alarm=[255] * 8, leak_state=255)
        if name == 'mcu_b_tx':
            body.update(
                power_request=[0] * 7,
                emergency_stop_request=255,
                release_request=0,
                release_request_id=0,
            )
        packet = encode_frame(name, encode_body(name, body))
        jsonbody = {
            k: (
                [None if isinstance(v, float) and math.isnan(v) else v for v in value]
                if isinstance(value, list)
                else None if isinstance(value, float) and math.isnan(value) else value
            )
            for k, value in body.items()
        }
        offset = 0
        layout = []
        for field, fmt in SCHEMAS[name]:
            length = struct.calcsize('<' + fmt)
            layout.append(dict(field=field, offset=offset, format=fmt, bytes=length))
            offset += length
        result[name] = dict(
            type_hex=f'{typ:02X}',
            body_length=SIZES[name],
            frame_length=len(packet),
            body=jsonbody,
            frame_hex=packet.hex(' ').upper(),
            layout=layout,
        )
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output')
    args = parser.parse_args()
    text = json.dumps(examples(), ensure_ascii=False, allow_nan=False, indent=2)
    if args.output:
        Path(args.output).write_text(text + '\n')
    else:
        print(text)
