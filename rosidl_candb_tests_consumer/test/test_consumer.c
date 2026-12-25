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

// The C half of the consumer check: the installed C header and the exported
// C generator target, no build-tree paths.

#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include <rosidl_candb_tests/candb/fixture/speed_frame.h>

static int failures = 0;

static void expect_true(int condition, const char *label) {
    if (condition) {
        printf("ok   %s\n", label);
        return;
    }

    failures++;
    printf("FAIL %s\n", label);
}

static int close_to(float got, float expected) {
    float delta = got - expected;

    return delta < 0.01f && delta > -0.01f;
}

int main(void) {
    const uint8_t expected[8] = {0x34, 0x30, 0x07, 0x18, 0x01, 0x02, 0x03, 0x00};
    uint8_t buffer[8] = {0};

    struct rosidl_candb_tests__msg__FixtureSpeedFrame frame;
    struct rosidl_candb_tests__msg__FixtureSpeedFrame decoded;

    memset(&frame, 0, sizeof frame);
    frame.speed = 1234.0f;
    frame.counter = 7;
    frame.temp = 100.0f;
    frame.mode = 2;
    frame.gear = 3;

    int result = rosidl_candb_tests__candb__fixture__speed_frame__pack(&frame, buffer);

    expect_true(result == 8, "pack returns the frame length");
    expect_true(
        memcmp(buffer, expected, sizeof expected) == 0,
        "pack reproduces 34 30 07 18 01 02 03 00");

    memset(&decoded, 0, sizeof decoded);
    result = rosidl_candb_tests__candb__fixture__speed_frame__unpack(expected, &decoded);

    expect_true(result == 0, "unpack returns zero");
    expect_true(close_to(decoded.speed, 1234.0f), "speed");
    expect_true(decoded.counter == 7, "counter");
    expect_true(close_to(decoded.temp, 100.0f), "temp");
    expect_true(decoded.mode == 2, "mode");
    expect_true(decoded.gear == 3, "gear");

    return failures == 0 ? 0 : 1;
}
