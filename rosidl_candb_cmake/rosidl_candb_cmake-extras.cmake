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

find_package(ament_cmake QUIET REQUIRED)
find_package(rosidl_cmake QUIET REQUIRED)
find_package(rosidl_candb_adapter QUIET REQUIRED)
find_package(rosidl_candb_pycommon QUIET REQUIRED)

find_package(std_msgs QUIET REQUIRED)

ament_register_extension(
        "ament_package"
        "rosidl_candb_cmake"
        "rosidl_candb_cmake_package_hook.cmake"
)

include("${rosidl_candb_cmake_DIR}/rosidl_candb_write_generator_arguments.cmake")
include("${rosidl_candb_cmake_DIR}/rosidl_candb_generate_interfaces.cmake")
