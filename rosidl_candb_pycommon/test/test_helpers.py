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

import cantools
import pytest

from rosidl_candb_pycommon import (
    CaseStyle,
    NamingConvention,
    TemplateContext,
    filter_messages,
    filter_tuple,
    filter_tuples,
    to_camel_case,
    to_case_style,
    to_pascal_case,
    to_snake_case,
)


# SpeedFrame is sent by ECU_A and received by ECU_B. Broadcast has no sender at
# all and Silent has neither sender nor receiver, so node filtering keeps both
# while ``strict`` drops Silent.
DBC = '''VERSION ""


NS_ :
    CM_

BS_:

BU_: ECU_A ECU_B

BO_ 256 SpeedFrame: 8 ECU_A
 SG_ Speed : 0|16@1+ (0.1,0) [0|6553.5] "km/h" ECU_B

BO_ 512 Broadcast: 8 Vector__XXX
 SG_ Value : 0|8@1+ (1,0) [0|255] "" ECU_B

BO_ 768 Silent: 8 Vector__XXX
 SG_ X : 0|8@1+ (1,0) [0|255] "" Vector__XXX
'''


def _messages():
    return cantools.database.load_string(DBC, 'dbc').messages


@pytest.mark.parametrize(
    ('text', 'convert', 'expected'),
    [
        ('hello_world', to_camel_case, 'helloWorld'),
        ('SPEED_FRAME', to_camel_case, 'speedFrame'),
        ('hello_world', to_pascal_case, 'HelloWorld'),
        ('speed_frame', to_pascal_case, 'SpeedFrame'),
        ('HelloWorld', to_snake_case, 'hello_world'),
        ('SpeedFrame2', to_snake_case, 'speed_frame_2'),
        ('speed_frame', to_snake_case, 'speed_frame'),
    ],
)
def test_case_style_conversions(text, convert, expected):
    assert convert(text) == expected


def test_case_conversions_split_leading_digits():
    assert to_camel_case('2nd value') == '2ndValue'
    assert to_pascal_case('2nd value') == '2ndValue'


def test_to_case_style_dispatches_by_enum():
    assert to_case_style('hello_world', CaseStyle.camel) == 'helloWorld'
    assert to_case_style('hello_world', CaseStyle.pascal) == 'HelloWorld'
    assert to_case_style('HelloWorld', CaseStyle.snake) == 'hello_world'


def test_to_case_style_rejects_an_unknown_style():
    with pytest.raises(ValueError, match='Unknown case style'):
        to_case_style('hello_world', 'kebab')


def test_naming_convention_constant_skips_none_and_uses_glue():
    assert NamingConvention.constant('pkg', None, 'SpeedFrame', 'SPEED') == \
        'pkg__SpeedFrame__SPEED'
    assert NamingConvention.constant('2nd', 'Value', glue='_') == 'c_2nd_Value'
    assert NamingConvention.constant() == ''


def test_filter_tuples_delegates_and_places_the_separator():
    assert filter_tuples(allowed=['A', 'B'], tuples=['pkg::A', 'pkg::B'], separator='::') == \
        ['A', 'B']
    assert filter_tuple('base.dbc', allowed=['A'], tuple='base.dbc:A') == 'A'

    with pytest.raises(ValueError, match='Unknown value'):
        filter_tuples(allowed=['A'], tuples=['base.dbc'], separator=':')


@pytest.mark.parametrize(('nodes', 'expected'), [
    (['ECU_A'], ['SpeedFrame', 'Broadcast', 'Silent']),
    (['ECU_B'], ['SpeedFrame', 'Broadcast', 'Silent']),
    (['ECU_Z'], ['Broadcast', 'Silent']),
])
def test_filter_messages_keeps_messages_touching_the_node(nodes, expected):
    assert [m.name for m in filter_messages(_messages(), node_names=nodes)] == expected


def test_filter_messages_restricts_by_name():
    assert [
        m.name for m in filter_messages(_messages(), message_names=['SpeedFrame'])
    ] == ['SpeedFrame']


def test_filter_messages_strict_drops_messages_without_nodes():
    assert [m.name for m in filter_messages(_messages(), strict=True)] == \
        ['SpeedFrame', 'Broadcast']


def test_template_context_evaluates_and_expands_template(tmp_path):
    template = tmp_path / 'template.em'
    template.write_text('Hello @(name)!')

    context = TemplateContext(resolve_paths=[tmp_path])

    assert context.evaluate_template('template.em', {'name': 'World'}, None) == 'Hello World!'

    output = tmp_path / 'generated' / 'output.txt'
    context.expand_template('template.em', output, {'name': 'ROS'})
    assert output.read_text() == 'Hello ROS!'
