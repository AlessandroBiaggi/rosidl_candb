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
// generated from rosidl_candb_generator_c/resource/msg.h.em
// generated code does not contain a copyright notice

@{
header_guard = naming_convention.header_guard(message.name)
struct_name = naming_convention.struct(message.name)

length_name = naming_convention.length(message.name)

pack_name = naming_convention.pack(message.name)
unpack_name = naming_convention.unpack(message.name)
}@
#ifndef @(header_guard)
#define @(header_guard)

#ifdef __cplusplus
extern "C" {
#endif

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

#include <@(package_name)/@(naming_convention.struct_header_path(message.name))>
#include <@(package_name)/@(naming_convention.visibility_control_header())>

@(naming_convention.visibility_control_public())
int @(pack_name)(
        const struct @(struct_name) [static 1],
        uint8_t [static @(length_name)]
);

@(naming_convention.visibility_control_public())
int @(unpack_name)(
        const uint8_t [static @(length_name)],
        struct @(struct_name) [static 1]
);

#ifdef __cplusplus
}
#endif

#endif // @(header_guard)
