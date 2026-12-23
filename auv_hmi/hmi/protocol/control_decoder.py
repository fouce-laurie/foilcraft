"""Boat-side decoder for the V1.1 PC → boat byte stream."""

from dataclasses import dataclass, field

from .frame_encoder import FRAME_SIZE, crc16, validate_control_fields

SYNC = b'\xeb\x90'


@dataclass(frozen=True)
class ControlFrame:
    counter: int
    axes: tuple[int, int, int, int]
    switch_code: int
    combo_code: int
    params: bytes
    raw: bytes = field(default=b'', repr=False, compare=False)

    @property
    def code(self):
        return self.switch_code or self.combo_code


class ControlFormatError(ValueError):
    """The CRC is valid, so the boundary is known even if the command is invalid."""


def decode_control(data):
    raw = bytes(data)
    if len(raw) != FRAME_SIZE or not raw.startswith(SYNC):
        raise ValueError('遥控长度或帧头错误')
    if crc16(raw[1:40]) != int.from_bytes(raw[40:42], 'little'):
        raise ValueError('遥控 CRC16 错误')
    params = raw[9:40]
    try:
        validate_control_fields(raw[7], raw[8], params)
    except ValueError as exc:
        raise ControlFormatError(str(exc)) from exc
    # B43–B64 are reserved and outside the CRC. They never affect boat state.
    return ControlFrame(raw[2], tuple(raw[3:7]), raw[7], raw[8], params, raw)


class ControlStream:
    def __init__(self):
        self.buffer = bytearray()
        self.crc_errors = self.format_errors = self.skipped = 0

    def feed(self, data):
        self.buffer.extend(data)
        frames = []
        pos = 0
        while pos < len(self.buffer):
            start = self.buffer.find(SYNC, pos)
            if start < 0:
                end = len(self.buffer) - int(self.buffer[-1] == SYNC[0])
                self.skipped += end - pos
                pos = end
                break
            self.skipped += start - pos
            pos = start
            if len(self.buffer) - pos < FRAME_SIZE:
                break
            try:
                frame = decode_control(self.buffer[pos:pos + FRAME_SIZE])
            except ControlFormatError:
                self.format_errors += 1
            except ValueError:
                self.crc_errors += 1
                self.skipped += 1
                pos += 1
                continue
            else:
                frames.append(frame)
            pos += FRAME_SIZE
        del self.buffer[:pos]
        return frames
