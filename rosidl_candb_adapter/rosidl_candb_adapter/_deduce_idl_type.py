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

from typing import TYPE_CHECKING

from rosidl_candb_pycommon import deduce_signal_type

if TYPE_CHECKING:
    import cantools.database

CAN_SIGNAL_TYPES_TO_IDL = {
    'bool': 'boolean',
    'float': {32: 'float', 64: 'double'},
    'int': {
        True: {8: 'int8', 16: 'int16', 32: 'int32', 64: 'int64'},
        False: {8: 'uint8', 16: 'uint16', 32: 'uint32', 64: 'uint64'},
    },
}

def deduce_idl_type(
        signal: 'cantools.database.Signal',
        *,
        raw: bool = False
) -> str:
    return deduce_signal_type(
        signal=signal,
        types=CAN_SIGNAL_TYPES_TO_IDL,
        raw=raw,
    )
