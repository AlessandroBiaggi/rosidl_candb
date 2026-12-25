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
@# Template context - IdlNamingConvention, from _translate.translate():
@#   globals - package_name, relative_input_file, database_name, node_names,
@#             naming_convention
@#   locals  - message
@# Included via TEMPLATE(): struct__stamped.idl.em, struct__constants.idl.em
// generated from rosidl_candb_adapter/resource/msg_stamped.idl.em
// generated code does not contain a copyright notice

#include <std_msgs/msg/Header.idl>
#include <@(package_name)/@(naming_convention.idl_path(message.name))>

module @(package_name) {
    module msg {

@TEMPLATE(
    'struct__constants.idl.em',
    message=message,
    struct_name=naming_convention.stamped_struct(message.name),
)

@TEMPLATE(
    'struct__stamped.idl.em',
    message=message,
)

    };
};
