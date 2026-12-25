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

// Bridges the generated C++ code and cantools for test_interop.py: the pytest
// hands over physical values or frame bytes and compares the result with what
// cantools itself encodes and decodes.
//
// Usage:
//   test_interop_helper <message> pack speed=1234 counter=7 ...  -> frame bytes
//   test_interop_helper <message> unpack <16 hex digits>          -> field values

#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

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

    constexpr std::size_t LENGTH = 8;

    struct Argument {
        std::string key;
        std::string value;
    };

    std::vector<Argument> arguments_from(int first, int argc, char *argv[]) {
        std::vector<Argument> arguments;

        for (int i = first; i < argc; ++i) {
            const std::string text = argv[i];
            const std::size_t separator = text.find('=');

            if (separator == std::string::npos) {
                std::fprintf(stderr, "expected key=value, got '%s'\n", argv[i]);
                std::exit(2);
            }

            arguments.push_back({text.substr(0, separator), text.substr(separator + 1)});
        }

        return arguments;
    }

    bool read_hex(const char *text, std::uint8_t *data) {
        if (std::strlen(text) != LENGTH * 2) {
            return false;
        }

        for (std::size_t i = 0; i < LENGTH; ++i) {
            const char byte[3] = {text[2 * i], text[2 * i + 1], '\0'};
            char *end = nullptr;

            data[i] = static_cast<std::uint8_t>(std::strtoul(byte, &end, 16));
            if (end != byte + 2) {
                return false;
            }
        }

        return true;
    }

    void print_fields(const SpeedFrame &frame) {
        std::printf(
            "speed=%.9g counter=%u temp=%.9g mode=%u gear=%u\n",
            static_cast<double>(frame.speed),
            static_cast<unsigned int>(frame.counter),
            static_cast<double>(frame.temp),
            static_cast<unsigned int>(frame.mode),
            static_cast<unsigned int>(frame.gear));
    }

    void print_fields(const MuxFrame &frame) {
        std::printf(
            "sel=%u value_a=%u value_b=%u\n",
            static_cast<unsigned int>(frame.sel),
            static_cast<unsigned int>(frame.value_a),
            static_cast<unsigned int>(frame.value_b));
    }

    template<typename FrameT>
    int unpack_and_print(const char *text) {
        std::uint8_t buffer[LENGTH] = {};
        FrameT frame;

        if (!read_hex(text, buffer)) {
            std::fprintf(stderr, "expected %zu hex digits, got '%s'\n", LENGTH * 2, text);
            return 2;
        }

        // unpack() reports zero on success; only pack() returns the length.
        const int result = fixture::unpack<LENGTH>(buffer, frame);
        if (result != 0) {
            std::fprintf(stderr, "unpack() returned %d\n", result);
            return 1;
        }

        print_fields(frame);
        return 0;
    }

    std::uint32_t read_unsigned(const std::string &text) {
        return static_cast<std::uint32_t>(std::strtoul(text.c_str(), nullptr, 10));
    }

    float read_real(const std::string &text) {
        return std::strtof(text.c_str(), nullptr);
    }

    template<typename FrameT>
    int pack_and_print(const FrameT &frame) {
        std::uint8_t buffer[LENGTH] = {};
        const int result = fixture::pack<LENGTH>(frame, buffer);

        if (result != static_cast<int>(LENGTH)) {
            std::fprintf(stderr, "pack() returned %d\n", result);
            return 1;
        }

        for (std::size_t i = 0; i < LENGTH; ++i) {
            std::printf("%02x", buffer[i]);
        }
        std::printf("\n");

        return 0;
    }

    int pack_speed_frame(const std::vector<Argument> &arguments) {
        SpeedFrame frame;

        for (const auto &argument : arguments) {
            if (argument.key == "speed") {
                frame.speed = read_real(argument.value);
            } else if (argument.key == "counter") {
                frame.counter = static_cast<std::uint8_t>(read_unsigned(argument.value));
            } else if (argument.key == "temp") {
                frame.temp = read_real(argument.value);
            } else if (argument.key == "mode") {
                frame.mode = static_cast<std::uint8_t>(read_unsigned(argument.value));
            } else if (argument.key == "gear") {
                frame.gear = static_cast<std::uint8_t>(read_unsigned(argument.value));
            } else {
                std::fprintf(stderr, "unknown SpeedFrame field '%s'\n", argument.key.c_str());
                return 2;
            }
        }

        return pack_and_print(frame);
    }

    int pack_mux_frame(const std::vector<Argument> &arguments) {
        MuxFrame frame;

        for (const auto &argument : arguments) {
            if (argument.key == "sel") {
                frame.sel = static_cast<std::uint8_t>(read_unsigned(argument.value));
            } else if (argument.key == "value_a") {
                frame.value_a = static_cast<std::uint16_t>(read_unsigned(argument.value));
            } else if (argument.key == "value_b") {
                frame.value_b = static_cast<std::uint16_t>(read_unsigned(argument.value));
            } else {
                std::fprintf(stderr, "unknown MuxFrame field '%s'\n", argument.key.c_str());
                return 2;
            }
        }

        return pack_and_print(frame);
    }
}  // namespace

int main(int argc, char *argv[]) {
    if (argc < 3) {
        std::fprintf(stderr, "usage: %s <message> <pack|unpack> <arguments>\n", argv[0]);
        return 2;
    }

    const std::string message = argv[1];
    const std::string mode = argv[2];

    if (mode == "pack") {
        const std::vector<Argument> arguments = arguments_from(3, argc, argv);

        if (message == "SpeedFrame") {
            return pack_speed_frame(arguments);
        }
        if (message == "MuxFrame") {
            return pack_mux_frame(arguments);
        }
    } else if (mode == "unpack") {
        if (argc != 4) {
            std::fprintf(stderr, "unpack takes exactly one hex string\n");
            return 2;
        }

        if (message == "SpeedFrame") {
            return unpack_and_print<SpeedFrame>(argv[3]);
        }
        if (message == "MuxFrame") {
            return unpack_and_print<MuxFrame>(argv[3]);
        }
    }

    std::fprintf(stderr, "unknown message '%s' or mode '%s'\n", message.c_str(), mode.c_str());
    return 2;
}
