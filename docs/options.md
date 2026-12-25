# Options and CLI

This page describes the CMake options, the tuple filters and the translate
extensions.

## Using the macro

A package that generates interfaces calls `find_package(ament_cmake REQUIRED)`, then
`find_package(rosidl_candb_default_generators REQUIRED)`, then the macro:

```cmake
rosidl_candb_generate_interfaces(${PROJECT_NAME}
        "resource/fixture.dbc"
)
```

This call is in
[`rosidl_candb_tests/CMakeLists.txt`](../rosidl_candb_tests/CMakeLists.txt).

The package manifest also needs:

- `<member_of_group>rosidl_candb_interface_packages</member_of_group>`
- `<depend>std_msgs</depend>` when it uses the stamped messages
- `<build_depend>rosidl_candb_default_generators</build_depend>`

Each interface file is passed to the adapter, which reads it as a CAN
database.
cantools chooses the database format from the file extension.

If no generator is registered, the macro prints one warning that names the
package and shows the `find_package()` line to add.
The configure still succeeds, the `.idl` files are still written, and the
package gets no C or C++ code.

## Macro arguments

`rosidl_candb_generate_interfaces(target [options] <interface files>...)`

An interface file is a path relative to `CMAKE_CURRENT_SOURCE_DIR`, or an
absolute tuple `<absolute base>:<relative path>`.
The macro checks that each file exists.

| Argument | Type | Effect |
|---|---|---|
| `NODE_TUPLES` | List | Keep only frames that involve the named nodes. See the tuple rules below. |
| `MESSAGE_TUPLES` | List | Keep only the named frames. See the tuple rules below. |
| `STRICT` | Flag | Drop frames that have no sender and no receiver. |
| `LIBRARY_NAME` | String | Base name of the generated library. |
| `DEPENDENCIES` | List | Extra packages that the generated interfaces depend on. |
| `SKIP_INSTALL` | Flag | Do not install the interface files. |
| `SKIP_GROUP_MEMBERSHIP_CHECK` | Flag | Do not require the package group in `package.xml`. |

### Tuple rules

A filter tuple names a node (`NODE_TUPLES`) or a frame (`MESSAGE_TUPLES`).
Supported forms:

| Form | Notes |
|---|---|
| `<database file>:<name>` | The macro checks the file against the passed interface files. |
| `<name>` | Works only when the macro call passes exactly one interface file. |
| `<package dir>:<database file>:<name>` | Works only when the macro call passes exactly one interface file. The macro then ignores the prefix and uses the passed interface file. |

An absolute tuple does not work. For `MESSAGE_TUPLES` the macro expects two
parts, so a three-part absolute tuple fails its check. For `NODE_TUPLES` the
macro compares the part list to `3` instead of its length.

The macro and the adapter report these errors:

| Condition | Error text (start) |
|---|---|
| Tuple does not resolve to a passed interface file | `rosidl_candb_generate_interfaces() the interface file for tuple '...' must be passed as an interface file` |
| Canonical prefix differs from the package dir and database file | `Invalid tuple '...': expected it to start with '...'` |
| Canonical tuple has no value part | `Invalid tuple '...': expected at least 3 ':' separated parts` |
| Unknown node or frame name | `Unknown value '...' in tuple '...', expected one of: ...` |

The validation code is in [`_filter_tuples.py`](../rosidl_candb_pycommon/rosidl_candb_pycommon/_filter_tuples.py).

With `NODE_TUPLES`, a frame is kept when at least one sender or receiver
matches, or when the frame has no sender or no receiver.
With `MESSAGE_TUPLES`, a frame is kept when its name is in the list.
With `STRICT`, a frame with no sender and no receiver is dropped.
When both filters are given, both apply.
Only the frames that remain are checked and generated, so a filter can exclude
a frame that the adapter would reject.

The filtering code is in
[`_filter_messages.py`](../rosidl_candb_pycommon/rosidl_candb_pycommon/_filter_messages.py).

### Dependencies

