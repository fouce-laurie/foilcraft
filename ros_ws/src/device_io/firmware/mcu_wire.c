#include "mcu_wire.h"
#include <string.h>

_Static_assert(sizeof(float) == 4, "IEEE754 binary32 float required");

uint16_t io_crc16(const uint8_t *data, size_t n) {
    uint16_t crc = 0xffffu;
    for (size_t i = 0; i < n; i++) {
        crc ^= data[i];
        for (unsigned b = 0; b < 8; b++) {
            crc = (crc & 1u) ? (uint16_t)((crc >> 1) ^ 0xa001u) : (uint16_t)(crc >> 1);
        }
    }
    return crc;
}

uint16_t io_body_size(uint8_t type) {
    switch (type) {
        case IO_A_UP: return 110;
        case IO_B_UP: return 57;
        case IO_A_DOWN: return 62;
        case IO_B_DOWN: return 13;
        default: return 0;
    }
}

size_t io_encode(uint8_t type, const uint8_t *body, uint16_t length,
                 uint8_t *out, size_t capacity) {
    size_t total = (size_t)length + 8u;
    if (!body || !out || !length || length != io_body_size(type) || capacity < total) {
        return 0;
    }
    out[0] = 0xaa;
    out[1] = 0x55;
    out[2] = IO_VERSION;
    out[3] = type;
    out[4] = (uint8_t)length;
    out[5] = (uint8_t)(length >> 8);
    memcpy(out + 6, body, length);
    uint16_t crc = io_crc16(out, total - 2);
    out[total - 2] = (uint8_t)crc;
    out[total - 1] = (uint8_t)(crc >> 8);
    return total;
}

static void drop(io_parser *p, size_t count) {
    memmove(p->buffer, p->buffer + count, p->used - count);
    p->used -= count;
}

void io_parser_init(io_parser *p) {
    memset(p, 0, sizeof(*p));
}

void io_parser_push(io_parser *p, uint8_t byte, io_frame_callback callback, void *user) {
    if (p->used == IO_MAX_FRAME) {
        p->rejected++;
        drop(p, 1);
    }
    p->buffer[p->used++] = byte;
    while (p->used >= 2) {
        uint8_t *b = p->buffer;
        if (b[0] != 0xaa || b[1] != 0x55) {
            drop(p, 1);
            continue;
        }
        if (p->used < 6) {
            return;
        }
        uint16_t length = (uint16_t)(b[4] | ((uint16_t)b[5] << 8));
        if (b[2] != IO_VERSION || !io_body_size(b[3]) || length != io_body_size(b[3])) {
            p->rejected++;
            drop(p, 1);
            continue;
        }
        size_t total = (size_t)length + 8u;
        if (p->used < total) {
            return;
        }
        uint16_t crc = (uint16_t)(b[total - 2] | ((uint16_t)b[total - 1] << 8));
        if (crc != io_crc16(b, total - 2)) {
            p->rejected++;
            drop(p, 1);
            continue;
        }
        if (callback) {
            callback(b[3], b + 6, length, user);
        }
        drop(p, total);
    }
}

float io_get_f32(const uint8_t *p) {
    uint32_t bits = (uint32_t)p[0] | ((uint32_t)p[1] << 8)
                  | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
    float value;
    memcpy(&value, &bits, 4);
    return value;
}

void io_put_f32(uint8_t *p, float value) {
    uint32_t bits;
    memcpy(&bits, &value, 4);
    if ((bits & 0x7f800000u) == 0x7f800000u && (bits & 0x007fffffu)) {
        bits = 0x7fc00000u;
    }
    p[0] = (uint8_t)bits;
    p[1] = (uint8_t)(bits >> 8);
    p[2] = (uint8_t)(bits >> 16);
    p[3] = (uint8_t)(bits >> 24);
}
