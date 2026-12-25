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

"""Cross-checks the generated code against cantools on the canonical fixture.

The generated ``pack()``/``unpack()`` are exercised through
``test_interop_helper``, which CMake builds and points at; the expected bytes
and field values come from cantools itself on the same ``fixture.dbc``, so the
two implementations are compared against each other rather than against a table
copied into the test.
"""

import os
import pathlib
import subprocess

import cantools
import pytest

from rosidl_candb_pycommon import to_snake_case


PACKAGE_DIR = pathlib.Path(__file__).resolve().parents[1]
DB_FILE = PACKAGE_DIR / 'resource' / 'fixture.dbc'

HELPER_ENV_VAR = 'ROSIDL_CANDB_INTEROP_HELPER'

# Signal names as they appear in the DBC; the generated fields are their snake
# case form, which `to_snake_case` is the implementation of. Inactive
# multiplexer branches are listed with 0 so the same values reach both sides.
CASES = [
    ('SpeedFrame', {'Speed': 1234.0, 'Counter': 7, 'Temp': 100.0, 'Mode': 2, 'Gear': 3}),
    ('SpeedFrame', {'Speed': 0.0, 'Counter': 0, 'Temp': -40.0, 'Mode': 0, 'Gear': 0}),
    ('SpeedFrame', {'Speed': 6553.5, 'Counter': 255, 'Temp': 160.0, 'Mode': 3, 'Gear': 5}),
    ('MuxFrame', {'Sel': 0, 'ValueA': 513, 'ValueB': 0}),
    ('MuxFrame', {'Sel': 1, 'ValueA': 0, 'ValueB': 65535}),
]


@pytest.fixture(scope='module')
def database():
    return cantools.database.load_file(DB_FILE)


@pytest.fixture(scope='module')
def helper():
    # Built and pointed at by CMake; the executable lives in the workspace build
    # tree, so this suite only runs under `colcon test`. Failing rather than
    # skipping when the path is absent keeps a wiring mistake in
    # ament_add_pytest_test(... ENV ...) visible instead of silently green.
    path = os.environ.get(HELPER_ENV_VAR)
    if not path:
        pytest.fail(f'{HELPER_ENV_VAR} is not set; CMake must pass it in')
    if not os.access(path, os.X_OK):
        pytest.fail(f'{HELPER_ENV_VAR}={path} is not an executable')
    return path


def encoded_and_decoded(database, message_name, values):
    message = database.get_message_by_name(message_name)

    # ``strict=False`` because the dict carries the inactive multiplexer
    # branches too; cantools would otherwise reject values it does not encode.
    encoded = message.encode(values, strict=False)
    decoded = message.decode(encoded)

    # cantools only decodes the branches that are on the wire; the generated
    # struct has a field per signal, and the inactive ones keep the zero they
    # were initialised with.
    expected = {
        to_snake_case(signal.name): decoded.get(signal.name, 0)
        for signal in message.signals
    }

    return encoded, expected


def run_helper(helper, *arguments):
    completed = subprocess.run(
        [helper, *map(str, arguments)],
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    return completed.stdout.strip()


def parse_fields(text):
    return dict(item.split('=', 1) for item in text.split())


@pytest.mark.parametrize('message_name, values', CASES)
def test_cantools_bytes_decode_to_the_same_values(database, helper, message_name, values):
    encoded, expected = encoded_and_decoded(database, message_name, values)

    got = parse_fields(run_helper(helper, message_name, 'unpack', encoded.hex()))

    assert sorted(got) == sorted(expected)
    for field, value in expected.items():
        assert float(got[field]) == pytest.approx(value, rel=1e-6, abs=1e-6), field


@pytest.mark.parametrize('message_name, values', CASES)
def test_generated_bytes_match_cantools(database, helper, message_name, values):
    encoded, decoded = encoded_and_decoded(database, message_name, values)

    # Pack what cantools decoded, so a scale or offset mistake on either side
    # changes the bytes instead of cancelling out.
    arguments = [f'{field}={value}' for field, value in decoded.items()]

    assert run_helper(helper, message_name, 'pack', *arguments) == encoded.hex()
