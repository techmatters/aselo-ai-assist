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

from privateai_client.components import pai_responses

from redact import (
    redact_transcript_content,
    PAI_VERIFICATION_SENTENCE,
    anonymise_transcript_roles,
)


def process_text_without_redaction(text_request):
    resp = pai_responses.Response()
    resp.processed_text = [input_str[::-1] for input_str in text_request.text]
    return resp


def process_text_with_redaction(text_request):
    resp = pai_responses.Response()
    resp.processed_text = [
        f"pre [MOCKREDACTION_1] {input_str[::-1]}" for input_str in text_request.text
    ]
    return resp


def generate_transcript_message_sequence(
    repetitions: int, message_sequence: list[dict]
) -> (list[dict], int):
    messages = message_sequence * repetitions
    return messages, sum([len(item["content"].encode("utf-8")) for item in messages])


class TestRedactTranscript(unittest.TestCase):
    @patch("redact.PAIClient", autospec=True)
    @patch("redact.load_config", autospec=True)
    @patch("redact.load_credentials", autospec=True)
    def test_transcript_smaller_than_batch_redacts_whole_transcript_in_one_call(
        self,
        load_credentials_mock: MagicMock,
        load_config_mock: MagicMock,
        PAIClientMock: MagicMock,
    ):
        MESSAGE_SEQUENCE_REPETITIONS = 10
        MESSAGE_SEQUENCE = [
            {
                "from": "lorna",
                "role": "caller",
                "content": "Hello",
                "index": 0,
                "dateCreated": "2021-09-01T00:00:00Z",
            },
            {
                "from": "ballantyne",
                "role": "counselor",
                "content": "sup",
                "index": 0,
                "dateCreated": "2021-09-01T00:00:10",
            },
        ]
        BATCH_SIZE = 1000
        load_credentials_mock.return_value = {"privateai_api_key": "mock_key"}
        load_config_mock.return_value = {"privateai_url": "https://mock.pai.url"}
        mock_pai_client_instance = PAIClientMock.return_value

        mock_pai_client_instance.process_text.side_effect = process_text_with_redaction
        input_transcript, all_content_size_in_bytes = (
            generate_transcript_message_sequence(
                MESSAGE_SEQUENCE_REPETITIONS, MESSAGE_SEQUENCE
            )
        )

        redacted = redact_transcript_content(input_transcript, BATCH_SIZE)

        self.assertEqual(len(redacted), len(redacted))  # add assertion here
        self.assertEqual(redacted[0]["content"], "pre [MOCKREDACTION_1] olleH")
        self.assertEqual(redacted[0]["from"], "lorna")

        self.assertEqual(redacted[1]["content"], "pre [MOCKREDACTION_1] pus")
        self.assertEqual(redacted[1]["from"], "ballantyne")
        self.assertEqual(mock_pai_client_instance.process_text.call_count, 1)

    @patch("redact.PAIClient", autospec=True)
    @patch("redact.load_config", autospec=True)
    @patch("redact.load_credentials", autospec=True)
    def test_transcript_larger_than_batch_redacts_transcript_in_multiple_calls(
        self,
        load_credentials_mock: MagicMock,
        load_config_mock: MagicMock,
        PAIClientMock: MagicMock,
    ):
        MESSAGE_SEQUENCE_REPETITIONS = 800
        MESSAGE_SEQUENCE = [
            {
                "from": "lorna",
                "role": "caller",
                "content": "Hello",
                "index": 0,
                "dateCreated": "2021-09-01T00:00:00Z",
            },
            {
                "from": "ballantyne",
                "role": "counselor",
                "content": "sup",
                "index": 1,
                "dateCreated": "2021-09-01T00:00:10",
            },
        ]
        BATCH_SIZE = 1000
        load_credentials_mock.return_value = {"privateai_api_key": "mock_key"}
        load_config_mock.return_value = {"privateai_url": "https://mock.pai.url"}
        mock_pai_client_instance = PAIClientMock.return_value

        mock_pai_client_instance.process_text.side_effect = process_text_with_redaction
        input_transcript, all_content_size_in_bytes = (
            generate_transcript_message_sequence(
                MESSAGE_SEQUENCE_REPETITIONS, MESSAGE_SEQUENCE
            )
        )

        redacted = redact_transcript_content(input_transcript, BATCH_SIZE)

        self.assertEqual(len(redacted), len(redacted))  # add assertion here
        self.assertEqual(redacted[0]["content"], "pre [MOCKREDACTION_1] olleH")
        self.assertEqual(redacted[0]["from"], "lorna")

        self.assertEqual(redacted[1]["content"], "pre [MOCKREDACTION_1] pus")
        self.assertEqual(redacted[1]["from"], "ballantyne")

        self.assertGreaterEqual(
            mock_pai_client_instance.process_text.call_count,
            all_content_size_in_bytes / (BATCH_SIZE - len(PAI_VERIFICATION_SENTENCE)),
        )

    @patch("redact.PAIClient", autospec=True)
    @patch("redact.load_config", autospec=True)
    @patch("redact.load_credentials", autospec=True)
    def test_transcript_with_message_content_larger_than_batch_size_truncates(
        self,
        load_credentials_mock: MagicMock,
        load_config_mock: MagicMock,
        PAIClientMock: MagicMock,
    ):
        # Arrange
        MESSAGE_SEQUENCE = [
            {
                "from": "lorna",
                "role": "caller",
                "content": "Hello",
                "index": 0,
                "dateCreated": "2021-09-01T00:00:00Z",
            },
            {
                "from": "ballantyne",
                "role": "counselor",
                "content": "sup",
                "index": 1,
                "dateCreated": "2021-09-01T00:00:10",
            },
        ]
        BATCH_SIZE = 1000
        load_credentials_mock.return_value = {"privateai_api_key": "mock_key"}
        load_config_mock.return_value = {"privateai_url": "https://mock.pai.url"}
        mock_pai_client_instance = PAIClientMock.return_value

        mock_pai_client_instance.process_text.side_effect = process_text_with_redaction
        start_input_transcript, start_content_size_in_bytes = (
            generate_transcript_message_sequence(4, MESSAGE_SEQUENCE)
        )
        large_messages_input_transcript, large_messages_content_size_in_bytes = (
            generate_transcript_message_sequence(
                1,
                [
                    {
                        "from": "lorna",
                        "role": "caller",
                        "content": "Hello" * 1000,
                        "index": 0,
                        "dateCreated": "2021-09-01T00:00:00Z",
                    },
                    {
                        "from": "ballantyne",
                        "role": "counselor",
                        "content": "sup" * 1000,
                        "index": 0,
                        "dateCreated": "2021-09-01T00:00:10",
                    },
                ],
            )
        )
        end_input_transcript, end_content_size_in_bytes = (
            generate_transcript_message_sequence(10, MESSAGE_SEQUENCE)
        )
        # Act
        redacted = redact_transcript_content(
            start_input_transcript
            + large_messages_input_transcript
            + end_input_transcript,
            BATCH_SIZE,
        )

        # Assert
        self.assertEqual(len(redacted), len(redacted))  # add assertion here
        self.assertEqual(redacted[0]["content"], "pre [MOCKREDACTION_1] olleH")
        self.assertEqual(redacted[0]["from"], "lorna")

        self.assertEqual(redacted[1]["content"], "pre [MOCKREDACTION_1] pus")
        self.assertEqual(redacted[1]["from"], "ballantyne")

        self.assertEqual(
            redacted[8]["content"], f"pre [MOCKREDACTION_1] {'olleH' * 200}"
        )
        self.assertEqual(
            redacted[9]["content"], f"pre [MOCKREDACTION_1] s{'pus' * 333}"
        )

        self.assertEqual(4, mock_pai_client_instance.process_text.call_count)

    @patch("redact.PAIClient", autospec=True)
    @patch("redact.load_config", autospec=True)
    @patch("redact.load_credentials", autospec=True)
    def test_output_has_no_redaction_tokens_throws(
        self,
        load_credentials_mock: MagicMock,
        load_config_mock: MagicMock,
        PAIClientMock: MagicMock,
    ):
        # Arrange
        MESSAGE_SEQUENCE_REPETITIONS = 10
        MESSAGE_SEQUENCE = [
            {
                "from": "lorna",
                "role": "caller",
                "content": "Hello",
                "index": 0,
                "dateCreated": "2021-09-01T00:00:00Z",
            },
            {
                "from": "ballantyne",
                "role": "counselor",
                "content": "sup",
                "index": 0,
                "dateCreated": "2021-09-01T00:00:10",
            },
        ]
        BATCH_SIZE = 1000
        load_credentials_mock.return_value = {"privateai_api_key": "mock_key"}
        load_config_mock.return_value = {"privateai_url": "https://mock.pai.url"}
        mock_pai_client_instance = PAIClientMock.return_value

        mock_pai_client_instance.process_text.side_effect = process_text_without_redaction  # pass in the mock function that doesn't redact
        input_transcript, all_content_size_in_bytes = (
            generate_transcript_message_sequence(
                MESSAGE_SEQUENCE_REPETITIONS, MESSAGE_SEQUENCE
            )
        )

        # Act
        with self.assertRaises(ValueError):
            redact_transcript_content(input_transcript, BATCH_SIZE)


