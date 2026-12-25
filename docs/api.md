# Generated API

This page describes the files and functions that `rosidl_candb` generates for
one database.
The examples use the fixture database
[`rosidl_candb_tests/resource/fixture.dbc`](../rosidl_candb_tests/resource/fixture.dbc)
in package `rosidl_candb_tests`.
The database name is the input file stem: `fixture.dbc` gives `fixture`.

## Message names

For each frame, the adapter writes two IDL files: a plain message and a
stamped message.

| Rule | Example |
|---|---|
| Struct name: Pascal case of the database name + Pascal case of the frame name. | `fixture` + `SpeedFrame` gives `FixtureSpeedFrame`. |
| Stamped name: struct name + `Stamped`. | `FixtureSpeedFrameStamped`. |
| Field name: snake case of the signal name. | `ValueA` gives `value_a`. |
| Field name starts with a digit: prefix `f_`. The snake-case step also puts `_` between a digit and a letter. | `1st` gives `f_1_st`. |
| Field name is a keyword: suffix `_`. | `class` gives `class_`. |
| Empty frame: one placeholder field. | `uint8 structure_needs_at_least_one_member;` |

The plain message holds one field per signal.
The stamped message holds `std_msgs::msg::Header header;` and one field named
after the frame in snake case.
For `FixtureSpeedFrame`, the frame name is `SpeedFrame`, so the field is
`speed_frame`.

Each IDL file starts with two comment lines:

    // generated from <template path>
    // generated code does not contain a copyright notice

The placeholder field and the stamped layout come from the adapter templates
[`struct.idl.em`](../rosidl_candb_adapter/resource/struct.idl.em) and
[`struct__stamped.idl.em`](../rosidl_candb_adapter/resource/struct__stamped.idl.em).

## Constants

Each struct has a constants module named `<Struct>_Constants`.
It holds:

| Constant | Meaning |
|---|---|
| `ID` | The CAN frame id. For `SpeedFrame`, `256`. |
| `LENGTH` | The frame length in bytes. For the fixture frames, `8`. |
| `CYCLE_DURATION_MS` | The cycle time in milliseconds, or `0` for an event frame. |
| `IS_FD` | `true` for a CAN FD frame. |
| `<FIELD>_SCALE`, `<FIELD>_OFFSET` | The physical conversion values for a signal, in the IDL type of the signal. |
| `<FIELD>_INITIAL` | The start value from `GenSigStartValue`, converted to physical units, when the database sets a non-zero value. A value of `0` gives no constant. |
| `<FIELD>_INVALID` | The invalid value, when the database sets a non-zero value. A value of `0` gives no constant. |
| `<MESSAGE>__<SIGNAL>__CHOICE__<NAME>` | A choice value from `VAL_`. |

Choice names are upper snake case and joined with `__`.
For example, signal `Mode` in frame `SpeedFrame` with a choice named
`Park` gives `SPEED_FRAME__MODE__CHOICE__PARK`.
Choices are grouped by their normalized name: runs of whitespace become one
space, and edge spaces are removed.
If two choices then have the same constant name, each one gets the value as a
suffix: `SPEED_FRAME__MODE__CHOICE__RUN_MODE__1` and
`SPEED_FRAME__MODE__CHOICE__RUN_MODE__2`.

The constants come from
[`struct__constants.idl.em`](../rosidl_candb_adapter/resource/struct__constants.idl.em)
and [`utils.py`](../rosidl_candb_pycommon/rosidl_candb_pycommon/utils.py).

## Generated files and names

| Language | Namespace or prefix | Files |
|---|---|---|
| C++ | `rosidl_candb_tests::candb::fixture` | `candb/fixture/pack.hpp`, `candb/fixture/unpack.hpp`, `candb/fixture/detail/speed_frame__pack.hpp`, `candb/fixture/detail/speed_frame__unpack.hpp`, `rosidl_candb_generator_cpp__visibility_control.hpp`, ROS message headers `msg/fixture_speed_frame.hpp` and `msg/fixture_speed_frame_stamped.hpp` |
| C | struct tag `rosidl_candb_tests__msg__FixtureSpeedFrame` | `candb/fixture/speed_frame.h`, `candb/fixture/speed_frame__pack.c`, `candb/fixture/speed_frame__unpack.c`, `rosidl_candb_generator_c__visibility_control.h`, ROS message header `msg/fixture_speed_frame.h` |
| C and C++ (shared) | base structs `fixture_speed_frame_t` | `candb/fixture/detail/fixture.h`, `candb/fixture/detail/fixture.c` |

The C++ include path is
`<package>/candb/<database>/pack.hpp`.
For the fixture:

```cpp
#include <rosidl_candb_tests/candb/fixture/pack.hpp>
```

After install, the file is at
`install/rosidl_candb_tests/include/rosidl_candb_tests/rosidl_candb_tests/candb/fixture/pack.hpp`:
the package segment is doubled because the exported include root is
`include/<package>` and the headers include `<package>/...`.

The C function names are:

- `rosidl_candb_tests__candb__fixture__speed_frame__pack`
- `rosidl_candb_tests__candb__fixture__speed_frame__unpack`

The database segment is the database name in snake case.
The frame segment is the frame name in snake case.

## C++ API

The functions live in the namespace `<package>::candb::<database>`.
`candb/<database>/pack.hpp` includes every `detail/<frame>__pack.hpp`, and
`unpack.hpp` includes every `detail/<frame>__unpack.hpp`.

