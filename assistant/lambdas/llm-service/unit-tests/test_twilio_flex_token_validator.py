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
from unittest.mock import MagicMock, patch

from twilio_flex_token_validator import validate, authenticate_alb_flex_request


class TestValidate(unittest.TestCase):
    @patch("twilio_flex_token_validator.requests", autospec=True)
    def test_valid_inputs_calls_twilio_with_basic_auth_header_and_token_payload(
        self, requests_mock: MagicMock
    ):
        # Arrange
        requests_mock.post.return_value = MagicMock(
            status_code=200,
            json=MagicMock(
                return_value={"valid": True, "identity": "lorna_ballantyne"}
            ),
        )

        # Act
        response = validate("token", "account_sid", "auth_token")

        # Assert
        requests_mock.post.assert_called_with(
            "https://iam.twilio.com/v1/Accounts/account_sid/Tokens/validate",
            headers={
                # Token generated using https://www.base64encode.org/ to prevent a GIGO test
                "Authorization": "Basic YWNjb3VudF9zaWQ6YXV0aF90b2tlbg==",
                "Cache-Control": "no-cache",
                "Content-Type": "application/json",
            },
            data='{"token": "token"}',
        )
        self.assertEqual(response["valid"], True)
        self.assertEqual(response["identity"], "lorna_ballantyne")


class TestAuthenticateALBFlexRequest(unittest.TestCase):
    @patch("twilio_flex_token_validator.lookup_twilio_auth_token")
    @patch("twilio_flex_token_validator.requests", autospec=True)
    def test_valid_account_and_auth_in_ssm_calls_twilio_with_basic_auth_header_and_token_payload(
        self, requests_mock: MagicMock, lookup_twilio_auth_token_mock: MagicMock
    ):
        # Arrange
        requests_mock.post.return_value = MagicMock(
            status_code=200,
            json=MagicMock(
                return_value={"valid": True, "identity": "lorna_ballantyne"}
            ),
        )
        lookup_twilio_auth_token_mock.return_value = "auth_token"

        # Act
        response = authenticate_alb_flex_request(
            {"headers": {"authorization": "Bearer token"}}, "account_sid"
        )

        # Assert
        requests_mock.post.assert_called_with(
            "https://iam.twilio.com/v1/Accounts/account_sid/Tokens/validate",
            headers={
                # Token generated using https://www.base64encode.org/ to prevent a GIGO test
                "Authorization": "Basic YWNjb3VudF9zaWQ6YXV0aF90b2tlbg==",
                "Cache-Control": "no-cache",
                "Content-Type": "application/json",
            },
            data='{"token": "token"}',
        )
        self.assertEqual(response["valid"], True)
        self.assertEqual(response["identity"], "lorna_ballantyne")
