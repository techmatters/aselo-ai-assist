# Copyright (C) 2025-present Technology Matters
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see https://www.gnu.org/licenses/.

import tiktoken
from typing import Dict


def transcript_tokens(transcript: list[Dict[str, str]], model_name: str) -> list[int]:
    """
    Returns a list of tokens given transcript messages.
    """
    tokenizer = tiktoken.encoding_for_model(model_name)
    full_text = " ".join(msg["content"] for msg in transcript)
    tokens = tokenizer.encode(full_text)
    return tokens
