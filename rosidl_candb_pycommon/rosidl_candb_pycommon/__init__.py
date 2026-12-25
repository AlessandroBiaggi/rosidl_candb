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

from . import main
from . import utils

from ._case_style import \
    CaseStyle, \
    to_case_style, \
    to_camel_case, \
    to_pascal_case, \
    to_snake_case
from ._deduce_signal_type import deduce_signal_type
from ._filter_tuples import \
    filter_tuple, \
    filter_tuples
from ._filter_messages import filter_messages
from ._keywords import KEYWORDS
from ._naming_convention import NamingConvention
from ._template_context import TemplateContext

__all__ = [
    # modules
    'main',
    'utils',
    # filtering and checking
    'filter_tuple',
    'filter_tuples',
    'filter_messages',
    # case style conversion
    'CaseStyle',
    'to_case_style',
    'to_camel_case',
    'to_pascal_case',
    'to_snake_case',
    # type deduction
    'deduce_signal_type',
    # naming convention
    'NamingConvention',
    'KEYWORDS',
    # templating
    'TemplateContext',
]
