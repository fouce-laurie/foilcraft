from pathlib import Path
import ctypes as C
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from device_io.mcu_gateway import PACKET_TYPES, SIZES, encode_frame


class FirmwareTests(unittest.TestCase):
    def test_c_python_interoperability_and_resync(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            libpath = Path(folder) / 'wire.so'
            subprocess.run(
                [
                    'cc',
                    '-std=c11',
                    '-Wall',
                    '-Wextra',
                    '-Werror',
                    '-shared',
                    '-fPIC',
                    str(root / 'firmware/mcu_wire.c'),
                    '-o',
                    str(libpath),
                ],
                check=True,
            )
            lib = C.CDLL(str(libpath))
            lib.io_encode.restype = C.c_size_t

            class Parser(C.Structure):
                _fields_ = [
                    ('buffer', C.c_ubyte * 118),
                    ('used', C.c_size_t),
                    ('rejected', C.c_uint32),
                ]

            cbtype = C.CFUNCTYPE(None, C.c_uint8, C.POINTER(C.c_ubyte), C.c_uint16, C.c_void_p)
            received = []

            @cbtype
            def callback(typ, body, size, user):
                received.append((typ, C.string_at(body, size)))

            parser = Parser()
            lib.io_parser_init(C.byref(parser))
            for name, typ in PACKET_TYPES.items():
                size = SIZES[name]
                body = bytes((x * 7) % 256 for x in range(size))
                out = C.create_string_buffer(118)
                count = lib.io_encode(typ, body, size, out, 118)
                expected = encode_frame(name, body)
                self.assertEqual(out.raw[:count], expected)
                corrupt = bytearray(expected)
                corrupt[-1] ^= 1
                for byte in b'noise' + corrupt + expected:
                    lib.io_parser_push(C.byref(parser), byte, callback, None)
                self.assertEqual(received[-1], (typ, body))
            self.assertEqual(len(received), 4)
            self.assertGreaterEqual(parser.rejected, 4)
