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

cmake_minimum_required(VERSION 3.8)
project(rosidl_candb_default_generators NONE)

find_package(ament_cmake REQUIRED)

# Nothing is built here: the package only pulls the generators in, so the work
# happens in ${PROJECT_NAME}-extras.cmake at the consumer's configure time.
ament_package(
        CONFIG_EXTRAS "${PROJECT_NAME}-extras.cmake.in"
)
