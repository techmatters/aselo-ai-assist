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

import json
import unittest
from unittest.mock import MagicMock, patch

from aws_lambda_typing.events import ALBEvent

from alb import ok_json_response
from summarize import summarize_handler, SummarizeService


class TestSummarizeHandler(unittest.TestCase):
    @patch("summarize.SummarizeService.summarize")
    def test_handler_returns_ok_response(self, summarize_mock):
        # Arrange
        mock_transcript = [{"content": "Hello", "role": "customer"}]
        mock_response = {"id": "COMPLETION_ID", "summaryText": "mock summary"}
        summarize_mock.return_value = mock_response

        # Act
        event: ALBEvent = {"body": json.dumps({"transcript": mock_transcript})}
        result = summarize_handler("AC_TEST", event, "CONTACT_ID")

        # Assert
        summarize_mock.assert_called_once_with("AC_TEST", mock_transcript, "CONTACT_ID")
        self.assertEqual(result, ok_json_response(mock_response))


class TestSummarizeService(unittest.TestCase):
    @patch("summarize.transcript_tokens")
    @patch("summarize.summarize_client")
    @patch("summarize.record_in_s3")
    @patch("summarize.redact_transcript_content")
    @patch("summarize.anonymise_transcript_roles")
    @patch("summarize.load_credentials")
    @patch("summarize.load_config")
    @patch("summarize.PromptSelector")
    def test_summarize_returns_expected_result(
        self,
        prompt_selector_mock: MagicMock,
        load_config_mock: MagicMock,
        load_credentials_mock: MagicMock,
        anonymise_transcript_roles_mock: MagicMock,
        redact_transcript_content_mock: MagicMock,
        record_in_s3_mock: MagicMock,
        summarize_client_mock: MagicMock,
        transcript_tokens_mock: MagicMock,
    ):
        # Arrange
        mock_transcript = [{"content": "Hello", "role": "customer"}]
        mock_redacted = [{"content": "Hello", "role": "customer"}]
        mock_anonymized = [{"content": "Hello", "role": "User1"}]
        mock_role_map = {"customer": "User1"}

        redact_transcript_content_mock.return_value = mock_redacted
        anonymise_transcript_roles_mock.return_value = (mock_anonymized, mock_role_map)

        mock_prompt_module = MagicMock(
            instructions="mock instructions", conversation="mock conversation"
        )
        mock_prompt_name = "mock_prompt"

        prompt_selector_mock.return_value.select_prompt.return_value = (
            mock_prompt_module,
            mock_prompt_name,
        )

        mock_config = {"seed": 1337, "model": "mock_model"}
        mock_creds = {"openai_api_key": "mock_key"}
        load_config_mock.return_value = mock_config
        load_credentials_mock.return_value = mock_creds
        transcript_tokens_mock.return_value = [100, 200, 300]

        mock_completion = MagicMock()
        mock_completion.id = "COMPLETION_ID"
        mock_completion.choices = [MagicMock(message=MagicMock(content="mock summary"))]

        summarize_client_mock.return_value = MagicMock(return_value=mock_completion)

        # Act
        service = SummarizeService()
        result = service.summarize("AC_TEST", mock_transcript, "CONTACT_ID")

        # Assert
        redact_transcript_content_mock.assert_called_once_with(mock_transcript)
        anonymise_transcript_roles_mock.assert_called_once_with(mock_redacted)
        record_in_s3_mock.assert_called_once_with(
            "AC_TEST", "CONTACT_ID", mock_redacted, mock_role_map, "mock summary"
        )
        self.assertEqual(result, {"id": "COMPLETION_ID", "summaryText": "mock summary"})