class TestAnonymiseTranscriptRoles(unittest.TestCase):
    def test_single_message_replaces_role_with_token_and_returns_map_to_revert(self):
        # Arrange
        transcript = [
            {
                "from": "lorna",
                "role": "caller",
                "content": "Hello",
                "index": 0,
                "dateCreated": "2021-09-01T00:00:00Z",
            }
        ]

        # Act
        anonymized_transcript, anonymized_participants = anonymise_transcript_roles(
            transcript
        )

        # Assert
        self.assertEqual(anonymized_transcript[0]["from"], "redacted_caller_1")
        self.assertEqual(anonymized_participants["redacted_caller_1"], "lorna")

    def test_multiple_messages_from_same_role_are_mapped_once(self):
        # Arrange
        transcript = [
            {
                "from": "lorna",
                "role": "caller",
                "content": "Hello",
                "index": 0,
                "dateCreated": "2021-09-01T00:00:00Z",
            },
            {
                "from": "lorna",
                "role": "caller",
                "content": "Hi",
                "index": 2,
                "dateCreated": "2021-09-01T00:00:20",
            },
            {
                "from": "lorna",
                "role": "caller",
                "content": "How's it going?",
                "index": 3,
                "dateCreated": "2021-09-01T00:00:30",
            },
            {
                "from": "lorna",
                "role": "caller",
                "content": "This thing on?",
                "index": 4,
                "dateCreated": "2021-09-01T00:00:40",
            },
        ]

        # Act
        anonymized_transcript, anonymized_participants = anonymise_transcript_roles(
            transcript
        )

        # Assert
        for i in range(4):
            self.assertEqual(anonymized_transcript[0]["from"], "redacted_caller_1")
        self.assertEqual(anonymized_participants["redacted_caller_1"], "lorna")

    def test_multiple_messages_from_several_roles_are_mapped_once_per_role(self):
        # Arrange
        transcript = [
            {
                "from": "lorna",
                "role": "caller",
                "content": "Hello",
                "index": 0,
                "dateCreated": "2021-09-01T00:00:00",
            },
            {
                "from": "charlie",
                "role": "counselor",
                "content": "Hi",
                "index": 1,
                "dateCreated": "2021-09-01T00:00:10",
            },
            {
                "from": "lorna",
                "role": "caller",
                "content": "How's it going?",
                "index": 2,
                "dateCreated": "2021-09-01T00:00:20",
            },
            {
                "from": "charlie",
                "role": "counselor",
                "content": "you're muted",
                "index": 3,
                "dateCreated": "2021-09-01T00:00:30",
            },
            {
                "from": "izzy",
                "role": "counselor",
                "content": "Lawlz!",
                "index": 4,
                "dateCreated": "2021-09-01T00:00:40",
            },
        ]

        # Act
        anonymized_transcript, anonymized_participants = anonymise_transcript_roles(
            transcript
        )

        # Assert
        self.assertEqual(anonymized_transcript[0]["from"], "redacted_caller_1")
        self.assertEqual(anonymized_transcript[1]["from"], "redacted_counselor_2")
        self.assertEqual(anonymized_transcript[2]["from"], "redacted_caller_1")
        self.assertEqual(anonymized_transcript[3]["from"], "redacted_counselor_2")
        self.assertEqual(anonymized_transcript[4]["from"], "redacted_counselor_3")
        self.assertEqual(anonymized_participants["redacted_caller_1"], "lorna")
        self.assertEqual(anonymized_participants["redacted_counselor_2"], "charlie")
        self.assertEqual(anonymized_participants["redacted_counselor_3"], "izzy")
        self.assertEqual(len(anonymized_participants), 3)


if __name__ == "__main__":
    unittest.main()
