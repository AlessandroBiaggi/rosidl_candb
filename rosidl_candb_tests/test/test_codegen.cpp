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

// Checks the generated C++ pack() against the canonical fixture byte table.

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include <rosidl_candb_tests/candb/fixture/pack.hpp>
#include <rosidl_candb_tests/candb/fixture/unpack.hpp>
#include <rosidl_candb_tests/candb/fixture/detail/mux_frame__pack.hpp>
#include <rosidl_candb_tests/candb/fixture/detail/mux_frame__unpack.hpp>
#include <rosidl_candb_tests/candb/fixture/detail/speed_frame__pack.hpp>
#include <rosidl_candb_tests/candb/fixture/detail/speed_frame__unpack.hpp>
#include <rosidl_candb_tests/msg/fixture_mux_frame.hpp>
#include <rosidl_candb_tests/msg/fixture_speed_frame.hpp>

namespace {
    namespace fixture = rosidl_candb_tests::candb::fixture;

    using MuxFrame = rosidl_candb_tests::msg::FixtureMuxFrame;
    using SpeedFrame = rosidl_candb_tests::msg::FixtureSpeedFrame;

    std::string to_hex(const std::uint8_t *data, std::size_t size) {
        std::string text;
        char byte[5];

        for (std::size_t i = 0; i < size; ++i) {
            std::snprintf(byte, sizeof(byte), " %02x", static_cast<unsigned int>(data[i]));
            text += byte;
        }

        return text;
    }

    template<typename FrameT, std::size_t N>
    std::string pack_to_hex(const FrameT &frame, int &result) {
        std::uint8_t buffer[N] = {};
        result = rosidl_candb_tests::candb::fixture::pack < N > (frame, buffer);
        return to_hex(buffer, N);
    }

    TEST(test_codegen, speed_frame_scales_and_offsets) {
        SpeedFrame frame;
        frame.speed = 1234.0f;
        frame.counter = 7;
        frame.temp = 100.0f;
        frame.mode = 2;
        frame.gear = 3;

        int result = 0;
        const std::string got = pack_to_hex<SpeedFrame, SpeedFrame::LENGTH>(frame, result);

        EXPECT_EQ(SpeedFrame::LENGTH, result);
        EXPECT_EQ(" 34 30 07 18 01 02 03 00", got);
    }

    TEST(test_codegen, speed_frame_lower_bounds) {
        // Temp at -40 is raw 0: a generator that drops the offset fails only here.
        SpeedFrame frame;
        frame.speed = 0.0f;
        frame.counter = 0;
        frame.temp = -40.0f;
        frame.mode = 0;
        frame.gear = 0;

        int result = 0;
        const std::string got = pack_to_hex<SpeedFrame, SpeedFrame::LENGTH>(frame, result);

        EXPECT_EQ(SpeedFrame::LENGTH, result);
        EXPECT_EQ(" 00 00 00 00 00 00 00 00", got);
    }

    TEST(test_codegen, speed_frame_upper_bounds) {
        SpeedFrame frame;
        frame.speed = 6553.5f;
        frame.counter = 255;
        frame.temp = 160.0f;
        frame.mode = 3;
        frame.gear = 5;

        int result = 0;
        const std::string got = pack_to_hex<SpeedFrame, SpeedFrame::LENGTH>(frame, result);

        EXPECT_EQ(SpeedFrame::LENGTH, result);
        EXPECT_EQ(" ff ff ff 90 01 03 05 00", got);
    }

    TEST(test_codegen, mux_frame_first_branch) {
        MuxFrame frame;
        frame.sel = 0;
        frame.value_a = 513;
        frame.value_b = 0;

        int result = 0;
        const std::string got = pack_to_hex<MuxFrame, MuxFrame::LENGTH>(frame, result);

        EXPECT_EQ(MuxFrame::LENGTH, result);
        EXPECT_EQ(" 00 01 02 00 00 00 00 00", got);
    }

    TEST(test_codegen, speed_frame_size_overload_rejects_a_short_buffer) {
        SpeedFrame frame;
        frame.speed = 1234.0f;
        frame.counter = 7;
        frame.temp = 100.0f;
        frame.mode = 2;
        frame.gear = 3;

        std::uint8_t buffer[SpeedFrame::LENGTH];
        std::memset(buffer, 0xaa, sizeof buffer);

        // The sized overload must reject before writing anything.
        EXPECT_EQ(-EINVAL, fixture::pack(frame, buffer, SpeedFrame::LENGTH - 1));

        for (std::size_t i = 0; i < SpeedFrame::LENGTH; ++i) {
            EXPECT_EQ(0xaa, buffer[i]) << "byte " << i << " was written";
        }
    }