For a frame with length `LENGTH`:

| Call | Returns on success | Returns on failure |
|---|---|---|
| `pack<N>(const Frame &src, std::uint8_t dst[N])` | `LENGTH` | Negative `errno`, or `-EINVAL` |
| `pack(const Frame &src, std::uint8_t dst[], std::size_t size)` | `LENGTH` | `-EINVAL` when `size < LENGTH` |
| `pack(const Frame &src, std::array<std::uint8_t, N> &dst)` | `LENGTH` | Same as the `N` form |
| `pack(const Frame &src, std::vector<std::uint8_t> &dst)` | `LENGTH` | Negative `errno`, or `-EINVAL` |
| `unpack<N>(const std::uint8_t src[N], Frame &dst)` | `0` | Negative `errno`, or `-EINVAL` |
| `unpack(const std::uint8_t src[], std::size_t length, Frame &dst)` | `0` | `-EINVAL` when `length < LENGTH` |
| `unpack(const std::array<std::uint8_t, N> &src, Frame &dst)` | `0` | Same as the `N` form |
| `unpack(const std::vector<std::uint8_t> &src, Frame &dst)` | `0` | `-EINVAL` when the vector is too short |

Notes:

- The `N` forms need `N >= LENGTH`. A smaller `N` does not compile; the
  template is disabled with `std::enable_if_t`.
- The sized `pack()` checks `size` before it writes any byte.
- The vector `pack()` resizes `dst` to `LENGTH`; the vector `unpack()` checks
  the size before it reads.
- The `std::span` overloads compile only with C++20. The generated database
  headers include `<span>` unconditionally, so a C++17 toolchain without a
  `<span>` header cannot compile them.
- All overloads carry `noexcept` (they promise not to throw a C++ exception),
  except the two vector overloads.
- A negative return value is a negated `errno` code, a system error number.
  The functions return the base codec's negative value unchanged.
  `-EINVAL` means an invalid argument.
- The functions print nothing to stderr.

The templates are
[`msg__pack.hpp.em`](../rosidl_candb_generator_cpp/resource/msg__pack.hpp.em),
[`msg__unpack.hpp.em`](../rosidl_candb_generator_cpp/resource/msg__unpack.hpp.em),
[`db__pack.hpp.em`](../rosidl_candb_generator_cpp/resource/db__pack.hpp.em) and
[`db__unpack.hpp.em`](../rosidl_candb_generator_cpp/resource/db__unpack.hpp.em).

A full round trip is in
[`rosidl_candb_tests_consumer/test/test_consumer.cpp`](../rosidl_candb_tests_consumer/test/test_consumer.cpp).
A short input is checked in
[`rosidl_candb_tests/test/test_codegen.cpp`](../rosidl_candb_tests/test/test_codegen.cpp).
This test is from that file:

```cpp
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
```

## C API

The header `candb/<database>/<frame>.h` declares two functions, both
`extern "C"` so C++ code can call them.
For `FixtureSpeedFrame` they are
`rosidl_candb_tests__candb__fixture__speed_frame__pack` and
`rosidl_candb_tests__candb__fixture__speed_frame__unpack`:

| Function | Parameters |
|---|---|
| `...__pack` | `const struct rosidl_candb_tests__msg__FixtureSpeedFrame [static 1]`, `uint8_t [static LENGTH]` |
| `...__unpack` | `const uint8_t [static LENGTH]`, `struct rosidl_candb_tests__msg__FixtureSpeedFrame [static 1]` |

The declarations come from
[`msg.h.em`](../rosidl_candb_generator_c/resource/msg.h.em).

| Call | Returns on success | Returns on failure |
|---|---|---|
| `...__pack(&frame, buffer)` | `LENGTH` | Negative `errno`, or `-EINVAL` |
| `...__unpack(buffer, &frame)` | `0` | Negative `errno`, or `-EINVAL` |

Notes:

- The parameter types fix the frame length at `LENGTH`, so the public entry
  points take no size argument.
- The entry point passes `LENGTH` to the base function. No runtime check sees
  the real size of your buffer. A shorter buffer causes an overrun or an
  overread.
- On a base-codec error, the entry point prints one line to stderr and returns
  the base error, or `-EINVAL` when the base value is not valid.

The C sources are
[`msg__pack.c.em`](../rosidl_candb_generator_c/resource/msg__pack.c.em) and
[`msg__unpack.c.em`](../rosidl_candb_generator_c/resource/msg__unpack.c.em).
Usage is in
[`rosidl_candb_tests_consumer/test/test_consumer.c`](../rosidl_candb_tests_consumer/test/test_consumer.c)
and
[`rosidl_candb_tests/test/test_codegen.c`](../rosidl_candb_tests/test/test_codegen.c).

## C and C++ differences

| Topic | C | C++ |
|---|---|---|
| Frame length | Fixed by the `[static LENGTH]` parameter type. | Template `<N>`, or a runtime `size`/`length` argument. |
| Short input | No runtime check. The caller must pass `LENGTH` bytes. | The sized overload rejects it before any write or read. |
| Error report | Return code, plus one stderr line on a base error. | Return code only. |
| Exceptions | None. | None; functions are `noexcept` except the vector overloads. |
| Value conversion | Uses the scale and offset constants. | Uses the same constants. |

Both languages call the same cantools-generated base codec.
The bit numbering, byte order and multiplexer layout therefore follow
cantools.

## Errors and limits

See [`failure-reporting.md`](failure-reporting.md).
