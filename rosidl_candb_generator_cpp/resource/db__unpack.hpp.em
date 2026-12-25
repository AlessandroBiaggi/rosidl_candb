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
@# Template context - CppNamingConvention, from _generate.generate():
@#   globals - package_name, relative_input_file, database_name, node_names,
@#             messages, naming_convention
@#   locals  - none
@# Included via TEMPLATE(): einval.h.em
// generated from rosidl_candb_generator_cpp/resource/db__unpack.hpp.em
// generated code does not contain a copyright notice

@{
header_guard = naming_convention.header_guard(database_name, 'unpack')
namespace = naming_convention.namespace()
unpack_decl_name = naming_convention.unpack_decl()

message_template_name = 'MsgT'
length_name = naming_convention.length(message_template_name)
}@
#ifndef @(header_guard)
#define @(header_guard)

#include <cstddef>
#include <cstdint>

#include <array>
#include <span>
#include <type_traits>
#include <vector>

@TEMPLATE('einval.h.em')

@[for message in messages]@
#include <@(package_name)/@(naming_convention.message_unpack_header_path(message.name))>
@[end for]@

namespace @(package_name)::@(namespace) {

    template<typename @(message_template_name), const std::size_t N>
    int @(unpack_decl_name)(
            const std::array<std::uint8_t, N> &src,
            @(message_template_name) &dst,
            std::enable_if_t<(N >= @(length_name)), int> = 0
    ) noexcept {
        return @(unpack_decl_name)<N>(src.data(), dst);
    }

    template<typename @(message_template_name), typename AllocatorT>
    int @(unpack_decl_name)(
            const std::vector<std::uint8_t, AllocatorT> &src,
            @(message_template_name) &dst
    ) {
        if (src.size() < @(length_name)) {
            return -EINVAL;
        }
        return @(unpack_decl_name)<@(length_name)>(src.data(), dst);
    }

#if __cplusplus >= 202002L
    template<typename @(message_template_name)>
    int @(unpack_decl_name)(
            const std::span<std::uint8_t, @(length_name)> src,
            @(message_template_name) &dst
    ) noexcept {
        return @(unpack_decl_name)<@(length_name)>(src.data(), dst);
    }
#endif // __cplusplus >= 202002L

}  // namespace @(package_name)::@(namespace)

#endif  // @(header_guard)
