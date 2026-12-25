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

from typing import Iterable

import pathlib
import cantools.database

from ament_index_python import get_package_share_directory

from rosidl_candb_pycommon import \
    TemplateContext, \
    filter_messages, \
    filter_tuples

from ._idl_naming_convention import IdlNamingConvention


def translate(
        *,
        package_dir: pathlib.Path,
        package_name: str,
        input_file: pathlib.Path,
        output_dir: pathlib.Path,
        template_dir: pathlib.Path = None,
        node_tuples: Iterable[str] = None,
        message_tuples: Iterable[str] = None,
        strict: bool = False,
) -> Iterable[tuple[str, pathlib.Path, pathlib.Path, dict[str, str]]]:
    if not package_dir.is_absolute():
        raise ValueError(f"package_dir must be an absolute path, got '{package_dir}'")
    if input_file.is_absolute():
        raise ValueError(f"input_file must be relative to package_dir, got '{input_file}'")

    try:
        abs_input_file = (package_dir / input_file).absolute()
        db = cantools.database.load_file(
            filename=str(abs_input_file)
        )
    except cantools.database.UnsupportedDatabaseFormatError as e:
        raise RuntimeError(f"Error loading database file '{input_file}'") from e

    node_names = [n.name for n in db.nodes]
    if node_tuples is not None:
        node_names = filter_tuples(
            str(package_dir),
            str(input_file),
            allowed=node_names,
            tuples=node_tuples
        )

    message_names = None
    if message_tuples is not None:
        message_names = filter_tuples(
            str(package_dir),
            str(input_file),
            allowed=[m.name for m in db.messages],
            tuples=message_tuples
        )

    if template_dir is None:
        share_dir = get_package_share_directory('rosidl_candb_adapter')
        share_dir = pathlib.Path(share_dir)
        template_dir = share_dir / 'resource'

    if not template_dir.is_dir():
        raise RuntimeError(f"Template directory '{template_dir}' does not exist")

    messages = filter_messages(
        messages=db.messages,
        node_names=node_names,
        message_names=message_names,
        strict=strict,
    )

    for message in messages:
        multiplexer_names = [s.name for s in message.signals if s.is_multiplexer]

        if multiplexer_names and not message.is_multiplexed():
            raise ValueError(
                f"Message '{message.name}' in '{input_file}' declares "
                f"multiplexer signals but has no multiplexed layout, which "
                f"nested multiplexing produces and cannot be represented "
                f"(multiplexer signals: "
                f"{', '.join(map(repr, multiplexer_names))})"
            )

    database_name = input_file.stem
    naming_convention = IdlNamingConvention(
        package_name=package_name,
        database_name=database_name
    )

    template_ctx = TemplateContext(
        resolve_paths=[template_dir],
        globals={
            'package_name': package_name,
            'relative_input_file': input_file,
            'database_name': database_name,
            'node_names': node_names,
            'naming_convention': naming_convention,
        },
    )
    output_names_and_files = []

    for message in messages:
        output_file = output_dir / naming_convention.idl_path(message.name)
        output_file = output_file.resolve().absolute()

        stamped_output_file = output_dir / naming_convention.stamped_idl_path(message.name)
        stamped_output_file = stamped_output_file.resolve().absolute()

        try:
            template_ctx.expand_template(
                template_name='msg.idl.em',
                output_file=output_file,
                locals={'message': message},
            )

            template_ctx.expand_template(
                template_name='msg_stamped.idl.em',
                output_file=stamped_output_file,
                locals={'message': message},
            )
        except Exception as e:
            raise RuntimeError(f"Error processing message {message.name}") from e

        output_names_and_files.append((message.name,
                                       output_file,
                                       stamped_output_file,
                                       {s.name: naming_convention.field(message.name, s.name)
                                        for s in message.signals}))

    return output_names_and_files