`std_msgs` is always added to the dependency list, so you do not need to list
it again.
A repeated name is listed once.
The macro calls `find_package()` on each dependency while configuring; a
missing package is a fatal error.
When `SKIP_INSTALL` is off, the macro also calls `ament_export_dependencies()`
with the dependency list.
`rosidl_generate_interfaces_DEPENDENCY_PACKAGE_NAMES` lists only the
dependencies that own IDL files, directly or through their recursive
dependencies.

## Linking generated code

Inside the package that generates the interfaces, use
`rosidl_get_typesupport_target()`:
this function needs the package's own CMake target.

For a downstream package, `find_package(<generated package> REQUIRED)` exports
one variable per generator: `<package>_TARGETS__rosidl_candb_generator_cpp`
and `<package>_TARGETS__rosidl_candb_generator_c`.
Link the variable together with `ament_target_dependencies()`.
These lines are in
[`rosidl_candb_tests_consumer/CMakeLists.txt`](../rosidl_candb_tests_consumer/CMakeLists.txt),
after `find_package(rosidl_candb_tests REQUIRED)`:

```cmake
add_executable(test_consumer_cpp test/test_consumer.cpp)
ament_target_dependencies(test_consumer_cpp rosidl_candb_tests)
target_link_libraries(test_consumer_cpp
        "${rosidl_candb_tests_TARGETS__rosidl_candb_generator_cpp}"
)
```

## Translate extensions

`rosidl_candb_adapter` registers five `rosidl_cli` translate extensions.
Each one reads one database format and writes `idl`.
For each frame it writes both the plain and the stamped `.idl` file.

| Extension | Input format |
|---|---|
| `arxml2idl` | AUTOSAR ARXML |
| `dbc2idl` | Vector DBC |
| `kcd2idl` | Kayak KCD |
| `sym2idl` | PEAK SYM |
| `cdd2idl` | CANdb++ CDD |

The extensions are declared in
[`setup.cfg`](../rosidl_candb_adapter/setup.cfg).
`rosidl translate --from` accepts only these five formats.
The adapter CLI and the Python `translate()` function let cantools pick the
format from the file extension, so other formats that cantools detects by
extension work there.

Use the installed command:

    rosidl translate --from dbc --to idl --output-path <dir> <package> <file>

Or run the adapter directly.
It finds the nearest `package.xml` and writes `msg/*.idl` in the same folder
as each database file:

    ros2 run rosidl_candb_adapter rosidl_candb_adapter <database files...>

The output path copies the parent folder of the input file.
A database at `resource/fixture.dbc` therefore gives `resource/msg/*.idl`.

## Generation inputs and regeneration

The generated `.idl` files are written while the package configures.
The C and C++ files are written by build rules.

An edited input starts a new run.
The macro calls `stamp()` on each input file; `ament_cmake` then configures the
package again when the file changes.
The inputs are:

- the database files passed to the macro;
- the five adapter templates:
  `msg.idl.em`, `msg_stamped.idl.em`, `struct.idl.em`,
  `struct__stamped.idl.em`, `struct__constants.idl.em`;
- the modules of `rosidl_candb_pycommon`, as configure dependencies of the
  `.idl` conversion;
- the modules of `rosidl_candb_generator_base` and of each generator, as build
  inputs of the C and C++ rules.

The generator packages and `rosidl_candb_pycommon` find their own `*.py`
files with a glob when the consuming package configures.
When you add or remove a Python module, configure the package again; a plain
rebuild does not see the new file list.
The adapter's own modules are not configure dependencies of the `.idl`
conversion yet.

`rosidl_candb_cmake` depends on `rosidl_candb_adapter`, `rosidl_candb_pycommon`
and `std_msgs`, and on no generator.
A generator package may export-depend on `rosidl_candb_cmake`.
Do not add a dependency from `rosidl_candb_cmake` to a generator package: that
would make a cycle.

## Next

- [`api.md`](api.md): generated structs, constants, and the `pack()`/`unpack()`
  API.
- [`failure-reporting.md`](failure-reporting.md): error codes, rejections, and
  limits.
