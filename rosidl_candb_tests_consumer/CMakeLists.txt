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
project(rosidl_candb_tests_consumer)

find_package(ament_cmake REQUIRED)
find_package(rosidl_candb_tests REQUIRED)

if (BUILD_TESTING)
    # No build tree and no hard-coded target names: these two variables are
    # what rosidl_export_typesupport_targets() published into the installed
    # package, so a downstream package can reach the generators this way.
    foreach (_generator rosidl_candb_generator_cpp rosidl_candb_generator_c)
        if (NOT rosidl_candb_tests_TARGETS__${_generator})
            message(FATAL_ERROR
                    "rosidl_candb_tests did not export ${_generator}")
        endif ()
    endforeach ()
    unset(_generator)

    add_executable(test_consumer_cpp test/test_consumer.cpp)
    ament_target_dependencies(test_consumer_cpp rosidl_candb_tests)
    target_link_libraries(test_consumer_cpp
            "${rosidl_candb_tests_TARGETS__rosidl_candb_generator_cpp}"
    )
    add_test(NAME test_consumer_cpp COMMAND test_consumer_cpp)

    add_executable(test_consumer_c test/test_consumer.c)
    ament_target_dependencies(test_consumer_c rosidl_candb_tests)
    target_link_libraries(test_consumer_c
            "${rosidl_candb_tests_TARGETS__rosidl_candb_generator_c}"
    )
    add_test(NAME test_consumer_c COMMAND test_consumer_c)
endif ()

ament_package()
