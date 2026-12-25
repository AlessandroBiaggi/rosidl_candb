@# Copyright 2026 Alessandro Biaggi
@#
@# Licensed under the Apache License, Version 2.0 (the "License");
@# you may not use this file except in compliance with the License.
@# You may obtain a copy of the License at
@#
@#     http://www.apache.org/licenses/LICENSE-2.0
@#
@# Unless required by applicable law or agreed to in writing, software
@# distributed under the License is distributed on an "AS IS" BASIS,
@# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
@# See the License for the specific language governing permissions and
@# limitations under the License.
@# Template context - IdlNamingConvention, included via TEMPLATE()
@# from msg.idl.em and msg_stamped.idl.em:
@#   globals - package_name, relative_input_file, database_name, node_names,
@#             naming_convention
@#   locals  - message
@{
from rosidl_candb_pycommon.utils import escape

from rosidl_candb_adapter import deduce_idl_type

struct_name = naming_convention.struct(message.name)
}@
@@verbatim(language="comment", text=
    "@(escape(message.name, quote='"'))\n"
    "\n"
@[if message.comments]@
    "Comments:\n"
@[  for language, comment in message.comments.items()]@
@{      language = escape(language, quote='"') }@
    " - @(language ? f"{language}: ")@(escape(comment, quote='"'))\n"
@[  end for]@
    "\n"
    "Database: @(escape(database_name, quote='"'))\n"
@[end if]@
    "Cycle Time: @(message.cycle_time ? f"{message.cycle_time} ms" ! "Event")\n"
@[if message.senders]@
    "Senders:\n"
@[  for node in message.senders]@
    " - @(escape(node, quote='"'))\n"
@[  end for]@
@[end if]@
@[if message.receivers]@
    "Receivers:\n"
@[  for node in message.receivers]@
    " - @(escape(node, quote='"'))\n"
@[  end for]@
@[end if]@
    "\n")
struct @(struct_name) {
@[if message.signals]@
@[  for signal in message.signals]@
@{      signal_idl_type = deduce_idl_type(signal)}@
    @@verbatim(language="comment", text=
        "@(escape(signal.name, quote='"'))\n"
        "\n"
@[      if signal.comments]@
        "Comments:\n"
@[      for language, comment in signal.comments.items()]@
        " - @(language ? f"{language}: ")@(escape(comment, quote='"'))\n"
@[      end for]@
        "\n"
@[      end if]@
        "Range: @(signal.minimum)..@(signal.maximum)\n"
@[      if signal.unit]@
        "Unit: @(escape(signal.unit, quote='"'))\n"
@[      end if]@
        "\n")
    @(signal_idl_type) @(naming_convention.field(message.name, signal.name));

@[  end for]@
@[else]@
    uint8 structure_needs_at_least_one_member;
@[end if]@
};@
