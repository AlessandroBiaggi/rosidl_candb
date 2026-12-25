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

from rosidl_candb_pycommon.utils import escape, message_constants, not_none


# ``GenSigStartValue`` is scaled by cantools, so ``Level`` starts at 20 and not
# at the raw 5. The ``Mode`` choices exercise the sort by value, and
# 'Standby  Mode' becomes 'Standby Mode' once inner whitespace is collapsed.
# The ``State`` choices collapse onto the same name ('Run Mode') once inner
# whitespace is collapsed and the ends are stripped.
DBC = '''VERSION ""


NS_ :
    CM_
    BA_DEF_
    BA_
    VAL_
    BA_DEF_DEF_

BS_:

BU_: ECU

BO_ 256 Status: 8 ECU
 SG_ Level : 0|8@1+ (2,10) [0|255] "" ECU
 SG_ Mode : 8|8@1+ (1,0) [0|3] "" ECU
 SG_ State : 16|8@1+ (1,0) [0|2] "" ECU

VAL_ 256 Mode 2 "Standby  Mode" 1 "On" 0 "Off";
VAL_ 256 State 2 "Run Mode" 1 " Run  Mode ";

BA_DEF_ SG_ "GenSigStartValue" INT 0 65535;
BA_DEF_DEF_ "GenSigStartValue" 0;
BA_ "GenSigStartValue" SG_ 256 Level 5;
'''


def _message():
    return cantools.database.load_string(DBC, 'dbc').get_message_by_name('Status')


def _signal(message, name):
    return next(signal for signal in message.signals if signal.name == name)


def test_not_none():
    assert not_none('')
    assert not_none(0)
    assert not_none([])
    assert not not_none(None)


def test_escape_without_quote_returns_repr():
    assert escape("text with 'quotes'") == repr("text with 'quotes'")
    assert escape('plain') == repr('plain')


def test_escape_escapes_the_requested_quote_character():
    assert escape('say "hi"', quote='"') == '\'say \\"hi\\"\''
    assert escape("it's", quote="'") == '"it\\\'s"'


def test_message_constants_reads_scale_offset_and_initial():
    message = _message()
    constants = message_constants(message)

    level = constants[_signal(message, 'Level')]

    assert level['scale'] == 2
    assert level['offset'] == 10
    assert level['initial'] == 20
    assert 'invalid' not in level
    assert 'choices' not in level


def test_message_constants_sorts_choices_by_value_and_normalises_names():
    message = _message()
    mode = message_constants(message)[_signal(message, 'Mode')]

    assert [choice.value for choice in mode['choices']['Off']] == [0]
    assert [choice.value for choice in mode['choices']['On']] == [1]
    assert [choice.value for choice in mode['choices']['Standby Mode']] == [2]


def test_message_constants_groups_choices_sharing_a_normalised_name():
    message = _message()
    state = message_constants(message)[_signal(message, 'State')]

    assert list(state['choices']) == ['Run Mode']
    assert [choice.value for choice in state['choices']['Run Mode']] == [1, 2]
