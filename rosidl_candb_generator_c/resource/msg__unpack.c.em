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
// generated from rosidl_candb_generator_c/resource/msg__unpack.c.em
// generated code does not contain a copyright notice

@{
struct_name = naming_convention.struct(message.name)
length_name = naming_convention.length(message.name)
unpack_name = naming_convention.unpack(message.name)
}@
#include <stdio.h>

#include <@(package_name)/@(naming_convention.header_path(message.name))>
#include <@(package_name)/@(naming_convention.base_header_path())>

int @(unpack_name)(
        const uint8_t src[static @(length_name)],
        struct @(struct_name) dst[static 1]
) {
    struct @(naming_convention.base_struct(message.name)) pkt = {0};
    int r = -EINVAL;

    r = @(naming_convention.base_unpack(message.name))(&pkt, src, @(length_name));
    // The base unpack() reports zero on success; only pack() returns the length.
    if (r != 0) {
        fprintf(
                stderr,
                "%s: expected a decoded frame, got %d\n",
                __func__,
                r);
        return r < 0 ? r : -EINVAL;
    }

@[if message.signals]@
@[  for signal in message.signals]@
@{      base_field_name = naming_convention.base_field(struct_name, signal.name) }@
@{      field_name = naming_convention.field(struct_name, signal.name) }@
@{      scale = naming_convention.scale(struct_name, signal.name) }@
@{      offset = naming_convention.offset(struct_name, signal.name) }@
    dst->@(field_name) = @(scale) * pkt.@(base_field_name) + @(offset);
@[  end for]@

@[end if]@
    return r;
}