    TEST(test_codegen, speed_frame_size_overload_accepts_the_exact_length) {
        SpeedFrame frame;
        frame.speed = 1234.0f;
        frame.counter = 7;
        frame.temp = 100.0f;
        frame.mode = 2;
        frame.gear = 3;

        std::uint8_t buffer[SpeedFrame::LENGTH] = {};

        EXPECT_EQ(SpeedFrame::LENGTH, fixture::pack(frame, buffer, SpeedFrame::LENGTH));
        EXPECT_EQ(" 34 30 07 18 01 02 03 00", to_hex(buffer, SpeedFrame::LENGTH));
    }

    TEST(test_codegen, speed_frame_size_overload_rejects_a_short_source) {
        const std::uint8_t source[SpeedFrame::LENGTH] = {
            0x34, 0x30, 0x07, 0x18, 0x01, 0x02, 0x03, 0x00};

        SpeedFrame frame;
        frame.speed = -1.0f;
        frame.counter = 0xff;

        EXPECT_EQ(-EINVAL, fixture::unpack(source, SpeedFrame::LENGTH - 1, frame));

        // No field may be touched on a rejected unpack.
        EXPECT_FLOAT_EQ(-1.0f, frame.speed);
        EXPECT_EQ(0xff, frame.counter);
    }

    TEST(test_codegen, speed_frame_size_overload_unpacks_the_exact_length) {
        const std::uint8_t source[SpeedFrame::LENGTH] = {
            0x34, 0x30, 0x07, 0x18, 0x01, 0x02, 0x03, 0x00};

        SpeedFrame frame;

        // unpack() reports zero on success; only pack() returns the length.
        EXPECT_EQ(0, fixture::unpack(source, SpeedFrame::LENGTH, frame));
        EXPECT_FLOAT_EQ(1234.0f, frame.speed);
        EXPECT_EQ(7, frame.counter);
        EXPECT_FLOAT_EQ(100.0f, frame.temp);
        EXPECT_EQ(2, frame.mode);
        EXPECT_EQ(3, frame.gear);
    }

    TEST(test_codegen, speed_frame_vector_overload_resizes_and_packs) {
        SpeedFrame frame;
        frame.speed = 1234.0f;
        frame.counter = 7;
        frame.temp = 100.0f;
        frame.mode = 2;
        frame.gear = 3;

        std::vector<std::uint8_t> buffer;

        EXPECT_EQ(SpeedFrame::LENGTH, fixture::pack(frame, buffer));
        ASSERT_EQ(SpeedFrame::LENGTH, buffer.size());
        EXPECT_EQ(" 34 30 07 18 01 02 03 00", to_hex(buffer.data(), buffer.size()));
    }

    TEST(test_codegen, speed_frame_vector_overload_rejects_a_short_source) {
        const std::vector<std::uint8_t> source = {0x34, 0x30, 0x07, 0x18};

        SpeedFrame frame;
        frame.speed = -1.0f;

        EXPECT_EQ(-EINVAL, fixture::unpack(source, frame));
        EXPECT_FLOAT_EQ(-1.0f, frame.speed);
    }

    TEST(test_codegen, speed_frame_vector_overload_unpacks_the_exact_length) {
        const std::vector<std::uint8_t> source = {
            0x34, 0x30, 0x07, 0x18, 0x01, 0x02, 0x03, 0x00};

        SpeedFrame frame;

        EXPECT_EQ(0, fixture::unpack(source, frame));
        EXPECT_FLOAT_EQ(1234.0f, frame.speed);
        EXPECT_EQ(7, frame.counter);
        EXPECT_EQ(3, frame.gear);
    }

    TEST(test_codegen, mux_frame_second_branch) {
        MuxFrame frame;
        frame.sel = 1;
        frame.value_a = 0;
        frame.value_b = 65535;

        int result = 0;
        const std::string got = pack_to_hex<MuxFrame, MuxFrame::LENGTH>(frame, result);

        EXPECT_EQ(MuxFrame::LENGTH, result);
        EXPECT_EQ(" 01 ff ff 00 00 00 00 00", got);
    }
} // namespace
