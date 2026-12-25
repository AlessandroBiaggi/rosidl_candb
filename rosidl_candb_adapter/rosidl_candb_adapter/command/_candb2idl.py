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

from typing import List

from abc import ABC, abstractmethod

import pathlib

from rosidl_cli.command.helpers import interface_path_as_tuple
from rosidl_cli.command.translate.extensions import TranslateCommandExtension

from .._translate import translate as translate_candb_to_idl


class _TranslateToIdl(ABC, TranslateCommandExtension):
    output_format = 'idl'

    @property
    @abstractmethod
    def input_format(self) -> str:
        pass

    def translate(
            self,
            package_name: str,
            interface_files: List[pathlib.Path],
            include_paths: List[pathlib.Path],
            output_path: pathlib.Path,
    ) -> List[str]:
        # Include paths are not consulted: a database file carries every
        # message it needs, so there is nothing to resolve from dependencies.
        translated_interface_files = []

        for interface_file in interface_files:
            prefix, interface_file = interface_path_as_tuple(interface_file)
            output_dir = output_path / interface_file.parent

            output_files = translate_candb_to_idl(
                package_dir=prefix,
                package_name=package_name,
                input_file=interface_file,
                output_dir=output_dir,
                template_dir=None,
            )

            for _, idl_file, stamped_idl_file, _ in output_files:
                for output_file in (idl_file, stamped_idl_file):
                    output_file = output_file.relative_to(output_path)
                    translated_interface_files.append(
                        f'{output_path}:{output_file.as_posix()}'
                    )

        return translated_interface_files


class TranslateArxmlToIdl(_TranslateToIdl):
    @property
    def input_format(self) -> str:
        return 'arxml'


class TranslateDbcToIdl(_TranslateToIdl):
    @property
    def input_format(self) -> str:
        return 'dbc'


class TranslateKcdToIdl(_TranslateToIdl):
    @property
    def input_format(self) -> str:
        return 'kcd'


class TranslateSymToIdl(_TranslateToIdl):
    @property
    def input_format(self) -> str:
        return 'sym'


class TranslateCddToIdl(_TranslateToIdl):
    @property
    def input_format(self) -> str:
        return 'cdd'
