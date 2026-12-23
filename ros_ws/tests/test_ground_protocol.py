"""V0.9test 字节边界、CRC 标准向量、坏帧重同步与协议冲突。"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src' / 'onboard_system'))
from device_io.ground_link import ControlStream, crc16, decode_control
from onboard_system.ground_link_gateway import command_disposition


def make_frame(cycle=0, switch=0x69, combination=0x23, profile='crc16_modbus'):
    data = bytearray(64)
    data[:11] = bytes([0xeb, 0x90, 0x11, 3, cycle, 1, 2, 3, 4, switch, combination])
    data[11:42] = bytes(range(31))
    data[42:44] = crc16(data[1:42], profile).to_bytes(2, 'little')
    return bytes(data)


class ProtocolTest(unittest.TestCase):
    def test_known_crc_vectors(self):
        self.assertEqual(crc16(b'123456789', 'crc16_modbus'), 0x4b37)
        self.assertEqual(crc16(b'123456789', 'crc16_ccitt_false'), 0x29b1)
        with self.assertRaises(ValueError):
            decode_control(make_frame(), '')

    def test_offsets_and_crc_coverage(self):
        raw = make_frame(cycle=255)
        frame = decode_control(raw, 'crc16_modbus')
        self.assertEqual((frame.mode, frame.cycle, frame.joystick), (3, 255, (1, 2, 3, 4)))
        self.assertEqual((frame.switch, frame.combination), (0x69, 0x23))
        self.assertEqual(frame.injection, bytes(range(31)))
        for offset in (1, 3, 11, 41, 42, 43):
            damaged = bytearray(raw)
            damaged[offset] ^= 1
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                decode_control(damaged, 'crc16_modbus')
        # 原文 CRC 不覆盖 45~64；不能误称这段得到完整性保护。
        changed = bytearray(raw)
        changed[44] = 255
        self.assertEqual(decode_control(changed, 'crc16_modbus').cycle, 255)

    def test_fragmentation_noise_and_bad_frame_recovery(self):
        first, second = make_frame(255), make_frame(0)
        parser = ControlStream('crc16_modbus')
        self.assertEqual(parser.feed(b'noise\xeb'), [])
        self.assertEqual(parser.feed(first[1:20]), [])
        frames = parser.feed(first[20:] + b'\xeb\x90' + bytes(62) + second)
        self.assertEqual([frame.cycle for frame in frames], [255, 0])
        self.assertGreater(parser.rejected_candidates, 0)
        self.assertLess(len(parser.buffer), 64)
        parser.feed(b'x' * 100000)
        self.assertEqual(len(parser.buffer), 0)

    def test_all_split_boundaries(self):
        raw = make_frame()
        for index in range(1, 64):
            parser = ControlStream('crc16_ccitt_false')
            raw = make_frame(profile='crc16_ccitt_false')
            self.assertEqual(parser.feed(raw[:index]), [])
            self.assertEqual(parser.feed(raw[index:])[0].raw, raw)

    def test_reject_wrong_size_type_and_crc_profile(self):
        for raw in (b'', make_frame()[:63], make_frame() + b'0', b'\0' * 64):
            with self.assertRaises(ValueError):
                decode_control(raw, 'crc16_modbus')
        with self.assertRaises(ValueError):
            decode_control(make_frame(), 'crc16_ccitt_false')

    def test_ambiguous_and_missing_commands_are_not_actions(self):
        for code in (0x23, 0x26, 0x41, 0x42):
            self.assertEqual(command_disposition('combination', code)[0], 'ambiguous')
        for code in (0x62, 0x65, 0x7f):
            self.assertEqual(command_disposition('switch', code)[0], 'ambiguous')
        self.assertEqual(command_disposition('switch', 0)[0], 'undefined')
        self.assertEqual(command_disposition('combination', 0x3f)[0], 'undefined')
        self.assertEqual(command_disposition('combination', 0x2e)[0], 'unsupported')
        self.assertEqual(command_disposition('switch', 0x69)[0], 'forwarded')


if __name__ == '__main__':
    unittest.main()
