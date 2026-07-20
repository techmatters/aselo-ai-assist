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

import unittest

from libs.open_ai.src.prompt_selector import PromptSelector


class TestPromptSelector(unittest.TestCase):
    def setUp(self):
        self.selector = PromptSelector()

    def test_select_short_summary_prompt(self):
        # Arrange: small transcript
        small_transcript_tokens = 500
        prompt, prompt_name = self.selector.select_prompt(
            task="summarize", num_tokens=small_transcript_tokens
        )
        self.assertEqual(prompt_name, "summarize_contact_short")

    def test_select_long_summary_prompt(self):
        # Arrange: large transcript
        large_transcript_tokens = 5000
        prompt, prompt_name = self.selector.select_prompt(
            task="summarize", num_tokens=large_transcript_tokens
        )
        self.assertEqual(prompt_name, "summarize_contact_long")

    def test_fallback_prompt_when_task_not_found(self):
        prompt, prompt_name = self.selector.select_prompt(
            "nonexistent_task", num_tokens=100
        )
        self.assertEqual(prompt_name, "summarize_contact_long")

    def test_fallback_prompt_when_length_not_found(self):
        prompt, prompt_name = self.selector.select_prompt(
            task="summarize", num_tokens=-500
        )
        self.assertEqual(prompt_name, "summarize_contact_long")
