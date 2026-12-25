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

from typing import Any

from cantools.database.namedsignalvalue import NamedSignalValue

from ._deduce_idl_type import CAN_SIGNAL_TYPES_TO_IDL


def format_idl_constant(v: Any, idl_type: str) -> str:
    if isinstance(v, NamedSignalValue):
        v = v.value

    if idl_type == CAN_SIGNAL_TYPES_TO_IDL['bool']:
        return 'TRUE' if bool(v) else 'FALSE'
    elif idl_type in CAN_SIGNAL_TYPES_TO_IDL['float'].values():
        return f"{float(v)}"
    elif (
            idl_type in CAN_SIGNAL_TYPES_TO_IDL['int'][True].values()
            or
            idl_type in CAN_SIGNAL_TYPES_TO_IDL['int'][False].values()
    ):
        try:
            return f"{int(v)}"
        except Exception as e:
            raise ValueError(f"type: {type(v)} repr: {repr(v)}") from e
    else:
        raise ValueError(f"Unsupported IDL type '{idl_type}' for constant value '{v}'")
