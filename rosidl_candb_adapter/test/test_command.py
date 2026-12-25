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

import importlib.metadata

import pathlib
import subprocess
import sys

import pytest

from rosidl_cli.command.translate.extensions import load_translate_extensions

from rosidl_candb_adapter import translate


EXTENSIONS = {
    # entry point name: (symbol in rosidl_candb_adapter.command, input format)
    'arxml2idl': ('TranslateArxmlToIdl', 'arxml'),
    'dbc2idl': ('TranslateDbcToIdl', 'dbc'),
    'kcd2idl': ('TranslateKcdToIdl', 'kcd'),
    'sym2idl': ('TranslateSymToIdl', 'sym'),
    'cdd2idl': ('TranslateCddToIdl', 'cdd'),
}

MINIMAL_DBC = '''\
VERSION ""

NS_ :

BS_:

BU_: ECU_A

BO_ 256 SpeedFrame: 8 ECU_A
 SG_ Speed : 0|16@1+ (0.1,0) [0|6553.5] "km/h" ECU_A
'''

PACKAGE_XML = '''\
<?xml version="1.0"?>
<package format="3">
  <name>fixture_db</name>
  <version>0.0.0</version>
  <description>fixture</description>
  <maintainer email="maintainer@example.com">maintainer</maintainer>
  <license>Apache-2.0</license>
</package>
'''

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / 'bin' / 'rosidl_candb_adapter'


def run_script(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize('name', sorted(EXTENSIONS))
def test_entry_point_is_registered_and_loads(name):
    symbol, input_format = EXTENSIONS[name]
    entry_points = importlib.metadata.entry_points().select(
        group='rosidl_cli.command.translate.extensions',
    )
    targets = {e.name: e.value for e in entry_points}

    assert targets[name] == f'rosidl_candb_adapter.command:{symbol}'

    extension = load_translate_extensions(specs=[name], strict=True)[0]
    assert extension.input_format == input_format
    assert extension.output_format == 'idl'


def test_translate_emits_plain_and_stamped_files(tmp_path):
    (tmp_path / 'fixture.dbc').write_text(MINIMAL_DBC)

    output_dir = tmp_path / 'output'
    name_and_files_and_signals = translate(
        package_dir=tmp_path,
        package_name='fixture_db',
        input_file=pathlib.Path('fixture.dbc'),
        output_dir=output_dir,
    )

    assert len(name_and_files_and_signals) == 1
    message_name, idl_file, stamped_idl_file, signal_field_names = \
        name_and_files_and_signals[0]

    assert message_name == 'SpeedFrame'
    assert idl_file.name == 'FixtureSpeedFrame.idl'
    assert stamped_idl_file.name == 'FixtureSpeedFrameStamped.idl'
    assert idl_file.parent.name == 'msg'
    assert idl_file.read_text() and stamped_idl_file.read_text()
    assert list(signal_field_names) == ['Speed']


def test_script_exits_zero_when_every_file_converts(tmp_path):
    (tmp_path / 'package.xml').write_text(PACKAGE_XML)
    (tmp_path / 'fixture.dbc').write_text(MINIMAL_DBC)

    completed = run_script(tmp_path / 'fixture.dbc')

    assert completed.returncode == 0, completed.stderr
    assert (tmp_path / 'msg' / 'FixtureSpeedFrame.idl').exists()


def test_script_exits_nonzero_when_a_file_fails(tmp_path):
    (tmp_path / 'package.xml').write_text(PACKAGE_XML)
    (tmp_path / 'broken.dbc').write_text('BO_ not a database\n')

    completed = run_script(tmp_path / 'broken.dbc')

    assert completed.returncode != 0
    assert "Could not convert" in completed.stderr
