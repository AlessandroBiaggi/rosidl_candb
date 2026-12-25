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

// Includes the installed rosidl_candb_tests headers through the exported
// include directory and round-trips the canonical SpeedFrame row, which is
// what an out-of-workspace package has to be able to do.

#include <cstdint>
#include <cstdio>
#include <cstring>

#include <rosidl_candb_tests/candb/fixture/pack.hpp>
#include <rosidl_candb_tests/candb/fixture/unpack.hpp>
#include <rosidl_candb_tests/msg/fixture_speed_frame.hpp>

namespace {

    using SpeedFrame = rosidl_candb_tests::msg::FixtureSpeedFrame;

    int failures = 0;

    void expect_true(bool condition, const char *label) {
        if (condition) {
            std::printf("ok   %s\n", label);
            return;
        }

        ++failures;
        std::printf("FAIL %s\n", label);
    }

}  // namespace

int main() {
    const std::uint8_t expected[SpeedFrame::LENGTH] = {
        0x34, 0x30, 0x07, 0x18, 0x01, 0x02, 0x03, 0x00};

    SpeedFrame frame;
    frame.speed = 1234.0f;
    frame.counter = 7;
    frame.temp = 100.0f;
    frame.mode = 2;
    frame.gear = 3;

    std::uint8_t buffer[SpeedFrame::LENGTH] = {};
    int result = rosidl_candb_tests::candb::fixture::pack<SpeedFrame::LENGTH>(
        frame, buffer);

    expect_true(result == SpeedFrame::LENGTH, "pack returns the frame length");
    expect_true(
        std::memcmp(buffer, expected, sizeof expected) == 0,
        "pack reproduces 34 30 07 18 01 02 03 00");

    SpeedFrame decoded;
    result = rosidl_candb_tests::candb::fixture::unpack<SpeedFrame::LENGTH>(
        expected, decoded);

    expect_true(result == 0, "unpack returns zero");
    expect_true(decoded.speed == 1234.0f, "speed");
    expect_true(decoded.counter == 7, "counter");
    expect_true(decoded.temp == 100.0f, "temp");
    expect_true(decoded.mode == 2, "mode");
    expect_true(decoded.gear == 3, "gear");

    return failures == 0 ? 0 : 1;
}
