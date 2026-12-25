# Failure reporting and limits

This page states how the generated code reports a failure, what the adapter
rejects, and what the packages do not support.

## Return-code contract

`pack()` and `unpack()` return an `int`.
They do not throw.
A negative value is a negated `errno` code, a system error number.
`-EINVAL` means an invalid argument.

| Function | Success | Failure |
|---|---|---|
| C++ `pack` | The frame length, `LENGTH` | Negative `errno`, or `-EINVAL` |
| C++ `unpack` | `0` | Negative `errno`, or `-EINVAL` |
| C `...__pack` | The frame length, `LENGTH` | Negative `errno`, or `-EINVAL` |
| C `...__unpack` | `0` | Negative `errno`, or `-EINVAL` |

The rules:

- A negative value from the cantools base function is returned unchanged.
- A base value that is not the expected result becomes `-EINVAL`.
  For `pack`, the expected result is `LENGTH`.
  For `unpack`, the expected result is `0`.
- A size argument below `LENGTH` gives `-EINVAL`.
- The sized `pack` checks `size` and returns before it writes any byte.
  The sized `unpack` checks `length` and returns before it reads.
  The vector `unpack` checks the size before it reads.
- The `<N>` forms and the vector `pack` call the base codec first.
  If the base codec fails, `dst` can already hold written bytes, and the
  vector `pack` has already resized `dst` to `LENGTH`.
- The C entry point takes the length from the `[static LENGTH]` parameter
  type.
  It passes `LENGTH` to the base function, so no runtime check sees the real
  buffer size.
  The caller must pass a buffer of `LENGTH` bytes.

## Error messages

The C entry point prints one line to stderr when the base result is wrong:

- `<function>: expected N packed bytes, got M`
- `<function>: expected a decoded frame, got M`

The C++ functions print nothing.
The contract is the return code.

The C wrappers are
[`msg__pack.c.em`](../rosidl_candb_generator_c/resource/msg__pack.c.em) and
[`msg__unpack.c.em`](../rosidl_candb_generator_c/resource/msg__unpack.c.em).

## What the adapter rejects

Errors below stop the configure or the conversion.
The macro wraps a conversion error as
`RuntimeError: Could not translate <tuple>: <reason>`, so the reason is the
last line of the build output.

| Condition | Error |
|---|---|
| Nested multiplexing on a selected frame | `ValueError`: `Message '<name>' in '<file>' declares multiplexer signals but has no multiplexed layout ...` |
| Multiplexer switch with no multiplexed children | The same `ValueError`, because the frame is not multiplexed. |
| Filter tuple does not match the package dir or database file | `ValueError`: `Invalid tuple '...': expected it to start with '...'` |
| Filter tuple has no value part | `ValueError`: `Invalid tuple '...': expected at least 3 ':' separated parts` |
| Unknown node or frame name in a filter tuple | `ValueError`: `Unknown value '...' in tuple '...', expected one of: ...` |
| Signal type cannot be represented | `RuntimeError`: `Unsupported ... signal '<name>'` |
| Signal maximum is not finite | `RuntimeError`: `Invalid calculated maximum value of signal '<name>': <value>` |
| Template directory is missing | `RuntimeError`: `Template directory '...' does not exist` |
| Database format is not supported | `RuntimeError`: `Error loading database file '<file>'` |
| Template expansion fails for a frame | `RuntimeError`: `Error processing message <name>` |

The adapter catches cantools' `UnsupportedDatabaseFormatError` and turns it
into `RuntimeError: Error loading database file '<file>'`.
In the build, the adapter CLI catches every other exception and raises
`RuntimeError: Could not translate <tuple>: <reason>`.
An overlap error from cantools therefore appears with that prefix and its own
message.

The filter guard is in
[`_filter_tuples.py`](../rosidl_candb_pycommon/rosidl_candb_pycommon/_filter_tuples.py).
The multiplexer guard and the error wrapping are in
[`_translate.py`](../rosidl_candb_adapter/rosidl_candb_adapter/_translate.py)
and [`_main.py`](../rosidl_candb_adapter/rosidl_candb_adapter/_main.py).

The `rosidl_candb_adapter` CLI tries every file argument and exits `1` when any
argument fails.
It prints `Could not find package for '<file>'` or
`Could not convert '<file>': <reason>` to stderr for each failure.

## Not representable or not supported

- Nested multiplexing is rejected. Simple and extended multiplexing work.
- A multiplexer switch with no multiplexed children is rejected.
- A nested database whose branches share bits never reaches the adapter guard:
  cantools stops while loading the file, with an overlap error that names the
  two signals.
- After `unpack()`, an inactive multiplexer branch reads
  `0 * scale + offset`, not an "unset" value. For `Temp` with scale `0.5` and
  offset `-40`, an inactive branch reads `-40`.
- Extended multiplexing writes one `case` for each id in a range.
  A `0-255` range makes 256 `case` labels per direction: 256 for `pack` and
  256 for `unpack`. The range is not capped.
- Adapter-side validation of other DBC constructs is incomplete.
- The `rosidl_cli` translate extensions have no stability guarantee.
- The frame byte values in the repository were measured with cantools 40.2.2.
  A newer cantools release can change a decode default; the CI matrix checks a
  newer release as a second axis (see [`ci.md`](ci.md)).

## Related pages

- [`api.md`](api.md): the full `pack()`/`unpack()` API.
- [`options.md`](options.md): the macro options and filters.
