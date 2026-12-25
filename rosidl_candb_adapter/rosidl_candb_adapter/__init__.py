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

from . import command

from ._deduce_idl_type import deduce_idl_type, CAN_SIGNAL_TYPES_TO_IDL
from ._format_idl_constant import format_idl_constant
from ._idl_naming_convention import IdlNamingConvention
from ._translate import translate

from ._main import main


__all__ = [
    # modules
    'command',
    # format idl constant
    'format_idl_constant',
    # type deduction
    'deduce_idl_type',
    'CAN_SIGNAL_TYPES_TO_IDL',
    # naming convention
    'IdlNamingConvention',
    # translation
    'translate',
    # main
    'main',
]
