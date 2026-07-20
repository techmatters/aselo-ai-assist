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
from unittest.mock import patch, MagicMock
from tokenize_transcript import transcript_tokens


class TestTranscriptTokens(unittest.TestCase):
    def test_transcript_tokens_mocked(self):
        """Unit test using mocked tiktoken"""
        mock_tokenizer = MagicMock()
        mock_tokenizer.encode.return_value = [101, 102, 103]

        with patch(
            "tokenize_transcript.tiktoken.encoding_for_model",
            return_value=mock_tokenizer,
        ) as mock_encoding:
            transcript = [
                {"content": "Hello world", "role": "customer"},
                {"content": "Hi there!", "role": "agent"},
            ]
            tokens = transcript_tokens(transcript, model_name="mock-model")

            # Assertions
            mock_encoding.assert_called_once_with("mock-model")
            mock_tokenizer.encode.assert_called_once_with("Hello world Hi there!")
            self.assertEqual(tokens, [101, 102, 103])

    def test_transcript_tokens_with_tiktoken(self):
        """Unit test using tiktoken"""

        transcript = [
            {"content": "Hello world", "role": "customer"},
            {"content": "Hi there!", "role": "agent"},
        ]
        model_name = "gpt-3.5-turbo"
        tokens = transcript_tokens(transcript, model_name=model_name)

        self.assertIsInstance(tokens, list)
        self.assertTrue(all(isinstance(t, int) for t in tokens))
        self.assertGreater(len(tokens), 0)
