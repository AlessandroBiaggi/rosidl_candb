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

import json
import pathlib
import subprocess
import sys
import tempfile

import pytest

from rosidl_candb_generator_c._list_generated import list_generated as list_c
from rosidl_candb_generator_cpp._list_generated import list_generated as list_cpp
from rosidl_candb_pycommon import filter_tuple


PACKAGE_DIR = pathlib.Path(__file__).resolve().parent.parent
DB_FILE = pathlib.Path('resource') / 'fixture.dbc'
ALLOWED = ['MuxFrame', 'SpeedFrame']

# ``generate()`` expands EmPy templates, and EmPy replaces ``sys.stdout`` with a
# proxy that breaks under pytest's capture. Run it in a subprocess instead of
# weakening the capture for the whole suite.
GENERATE_SCRIPT = """
import json
import pathlib
import sys

module = sys.argv[1]
arguments = json.loads(sys.argv[2])

generate = __import__(module, fromlist=['generate']).generate
paths = generate(
    package_dir=pathlib.Path(arguments['package_dir']),
    package_name=arguments['package_name'],
    input_file=pathlib.Path(arguments['input_file']),
    output_dir=pathlib.Path(arguments['output_dir']),
    node_tuples=arguments.get('node_tuples'),
    message_tuples=arguments.get('message_tuples'),
    strict=arguments.get('strict', False),
)

print(json.dumps(sorted(str(path.resolve()) for path in paths)))
"""


def generate_paths(module, arguments):
    completed = subprocess.run(
        [sys.executable, '-c', GENERATE_SCRIPT, module, json.dumps(arguments)],
        capture_output=True,
        check=True,
        text=True,
    )

    return {pathlib.Path(path) for path in json.loads(completed.stdout)}


def test_valid_tuple_returns_its_value():
    assert filter_tuple(
        str(PACKAGE_DIR), str(DB_FILE),
        allowed=ALLOWED,
        tuple=f'{PACKAGE_DIR}:{DB_FILE}:SpeedFrame',
    ) == 'SpeedFrame'


def test_wrong_package_directory_is_rejected():
    with pytest.raises(ValueError, match='expected it to start with'):
        filter_tuple(
            str(PACKAGE_DIR), str(DB_FILE),
            allowed=ALLOWED,
            tuple=f'{PACKAGE_DIR}-typo:{DB_FILE}:SpeedFrame',
        )


def test_wrong_database_file_is_rejected():
    with pytest.raises(ValueError, match='expected it to start with'):
        filter_tuple(
            str(PACKAGE_DIR), str(DB_FILE),
            allowed=ALLOWED,
            tuple=f'{PACKAGE_DIR}:other.dbc:SpeedFrame',
        )


def test_unknown_value_lists_the_candidates():
    with pytest.raises(ValueError, match='MuxFrame, SpeedFrame'):
        filter_tuple(
            str(PACKAGE_DIR), str(DB_FILE),
            allowed=ALLOWED,
            tuple=f'{PACKAGE_DIR}:{DB_FILE}:SpeedFram',
        )


def test_tuple_without_a_value_raises_value_error():
    with pytest.raises(ValueError, match='expected at least'):
        filter_tuple(
            str(PACKAGE_DIR), str(DB_FILE),
            allowed=ALLOWED,
            tuple=f'{PACKAGE_DIR}:{DB_FILE}',
        )


CASES = {
    'unfiltered': {},
    'message_tuples': {'message_tuples': [f'{PACKAGE_DIR}:{DB_FILE}:MuxFrame']},
    'node_tuples': {'node_tuples': [f'{PACKAGE_DIR}:{DB_FILE}:ECU_B']},
    'strict': {'strict': True},
}


@pytest.mark.parametrize('module, list_generated', [
    ('rosidl_candb_generator_cpp._generate', list_cpp),
    ('rosidl_candb_generator_c._generate', list_c),
])
@pytest.mark.parametrize('case', sorted(CASES))
def test_list_generated_matches_generate(module, list_generated, case):
    with tempfile.TemporaryDirectory() as output_dir:
        arguments = dict(
            package_dir=str(PACKAGE_DIR),
            package_name='rosidl_candb_tests',
            input_file=str(DB_FILE),
            output_dir=output_dir,
        )
        arguments.update(CASES[case])

        generated = generate_paths(module, arguments)
        listed = {
            path.resolve()
            for path in list_generated(
                package_dir=PACKAGE_DIR,
                package_name=arguments['package_name'],
                input_file=DB_FILE,
                output_dir=pathlib.Path(output_dir),
                node_tuples=arguments.get('node_tuples'),
                message_tuples=arguments.get('message_tuples'),
                strict=arguments.get('strict', False),
            )
        }

    assert listed == generated
