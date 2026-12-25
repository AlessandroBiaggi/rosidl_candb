// Copyright 2026 Alessandro Biaggi
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

// Checks the generated C pack() against the canonical fixture byte table.

#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include <rosidl_candb_tests/candb/fixture/detail/fixture.h>
#include <rosidl_candb_tests/candb/fixture/mux_frame.h>
#include <rosidl_candb_tests/candb/fixture/speed_frame.h>

static int failures = 0;

static void expect_bytes(
    const char *label,
    int result,
    const uint8_t *got,
    const uint8_t *expected,
    size_t size
) {
    if (result != (int) size || memcmp(got, expected, size) != 0) {
        failures++;
        printf("FAIL %s: result=%d bytes:", label, result);
        for (size_t i = 0; i < size; ++i) {
            printf(" %02x", got[i]);
        }
        printf(" expected:");
        for (size_t i = 0; i < size; ++i) {
            printf(" %02x", expected[i]);
        }
        printf("\n");
        return;
    }

    printf("ok   %s\n", label);
}

int main(void) {
    // Both fixture frames are 8 bytes long.
    uint8_t speed_buffer[8] = {0};
    uint8_t mux_buffer[8] = {0};

    struct rosidl_candb_tests__msg__FixtureSpeedFrame speed;
    struct rosidl_candb_tests__msg__FixtureMuxFrame mux;

    memset(&speed, 0, sizeof speed);
    memset(&mux, 0, sizeof mux);

    // Mid-range values; Temp exercises scale and offset together.
    speed.speed = 1234.0f;
    speed.counter = 7;
    speed.temp = 100.0f;
    speed.mode = 2;
    speed.gear = 3;
    int result = rosidl_candb_tests__candb__fixture__speed_frame__pack(&speed, speed_buffer);
    const uint8_t expected_mid[] = {0x34, 0x30, 0x07, 0x18, 0x01, 0x02, 0x03, 0x00};
    expect_bytes("speed_frame_mid", result, speed_buffer, expected_mid, sizeof expected_mid);

    // Lower bounds: Temp at -40 is raw 0, so a dropped offset shows up here.
    speed.speed = 0.0f;
    speed.counter = 0;
    speed.temp = -40.0f;
    speed.mode = 0;
    speed.gear = 0;
    result = rosidl_candb_tests__candb__fixture__speed_frame__pack(&speed, speed_buffer);
    const uint8_t expected_zero[] = {0, 0, 0, 0, 0, 0, 0, 0};
    expect_bytes("speed_frame_zero", result, speed_buffer, expected_zero, sizeof expected_zero);

    speed.speed = 6553.5f;
    speed.counter = 255;
    speed.temp = 160.0f;
    speed.mode = 3;
    speed.gear = 5;
    result = rosidl_candb_tests__candb__fixture__speed_frame__pack(&speed, speed_buffer);
    const uint8_t expected_max[] = {0xff, 0xff, 0xff, 0x90, 0x01, 0x03, 0x05, 0x00};
    expect_bytes("speed_frame_max", result, speed_buffer, expected_max, sizeof expected_max);

    // The public entry points, not only the detail functions: pack() returns
    // the length, unpack() returns zero, and the wrapper's own invariant check
    // must hold on success.
    speed.speed = 1234.0f;
    speed.counter = 7;
    speed.temp = 100.0f;
    speed.mode = 2;
    speed.gear = 3;
    result = rosidl_candb_tests__candb__fixture__speed_frame__pack(&speed, speed_buffer);
    expect_bytes("speed_frame_public_pack", result, speed_buffer, expected_mid, sizeof expected_mid);

    struct rosidl_candb_tests__msg__FixtureSpeedFrame round_trip;
    memset(&round_trip, 0, sizeof round_trip);
    if (rosidl_candb_tests__candb__fixture__speed_frame__unpack(speed_buffer, &round_trip) != 0) {
        failures++;
        printf("FAIL speed_frame_public_unpack: expected 0\n");
    } else if (round_trip.counter != 7 || round_trip.mode != 2 || round_trip.gear != 3) {
        failures++;
        printf("FAIL speed_frame_public_unpack: wrong fields\n");
    } else {
        printf("ok   speed_frame_public_unpack\n");
    }

    // Multiplexed frame: only the selected branch reaches the wire.
    mux.sel = 0;
    mux.value_a = 513;
    mux.value_b = 0;
    result = rosidl_candb_tests__candb__fixture__mux_frame__pack(&mux, mux_buffer);
    const uint8_t expected_mux0[] = {0x00, 0x01, 0x02, 0, 0, 0, 0, 0};
    expect_bytes("mux_frame_sel0", result, mux_buffer, expected_mux0, sizeof expected_mux0);

    mux.sel = 1;
    mux.value_a = 0;
    mux.value_b = 65535;
    result = rosidl_candb_tests__candb__fixture__mux_frame__pack(&mux, mux_buffer);
    const uint8_t expected_mux1[] = {0x01, 0xff, 0xff, 0, 0, 0, 0, 0};
    expect_bytes("mux_frame_sel1", result, mux_buffer, expected_mux1, sizeof expected_mux1);

    // Size argument. The public C entry point takes the frame length from the
    // fixed array bound (`[static LENGTH]`), so the runtime check is the one in
    // the cantools function it calls; the C++ sized overload wraps that check.
    struct fixture_speed_frame_t raw;
    uint8_t short_buffer[8];
    uint8_t exact_buffer[8] = {0};
    struct fixture_speed_frame_t decoded;

    memset(&raw, 0, sizeof raw);
    raw.speed = 12340;
    raw.counter = 7;
    raw.temp = 280;
    raw.mode = 2;
    raw.gear = 3;

    memset(short_buffer, 0xaa, sizeof short_buffer);
    if (fixture_speed_frame_pack(short_buffer, &raw, sizeof short_buffer - 1) != -EINVAL) {
        failures++;
        printf("FAIL speed_frame_short_size: expected -EINVAL\n");
    } else {
        for (size_t i = 0; i < sizeof short_buffer; ++i) {
            if (short_buffer[i] != 0xaa) {
                failures++;
                printf("FAIL speed_frame_short_size: byte %zu was written\n", i);
                break;
            }
        }
        printf("ok   speed_frame_short_size\n");
    }

    result = fixture_speed_frame_pack(exact_buffer, &raw, sizeof exact_buffer);
    expect_bytes(
        "speed_frame_exact_size", result, exact_buffer, expected_mid, sizeof expected_mid);

    memset(&decoded, 0, sizeof decoded);
    if (fixture_speed_frame_unpack(&decoded, exact_buffer, sizeof exact_buffer - 1) != -EINVAL) {
        failures++;
        printf("FAIL speed_frame_short_source: expected -EINVAL\n");
    } else {
        printf("ok   speed_frame_short_source\n");
    }

    result = fixture_speed_frame_unpack(&decoded, exact_buffer, sizeof exact_buffer);
    if (result != 0 ||
        decoded.speed != 12340 || decoded.counter != 7 ||
        decoded.temp != 280 || decoded.mode != 2 || decoded.gear != 3) {
        failures++;
        printf(
            "FAIL speed_frame_exact_source: result=%d speed=%u counter=%u temp=%d mode=%u gear=%u\n",
            result,
            (unsigned int) decoded.speed,
            (unsigned int) decoded.counter,
            (int) decoded.temp,
            (unsigned int) decoded.mode,
            (unsigned int) decoded.gear);
    } else {
        printf("ok   speed_frame_exact_source\n");
    }

    if (failures != 0) {
        printf("%d byte-table check(s) failed\n", failures);
        return 1;
    }

    return 0;
}
