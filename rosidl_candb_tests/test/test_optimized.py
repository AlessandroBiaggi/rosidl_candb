# Copyright 2026 Alessandro Biaggi
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Checks that the runtime guards survive ``python3 -O``.

Every check exercised here used to be an ``assert``, so an optimised
interpreter skipped it and the call either succeeded silently or died
somewhere further down with an error that named nothing. Each case runs a
snippet in a fresh ``-O`` interpreter and requires the exact diagnostic, which
a regression to ``assert`` cannot produce.
"""

import pathlib
import subprocess
import sys

import pytest

TESTS_DIR = pathlib.Path(__file__).resolve().parent.parent


def _fails(script, message):
    result = subprocess.run(
        [sys.executable, '-O', '-c', script],
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0, (
        'python3 -O did not fail, so the guard is not reachable when asserts '
        f'are stripped; stdout={result.stdout!r} stderr={result.stderr!r}'
    )
    assert message in result.stderr, (
        f'expected {message!r} in stderr, got {result.stderr!r}'
    )


ENTRY_POINTS = [
    ('rosidl_candb_generator_base._generate', 'generate'),
    ('rosidl_candb_generator_c._generate', 'generate'),
    ('rosidl_candb_generator_c._list_generated', 'list_generated'),
    ('rosidl_candb_generator_cpp._generate', 'generate'),
    ('rosidl_candb_adapter._translate', 'translate'),
]

BAD_PATHS = {
    'package_dir': (
        "import pathlib\n"
        "from {module} import {function} as f\n"
        "f(package_dir=pathlib.Path('relative'), package_name='p',\n"
        "  input_file=pathlib.Path('fixture.dbc'),\n"
        "  output_dir=pathlib.Path('out'))\n",
        "package_dir must be an absolute path, got 'relative'",
    ),
    'input_file': (
        "import pathlib\n"
        "from {module} import {function} as f\n"
        "f(package_dir=pathlib.Path('/tmp'), package_name='p',\n"
        "  input_file=pathlib.Path('/tmp/fixture.dbc'),\n"
        "  output_dir=pathlib.Path('out'))\n",
        "input_file must be relative to package_dir, got '/tmp/fixture.dbc'",
    ),
}


@pytest.mark.parametrize('module,function', ENTRY_POINTS)
@pytest.mark.parametrize('case', list(BAD_PATHS))
def test_entry_point_rejects_a_bad_path(module, function, case):
    script, message = BAD_PATHS[case]

    _fails(script.format(module=module, function=function), message)


TEMPLATE_ENTRY_POINTS = [
    ('rosidl_candb_generator_c._generate', 'generate'),
    ('rosidl_candb_generator_cpp._generate', 'generate'),
    ('rosidl_candb_adapter._translate', 'translate'),
]


@pytest.mark.parametrize('module,function', TEMPLATE_ENTRY_POINTS)
def test_entry_point_rejects_a_missing_template_directory(module, function):
    script = (
        "import pathlib\n"
        "from {module} import {function} as f\n"
        "f(package_dir=pathlib.Path({package_dir}), package_name='p',\n"
        "  input_file=pathlib.Path('resource/fixture.dbc'),\n"
        "  output_dir=pathlib.Path('/tmp/rosidl_candb_optimized_out'),\n"
        "  template_dir=pathlib.Path('/nonexistent-templates'))\n"
    ).format(module=module, function=function, package_dir=repr(str(TESTS_DIR)))

    _fails(script, "Template directory '/nonexistent-templates' does not exist")


# `generate_main` either re-raises the RuntimeError (base, cpp) or prints it and
# returns -1 (c), so the exit code assertion has to follow that split.
MAIN_ENTRY_POINTS = [
    ('rosidl_candb_generator_base._main', 'Error generating C code for', 'raise'),
    ('rosidl_candb_generator_c._main', 'Error generating C code for', 'return'),
    ('rosidl_candb_generator_cpp._main', 'Error generating C++ code for', 'raise'),
]


@pytest.mark.parametrize('module,message,mode', MAIN_ENTRY_POINTS)
def test_main_reports_files_that_were_not_written(module, message, mode):
    script = (
        "import pathlib\n"
        "import sys\n"
        "import {module} as m\n"
        "m.generate = lambda **kwargs: ["
        "pathlib.Path('/nonexistent/never_written.h')]\n"
        "rc = m.generate_main(\n"
        "    m.argparse.Namespace(template_dir=None),\n"
        "    {{'interface_tuples': ['/tmp:/tmp/fixture.dbc'], 'package_name': 'p',\n"
        "      'output_dir': pathlib.Path('/tmp/out')}})\n"
        "sys.exit(0 if rc == -1 else 3)\n"
    ).format(module=module)

    result = subprocess.run(
        [sys.executable, '-O', '-c', script],
        capture_output=True,
        text=True,
    )

    # The snippet exits 3 when generate_main() reports success, which is what a
    # stripped assertion leaves behind.
    if mode == 'return':
        assert result.returncode == 0, (
            'the missing output file was not reported; generate_main() returned 0, '
            f'stdout={result.stdout!r} stderr={result.stderr!r}'
        )
    else:
        assert result.returncode != 0, (
            'the missing output file was not reported; generate_main() returned 0, '
            f'stdout={result.stdout!r} stderr={result.stderr!r}'
        )
    assert message in result.stderr, (
        f'expected {message!r} in stderr, got {result.stderr!r}'
    )
    assert 'not all files were generated (/nonexistent/never_written.h)' in result.stderr


def test_deduce_signal_type_rejects_a_non_finite_maximum():
    script = (
        "from cantools.database.can import Signal\n"
        "from cantools.database.conversion import LinearConversion\n"
        "from rosidl_candb_pycommon import deduce_signal_type\n"
        "signal = Signal(name='Counter', start=0, length=8,\n"
        "                conversion=LinearConversion("
        "scale=float('inf'), offset=0.0, is_float=False))\n"
        "print(deduce_signal_type(signal, {'int': {False: {64: 'uint64'}}}, raw=False))\n"
    )

    _fails(script, "Invalid calculated maximum value of signal 'Counter': inf")
