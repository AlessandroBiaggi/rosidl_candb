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

import pytest

from rosidl_candb_adapter import translate


# The canonical fixture belongs to ``rosidl_candb_tests`` and is not copied
# here: the adapter has to translate exactly the database the rest of the
# suite generates code from.
PACKAGE_DIR = pathlib.Path(__file__).resolve().parents[2] / 'rosidl_candb_tests'
DB_FILE = pathlib.Path('resource') / 'fixture.dbc'

DBC_HEADER = '''\
VERSION ""

NS_ :
    CM_
    BA_DEF_
    BA_
    VAL_

BS_:

BU_: ECU_A ECU_B
'''

SPEED_FRAME = '''
BO_ 256 SpeedFrame: 8 ECU_A
 SG_ Speed : 0|16@1+ (0.1,0) [0|6553.5] "km/h" ECU_B
'''

# Two multiplexers in one message. cantools keeps both switches but drops the
# links between them, so the message loads with ``is_multiplexed()`` false while
# 'Top' and 'Inner' are still multiplexers: nested multiplexing, which has no
# IDL representation.
NESTED_FRAME = '''
BO_ 768 NestedFrame: 8 ECU_A
 SG_ Top M : 0|8@1+ (1,0) [0|255] "" ECU_B
 SG_ Inner m0M : 8|8@1+ (1,0) [0|255] "" ECU_B
 SG_ LeafA m0 : 16|8@1+ (1,0) [0|255] "" ECU_B
 SG_ LeafB m1 : 24|8@1+ (1,0) [0|255] "" ECU_B
'''

# ``translate()`` expands EmPy templates, and EmPy replaces ``sys.stdout`` with
# a proxy that does not recognise the stream pytest's capture gives the next
# test, so the second expansion in one process dies in ``installProxy()``. Run
# the expanding cases in a subprocess instead of weakening capture.
TRANSLATE_SCRIPT = '''
import json
import pathlib
import sys

from rosidl_candb_adapter import translate

arguments = json.loads(sys.argv[1])
results = translate(
    package_dir=pathlib.Path(arguments['package_dir']),
    package_name=arguments['package_name'],
    input_file=pathlib.Path(arguments['input_file']),
    output_dir=pathlib.Path(arguments['output_dir']),
    message_tuples=arguments.get('message_tuples'),
)

print(json.dumps([
    {
        'message_name': message_name,
        'plain_name': plain_file.name,
        'plain_text': plain_file.read_text(),
        'stamped_name': stamped_file.name,
        'stamped_text': stamped_file.read_text(),
        'signals': list(signal_field_names),
    }
    for message_name, plain_file, stamped_file, signal_field_names in results
]))
'''


def translate_in_subprocess(package_dir, package_name, input_file, output_dir,
                            message_tuples=None):
    completed = subprocess.run(
        [
            sys.executable,
            '-c',
            TRANSLATE_SCRIPT,
            json.dumps({
                'package_dir': str(package_dir),
                'package_name': package_name,
                'input_file': str(input_file),
                'output_dir': str(output_dir),
                'message_tuples': message_tuples,
            }),
        ],
        capture_output=True,
        check=True,
        text=True,
    )

    return json.loads(completed.stdout)


def assert_provenance(text, template):
    # Emitted first, one blank line, then the interface: the licence lives in
    # the template as ``@#`` comments and must never reach the output.
    lines = text.splitlines()

    assert lines[0] == f'// generated from {template}'
    assert lines[1] == '// generated code does not contain a copyright notice'
    assert lines[2] == ''
    assert 'Licensed under the Apache License' not in text


def test_translate_emits_a_plain_and_a_stamped_file_per_fixture_message(tmp_path):
    results = translate_in_subprocess(
        package_dir=PACKAGE_DIR,
        package_name='rosidl_candb_tests',
        input_file=DB_FILE,
        output_dir=tmp_path,
    )

    assert [result['message_name'] for result in results] == \
        ['SpeedFrame', 'MuxFrame']

    speed_frame, mux_frame = results

    assert speed_frame['plain_name'] == 'FixtureSpeedFrame.idl'
    assert speed_frame['stamped_name'] == 'FixtureSpeedFrameStamped.idl'
    assert mux_frame['plain_name'] == 'FixtureMuxFrame.idl'
    assert mux_frame['stamped_name'] == 'FixtureMuxFrameStamped.idl'

    assert 'struct FixtureSpeedFrame {' in speed_frame['plain_text']
    assert 'struct FixtureSpeedFrameStamped {' in speed_frame['stamped_text']

    assert_provenance(
        speed_frame['plain_text'],
        'rosidl_candb_adapter/resource/msg.idl.em',
    )
    assert_provenance(
        speed_frame['stamped_text'],
        'rosidl_candb_adapter/resource/msg_stamped.idl.em',
    )

    assert speed_frame['signals'] == \
        ['Speed', 'Counter', 'Temp', 'Mode', 'Gear']
    assert mux_frame['signals'] == ['Sel', 'ValueA', 'ValueB']


def test_translate_rejects_nested_multiplexing(tmp_path):
    (tmp_path / 'nested.dbc').write_text(DBC_HEADER + NESTED_FRAME)

    # No template is expanded before the guard fires, so this one stays
    # in-process to keep the exception type and message.
    with pytest.raises(ValueError) as excinfo:
        translate(
            package_dir=tmp_path,
            package_name='nested_db',
            input_file=pathlib.Path('nested.dbc'),
            output_dir=tmp_path / 'output',
        )

    reason = str(excinfo.value)

    assert "Message 'NestedFrame'" in reason
    assert "in 'nested.dbc'" in reason
    assert 'has no multiplexed layout' in reason
    assert "(multiplexer signals: 'Top', 'Inner')" in reason
    assert not (tmp_path / 'output').exists()


def test_translate_rejects_the_nested_frame_only_when_it_is_selected(tmp_path):
    package_dir = tmp_path / 'package'
    package_dir.mkdir()
    (package_dir / 'mixed.dbc').write_text(
        DBC_HEADER + SPEED_FRAME + NESTED_FRAME
    )
    output_dir = tmp_path / 'output'

    results = translate_in_subprocess(
        package_dir=package_dir,
        package_name='mixed_db',
        input_file=pathlib.Path('mixed.dbc'),
        output_dir=output_dir,
        message_tuples=[f'{package_dir}:mixed.dbc:SpeedFrame'],
    )

    assert [result['message_name'] for result in results] == ['SpeedFrame']
    assert sorted(path.name for path in output_dir.rglob('*.idl')) == \
        ['MixedSpeedFrame.idl', 'MixedSpeedFrameStamped.idl']
