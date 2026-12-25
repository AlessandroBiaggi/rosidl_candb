# rosidl_candb

[![CI](https://github.com/AlessandroBiaggi/rosidl_candb/actions/workflows/ci.yml/badge.svg)](https://github.com/AlessandroBiaggi/rosidl_candb/actions/workflows/ci.yml)

`rosidl_candb` converts CAN database files to ROS 2 interfaces.
It reads a database with cantools, writes ROS IDL messages, and generates C
and C++ code that packs and unpacks CAN frames.

For each CAN frame, the package writes two IDL messages:

- `<Database><Frame>`: the signals of the frame.
- `<Database><Frame>Stamped`: the same message with a `std_msgs/Header`.

The generated code converts between the physical values in the message and
the frame bytes on the wire.

## Packages

| Package | Purpose |
|---|---|
| `rosidl_candb_pycommon` | Shared Python helpers: naming, filtering, type selection, templates. |
| `rosidl_candb_adapter` | Reads a CAN database and writes `.idl` files. Provides the `rosidl_cli` translate extensions and the `rosidl_candb_adapter` CLI. |
| `rosidl_candb_cmake` | The `rosidl_candb_generate_interfaces()` CMake macro. |
| `rosidl_candb_generator_base` | Writes the base C codec with cantools. |
| `rosidl_candb_generator_c` | Writes C headers and sources. |
| `rosidl_candb_generator_cpp` | Writes C++ headers. |
| `rosidl_candb_default_generators` | Loads `rosidl_candb_cmake` and both generators with one `find_package()`. |
| `rosidl_candb_tests` | Fixture database and generated-code tests (for tests). |
| `rosidl_candb_tests_consumer` | Builds against installed headers and targets (for tests). |

Build order:

    pycommon -> adapter -> cmake -> generator_base -> generator_c/cpp -> default_generators -> tests -> tests_consumer

## Quick start

The example uses the fixture database
[`rosidl_candb_tests/resource/fixture.dbc`](rosidl_candb_tests/resource/fixture.dbc).
It is the same database that the tests use.
The two frames are:

```
BO_ 256 SpeedFrame: 8 ECU_A
 SG_ Speed : 0|16@1+ (0.1,0) [0|6553.5] "km/h" ECU_B
 SG_ Counter : 16|8@1+ (1,0) [0|255] "" ECU_B
 SG_ Temp : 24|16@1- (0.5,-40) [-40|200] "degC" ECU_B
 SG_ Mode : 40|2@1+ (1,0) [0|3] "" ECU_B
 SG_ Gear : 48|8@1+ (1,0) [0|5] "" ECU_A

BO_ 512 MuxFrame: 8 ECU_A
 SG_ Sel M : 0|8@1+ (1,0) [0|1] "" ECU_B
 SG_ ValueA m0 : 8|16@1+ (1,0) [0|65535] "" ECU_B
 SG_ ValueB m1 : 8|16@1+ (1,0) [0|65535] "" ECU_B
```

### 1. Add the database to your package

The package manifest must declare `rosidl_candb_interface_packages`, `std_msgs`
and a build dependency on `rosidl_candb_default_generators`, as in
[`rosidl_candb_tests/package.xml`](rosidl_candb_tests/package.xml).
In `CMakeLists.txt`, one `find_package()` loads the CMake macro and both
generators, as in
[`rosidl_candb_tests/CMakeLists.txt`](rosidl_candb_tests/CMakeLists.txt).
This call is in that file:

```cmake
rosidl_candb_generate_interfaces(${PROJECT_NAME}
        "resource/fixture.dbc"
)
```

The macro writes the `.idl` files at configure time and builds the C and C++
libraries.
Without a generator, the build prints a warning, writes the `.idl` files and
builds no C or C++ code.

For a package named `rosidl_candb_tests`, this produces:

| File | Content |
|---|---|
| `msg/FixtureSpeedFrame.idl` | `struct FixtureSpeedFrame` |
| `msg/FixtureSpeedFrameStamped.idl` | `struct FixtureSpeedFrameStamped` |
| `msg/FixtureMuxFrame.idl` | `struct FixtureMuxFrame` |
| `msg/FixtureMuxFrameStamped.idl` | `struct FixtureMuxFrameStamped` |

The database name is the input file stem: `fixture.dbc` gives `fixture`.

### 2. Pack and unpack in C++

The code below is the consumer test
[`rosidl_candb_tests_consumer/test/test_consumer.cpp`](rosidl_candb_tests_consumer/test/test_consumer.cpp),
without its licence header:

```cpp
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
```

`pack` returns the frame length (`8`).
`unpack` returns `0`.
The bytes `34 30 07 18 01 02 03 00` decode to the same five values.

### 3. Pack and unpack in C

The code below is the consumer test
[`rosidl_candb_tests_consumer/test/test_consumer.c`](rosidl_candb_tests_consumer/test/test_consumer.c),
without its licence header:

```c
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
```

The C entry points return the same codes as the C++ ones.

## DBC to IDL mapping

| CAN construct | Generated IDL |
|---|---|
| Frame `SpeedFrame` in `fixture.dbc` | `msg/FixtureSpeedFrame.idl`, struct `FixtureSpeedFrame`, plus `FixtureSpeedFrameStamped`. |
| Signal name `ValueA` | Field `value_a`: snake case. A leading digit gets a `f_` prefix; a keyword gets a `_` suffix. |
| Integer signal with integer scale and offset | Smallest `uint8`..`uint64` or `int8`..`int64` that holds `2^raw_bits * abs(scale) + abs(offset)`; `raw_bits` is the signal length, minus one for signed signals. Scale `1`, offset `0` and at most one bit give `boolean`. |
| Float signal (`SIG_VALTYPE_`) | `float` for 32 bits; `double` for 64 bits. |
| Integer signal with a non-integer scale or offset | `float` when the maximum value fits a 32-bit float, else `double`. |
| Scale and offset | Constants `<FIELD>_SCALE` and `<FIELD>_OFFSET`. `pack()` computes `(value - offset) / scale`; `unpack()` computes `scale * raw + offset`. |
| Signal choices (`VAL_`) | Constants in `<Struct>_Constants`, named `<MESSAGE>__<SIGNAL>__CHOICE__<NAME>`. |
| Multiplexing (`M`/`m` and `SG_MUL_VAL_`) | Simple and extended multiplexing are supported. Nested multiplexing is rejected. |

The full rules for constants and choice grouping are in
[`docs/api.md`](docs/api.md).
Bit layout follows cantools.

## CLI usage

Convert a database in place.
The tool finds the nearest `package.xml` and writes `msg/*.idl` in the same
folder as the database:

    ros2 run rosidl_candb_adapter rosidl_candb_adapter <database files...>

Use the `rosidl_cli` translate command with one of the five formats:

    rosidl translate --from dbc --to idl --output-path <dir> <package> <file>

The five translate extensions are `arxml2idl`, `dbc2idl`, `kcd2idl`,
`sym2idl` and `cdd2idl`.
They come from `rosidl_candb_adapter` and write both the plain and the stamped
`.idl` file.
See [`docs/options.md`](docs/options.md) for the extension list and the
options.

## Limitations

- Nested multiplexing is rejected at translation time. When nested branches
  share bits, cantools stops first with an overlap error.
- A multiplexer switch with no multiplexed children is also rejected.
- After `unpack()`, an inactive multiplexer branch reads `0 * scale + offset`,
  not an "unset" value.
- Extended multiplexing writes one `case` for each id in a range. A `0-255`
  range makes 256 `case` labels in `pack` and 256 in `unpack`.

[`docs/failure-reporting.md`](docs/failure-reporting.md) gives the details.

## Documentation

- [`docs/api.md`](docs/api.md): generated structs, headers, constants, and the
  `pack()`/`unpack()` API.
- [`docs/options.md`](docs/options.md): CMake options, tuple filters, and the
  translate extensions.
- [`docs/failure-reporting.md`](docs/failure-reporting.md): error codes and
  messages, rejected input, and known limits.
- [`docs/ci.md`](docs/ci.md): the CI matrix and the lint policy.

## Licence

Apache-2.0. See [`LICENSE`](LICENSE).
