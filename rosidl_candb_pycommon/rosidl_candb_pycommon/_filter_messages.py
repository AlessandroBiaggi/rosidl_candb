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

from typing import TYPE_CHECKING
from typing import List
from typing import Tuple

if TYPE_CHECKING:
    import cantools.database.Message


def filter_messages(
        messages: List['cantools.database.Message'],
        node_names: List[str] = None,
        message_names: List[str] = None,
        strict: bool = False,
) -> Tuple[List[str], List[str], List[str]]:
    if node_names is not None:
        messages = [
            m
            for m in messages
            if (len(m.senders) == 0 or
                len(m.receivers) == 0 or
                any([
                    n in node_names
                    for n in set(m.senders) | set(m.receivers)
                ]))
        ]

    if message_names is not None:
        messages = [
            m
            for m in messages
            if m.name in message_names
        ]

    if strict:
        messages = [
            m
            for m in messages
            if len(m.senders) > 0 or len(m.receivers) > 0
        ]

    return messages
