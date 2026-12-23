"""逐帧核验 run_hmi_v11_route.py --fresh --verify 生成的连续试验。"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import struct


def crc16(data):
    value = 0xffff
    for octet in data:
        value ^= octet
        for _ in range(8):
            value = (value >> 1) ^ (0xa001 if value & 1 else 0)
    return value


def audit(folder):
    counts = Counter()
    sent, replies = [], []
    tags, tokens, saved = [], set(), set()
    latest = {}
    progress, previous, mission_id = [], None, None
    for number, line in enumerate((folder/'timeline.jsonl').read_text().splitlines(), 1):
        item = json.loads(line)
        event = item['event']
        if event in ('rx', 'tx'):
            raw = bytes.fromhex(item['raw'])
            assert len(raw) == 64 and raw[0] == 0xeb, number
            counts[f'{event} EB{raw[1]:02X}'] += 1
            if event == 'tx':
                assert raw[1] == 0x90 and item['written'] == 64, number
                assert crc16(raw[1:40]) == int.from_bytes(raw[40:42], 'little'), number
                code = raw[7] or raw[8]
                if code:
                    sent.append((code, raw[9:40]))
                if code == 0x62:
                    lon, lat = struct.unpack_from('<dd', latest[0x90], 3)
                    assert max(abs(lon), abs(lat)) <= .0001 and all(map(math.isfinite, (lon, lat))), number
                    assert latest[0x91][54] & 1, number
                    print('62H 前定位有效', lon, lat)
            else:
                assert crc16(raw[:62]) == int.from_bytes(raw[62:], 'little'), number
                latest[raw[1]] = raw
                if raw[1] == 0x92:
                    assert raw[35:38] != b'FC!', number
                    if raw[3]:
                        replies.append((raw[3], raw[4:35]))
                        assert replies == sent, number
        elif event == 'saved':
            key = (item['tag'], item['screen'])
            assert (folder/f'{key[0]}-{key[1]}.png').read_bytes()[:8] == b'\x89PNG\r\n\x1a\n', number
            saved.add(key)
        elif event == 'screens':
            tags.append(item['tag'])
            print('三屏', item['tag'], item['header'], item['rendered'])
        elif event == 'sample':
            bridge, mission = item['bridge'], item['mission']
            tag = item['tag']
            mode = item['mode']['state']
            index = mission['current_index']
            if tag.endswith(('True','False')):
                code = replies[-1][0]
                assert code == 0x6b+2*(len(tokens)//2)-len(tokens)%2, number
                assert bridge['power_state'][(code-0x6a)//2] == (code%2 == 0), number
                assert bridge['power_token'] and bridge['power_token'] not in tokens, number
                tokens.add(bridge['power_token'])
            if tag == 'route':
                assert all(bridge['power_state']) and not bridge['emergency_stop'], number
                mission_id = mission_id or mission['mission_id']
                assert mission_id == mission['mission_id'] and mission_id.startswith('hmi-v11-'), number
                if not progress or progress[-1] != index:
                    progress.append(index)
            state = (mode, mission['phase'], index)
            if state != previous:
                print(f"{bridge['model_time']:.2f} s", *state)
                previous = state
            if tag == 'T6':
                assert state == ('S1', 'T6', 3) and item['progress'] == [1,3,3,0,6], number
            if tag == 'S6':
                assert mode == 'S6' and bridge['emergency_stop'] and latest[0x91][51] & 1, number
    assert progress == [0,1,2,3] and len(tokens) == 16
    assert sent == replies and [c for c, _ in sent[16:]] == [0x2c]*3+[0x38,0x62,0x61]
    assert tags == ['S1','S2','S3','S4','S5','T6','S6']
    assert saved == {(tag, i) for tag in tags for i in (1,2,3)}
    print('CRC 通过', sum(counts.values()), dict(counts))
    print('指令与参数回显', len(replies), '电源回读', len(tokens), '截图', len(saved))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    if not __debug__:
        parser.error('核验不能使用 python -O')
    audit(parser.parse_args().folder)
