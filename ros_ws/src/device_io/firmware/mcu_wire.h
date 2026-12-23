#ifndef FOILCRAFT_MCU_WIRE_H
#define FOILCRAFT_MCU_WIRE_H
#include <stddef.h>
#include <stdint.h>
#define IO_MAX_FRAME 118u
#define IO_VERSION 0u
#define IO_A_UP 0x01u
#define IO_B_UP 0x02u
#define IO_A_DOWN 0x81u
#define IO_B_DOWN 0x82u
/* callback body is valid only during the callback; copy it for deferred work. */
typedef void (*io_frame_callback)(uint8_t type, const uint8_t *body, uint16_t length, void *user);
typedef struct {
    uint8_t buffer[IO_MAX_FRAME];
    size_t used;
    uint32_t rejected;
} io_parser;
uint16_t io_crc16(const uint8_t *data, size_t length);
uint16_t io_body_size(uint8_t type);
size_t io_encode(uint8_t type, const uint8_t *body, uint16_t length, uint8_t *out, size_t capacity);
void io_parser_init(io_parser *parser);
void io_parser_push(io_parser *parser, uint8_t byte, io_frame_callback callback, void *user);
/* Body fields are explicitly packed little endian. Do not cast to C structs. */
float io_get_f32(const uint8_t *p);
void io_put_f32(uint8_t *p, float value);
#endif
