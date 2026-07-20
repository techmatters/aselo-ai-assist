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

import importlib
from typing import Any


class PromptSelector:
    """
    Selects and imports the correct prompt module based on attributes.
    """

    # Metadata for prompts, hard-coded
    PROMPT_LIBRARY = [
        # Summarization prompts
        {
            "name": "summarize_contact_short",
            "task": "summarize",
            "min_tokens": 0,
            "max_tokens": 500,
        },
        {
            "name": "summarize_contact_long",
            "task": "summarize",
            "min_tokens": 501,
            "max_tokens": None,
        },
        # Categorization prompts
        {
            "name": "categorize_contact",
            "task": "categorize",
            "min_tokens": 0,
            "max_tokens": None,
        },
    ]

    DEFAULT_PROMPT = "summarize_contact_long"

    def __init__(self, base_package: str = "libs.open_ai.prompts"):
        self.base_package = base_package

    def select_prompt(self, task: str, num_tokens: int, domain: str = "general") -> Any:
        """
        Selects the appropriate prompt module based on task, token count, and domain.
        """
        matching_prompts = [
            p
            for p in self.PROMPT_LIBRARY
            if p["task"] == task
            and (p["min_tokens"] is None or num_tokens >= p["min_tokens"])
            and (p["max_tokens"] is None or num_tokens <= p["max_tokens"])
        ]

        if not matching_prompts:
            matching_prompts = [
                {
                    "name": self.DEFAULT_PROMPT,
                    "task": "summarize",
                    "min_tokens": 0,
                    "max_tokens": None,
                }
            ]

        # Choose the first match
        prompt_name = matching_prompts[0]["name"]
        full_module_path = f"{self.base_package}.{prompt_name}"
        return importlib.import_module(full_module_path), prompt_name
