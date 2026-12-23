import math
from pathlib import Path
import random
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from device_io.io_common import crc16_modbus, crc16_ccitt_false
from device_io.mcu_gateway import (
    SCHEMAS,
    SIZES,
    FrameStream,
    encode_body,
    decode_body,
    encode_frame,
)
from device_io.direct_sensor import (
    modbus_read,
    modbus_registers,
    measurement,
    DepthStream,
    UltrasoundStream,
    cr6061_request,
    cr6061_response,
    depth_configuration,
    ModbusStream,
)


def body(name):
    result = {}
    for key, fmt in SCHEMAS[name]:
        count = int(fmt[:-1] or 1)
        value = 1.25 if fmt[-1] == 'f' else 0
        result[key] = [value] * count if count > 1 else value
    return result


class ProtocolTests(unittest.TestCase):
    def test_standard_crc_vectors(self):
        self.assertEqual(crc16_modbus(b'123456789'), 0x4B37)
        self.assertEqual(crc16_ccitt_false(b'123456789'), 0x29B1)

    def test_body_sizes_and_offsets(self):
        self.assertEqual(SIZES, dict(mcu_a_rx=110, mcu_b_rx=57, mcu_a_tx=62, mcu_b_tx=13))
        b = body('mcu_a_rx')
        b['front_wave_height_m'] = [0.5, 1.0]
        b['rear_level_mm'] = 250.0
        raw = encode_body('mcu_a_rx', b)
        import struct

        self.assertEqual(struct.unpack_from('<2f', raw, 33), (0.5, 1.0))
        self.assertEqual(struct.unpack_from('<f', raw, 70), (250.0,))
        self.assertEqual(decode_body('mcu_a_rx', raw), b)
        for name in SCHEMAS:
            self.assertEqual(decode_body(name, encode_body(name, body(name))), body(name))

    def test_unavailable_values_and_wire_shape(self):
        values = body('mcu_a_rx')
        values.update(depth_m=math.nan, depth_valid=1)
        decoded = decode_body('mcu_a_rx', encode_body('mcu_a_rx', values))
        self.assertTrue(math.isnan(decoded['depth_m']))
        for size in [0, 90, 101, 109, 111]:
            with self.assertRaises(ValueError):
                decode_body('mcu_a_rx', bytes(size))
        with self.assertRaises(struct.error):
            encode_body('mcu_a_rx', dict(values, front_wave_valid=[1]))
        with self.assertRaises(struct.error):
            encode_body('mcu_a_rx', dict(values, batt_id=256))

    def test_split_glued_corrupt_resync(self):
        raw = encode_frame('mcu_a_rx', encode_body('mcu_a_rx', body('mcu_a_rx')))
        self.assertEqual(len(raw), 118)
        stream = FrameStream('mcu_a_rx')
        out = []
        bad = bytearray(raw)
        bad[-1] ^= 1
        data = b'garbage' + bytes(bad) + raw + raw
        random.seed(4)
        index = 0
        while index < len(data):
            n = random.randint(1, 17)
            out += stream.feed(data[index : index + n])
            index += n
        self.assertEqual(len(out), 2)
        self.assertGreater(stream.rejected, 0)
        self.assertLess(len(stream.buffer), stream.size)
        stream.feed(b'\xaa\x55\x00\x01\xff\xff' + b'x' * 50000)
        self.assertLess(len(stream.buffer), stream.size)
        stream.feed(raw[:50])
        stream.reset()
        self.assertEqual(stream.feed(raw[50:]), [])
        self.assertEqual(len(stream.feed(raw)), 1)

    def test_wrong_version_and_type(self):
        raw = encode_frame('mcu_a_rx', bytes(110))
        self.assertEqual(raw[:6], bytes.fromhex('aa5500016e00'))
        self.assertEqual(FrameStream('mcu_b_rx').feed(raw), [])
        wrong_version = bytearray(raw)
        wrong_version[2] = 1
        wrong_version[-2:] = crc16_modbus(wrong_version[:-2]).to_bytes(2, 'little')
        self.assertEqual(FrameStream('mcu_a_rx').feed(wrong_version), [])
        with self.assertRaises(ValueError):
            encode_frame('mcu_a_rx', bytes(57))

    def test_sensor_manufacturer_vectors(self):
        self.assertEqual(modbus_read(1, 0, 1).hex(), '010300000001840a')
        self.assertEqual(modbus_registers(bytes.fromhex('010302020a3923'), 1, 1), [522])
        self.assertAlmostEqual(measurement('level_modbus', [522])[0], 0.522)
        self.assertAlmostEqual(
            measurement(
                'displacement_modbus', modbus_registers(bytes.fromhex('0103042ec700018326'), 1, 2)
            )[0],
            0.77511,
        )
        self.assertAlmostEqual(measurement('displacement_modbus', [0xD8F0, 0xFFFF])[0], -0.1)
        self.assertFalse(measurement('ultrasound_modbus', [0xFFFD])[2])
        self.assertFalse(measurement('ultrasound_modbus', [0xFFFE])[2])

    def test_modbus_exception_and_noise(self):
        raw = bytes.fromhex('010302020a3923')
        stream = ModbusStream()
        self.assertEqual(stream.feed(b'x' + raw[:3], 1, 1), [])
        self.assertEqual(stream.feed(raw[3:] + raw, 1, 1), [raw, raw])
        p = bytes.fromhex('018302')
        p += crc16_modbus(p).to_bytes(2, 'little')
        with self.assertRaisesRegex(ValueError, 'exception'):
            modbus_registers(p, 1, 1)
        with self.assertRaises(ValueError):
            modbus_registers(raw[:-1] + b'\x00', 1, 1)
        with self.assertRaises(ValueError):
            modbus_read(0, 0, 1)

    def test_depth_stream_and_config(self):
        s = DepthStream()
        self.assertEqual(s.feed(b'T=25.27D=1.'), [])
        self.assertEqual(s.feed(b'21\r\nT=-2.00D=0.10\r'), [(25.27, 1.21), (-2.0, 0.1)])
        self.assertEqual(s.feed(b'T=nanD=1.0\r'), [])
        self.assertEqual(depth_configuration(density_kg_m3=1029), b'!F1029\r\n')
        self.assertEqual(depth_configuration(depth_offset_m=-0.1), b'!D-00.10\r\n')

    def test_uart_and_ascii_level(self):
        s = UltrasoundStream()
        self.assertEqual(s.feed(bytes.fromhex('ff07')), [])
        self.assertAlmostEqual(s.feed(bytes.fromhex('a1a7'))[0][0], 1.953)
        self.assertEqual(cr6061_request(), b'$!RY0151\r\n')
        self.assertEqual(cr6061_response(b'*CFV0100FA32B6\r\n'), (64050.0, 'adc', True))
        self.assertEqual(s.feed(bytes.fromhex('ff07a100')), [])


if __name__ == '__main__':
    unittest.main()
