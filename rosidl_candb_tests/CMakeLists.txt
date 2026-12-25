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
project(rosidl_candb_tests)

find_package(ament_cmake REQUIRED)
# The wrapper finds rosidl_candb_cmake and both generators; this package needs
# nothing else to generate interfaces.
find_package(rosidl_candb_default_generators REQUIRED)

if (BUILD_TESTING)
    rosidl_candb_generate_interfaces(${PROJECT_NAME}
            "resource/fixture.dbc"
    )

    find_package(ament_cmake_gtest REQUIRED)
    find_package(ament_cmake_pytest REQUIRED)

    # Supported way to reach the generated libraries of this package: resolve
    # the exported typesupport target instead of spelling out
    # "<target>__rosidl_candb_generator_cpp".
    rosidl_get_typesupport_target(cpp_typesupport_target
            "${PROJECT_NAME}" "rosidl_candb_generator_cpp"
    )
    rosidl_get_typesupport_target(c_typesupport_target
            "${PROJECT_NAME}" "rosidl_candb_generator_c"
    )

    ament_add_pytest_test(test_filtering test/test_filtering.py)

    # Lets test_interop.py drive the generated pack()/unpack() against cantools;
    # the path goes in through the environment because the executable only
    # exists in the build tree.
    add_executable(test_interop_helper test/test_interop_helper.cpp)
    target_link_libraries(test_interop_helper
            "${cpp_typesupport_target}"
    )
    # The runtime guards must stay live under `python3 -O`, where `assert`
    # statements disappear.
    ament_add_pytest_test(test_optimized test/test_optimized.py)

    ament_add_pytest_test(test_interop test/test_interop.py
            ENV "ROSIDL_CANDB_INTEROP_HELPER=${CMAKE_CURRENT_BINARY_DIR}/test_interop_helper"
    )

    ament_add_gtest(test_codegen_cpp test/test_codegen.cpp)
    target_link_libraries(test_codegen_cpp
            "${cpp_typesupport_target}"
    )

    add_executable(test_codegen_c test/test_codegen.c)
    target_link_libraries(test_codegen_c
            "${c_typesupport_target}"
    )
    add_test(NAME test_codegen_c COMMAND test_codegen_c)
endif ()

ament_package()
