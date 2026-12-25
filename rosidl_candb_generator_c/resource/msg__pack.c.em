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
@# Template context - CNamingConvention, from _generate.generate():
@#   globals - package_name, relative_input_file, database_name, node_names,
@#             messages, naming_convention
@#   locals  - message
// generated from rosidl_candb_generator_c/resource/msg__pack.c.em
// generated code does not contain a copyright notice

@{
from rosidl_candb_pycommon import to_snake_case

struct_name = naming_convention.struct(message.name)
length_name = naming_convention.length(message.name)
pack_name = naming_convention.pack(message.name)
}@
#include <stdio.h>

#include <@(package_name)/@(naming_convention.header_path(message.name))>
#include <@(package_name)/@(naming_convention.base_header_path())>

int @(pack_name)(
        const struct @(struct_name) src[static 1],
        uint8_t dst[static @(length_name)]
) {
    struct @(naming_convention.base_struct(message.name)) pkt = {0};
    int r = -EINVAL;

@[if message.signals]@
@[  for signal in message.signals]@
@{      base_field_name = naming_convention.base_field(message.name, signal.name) }@
@{      field_name = naming_convention.field(message.name, signal.name) }@
@{      scale = naming_convention.scale(struct_name, signal.name) }@
@{      offset = naming_convention.offset(struct_name, signal.name) }@
    pkt.@(base_field_name) = (src->@(field_name) - @(offset)) / @(scale);
@[  end for]@

@[end if]@
    r = @(naming_convention.base_pack(message.name))(dst, &pkt, @(length_name));
    if (r != @(length_name)) {
        fprintf(
                stderr,
                "%s: expected %d packed bytes, got %d\n",
                __func__,
                @(length_name),
                r);
        return r < 0 ? r : -EINVAL;
    }

    return r;
}
