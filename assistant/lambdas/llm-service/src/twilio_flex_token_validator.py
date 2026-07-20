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

import base64
import json
import logging

import requests
from aws_lambda_typing.events import ALBEvent

from config import lookup_twilio_auth_token

TokenValidatorResponse = {"valid": bool, "worker_sid": str, "roles": list[str]}


class InvalidFlexRequestException(Exception):
    pass


class TokenValidatorError(Exception):
    pass


log = logging.getLogger()


def validate(
    token: str, account_sid: str, auth_token: str, realm: str = None
) -> TokenValidatorResponse:
    if not token:
        raise ValueError("Unauthorized: Token was not provided")

    if not account_sid or not auth_token:
        raise ValueError("Unauthorized: AccountSid or AuthToken was not provided")

    authorization_bytes: bytes = base64.b64encode(
        f"{account_sid}:{auth_token}".encode(encoding="utf-8")
    )
    request_data = json.dumps({"token": token})
    hostname = f"iam.{realm}.twilio.com" if realm else "iam.twilio.com"
    url = f"https://{hostname}/v1/Accounts/{account_sid}/Tokens/validate"
    authorization_text = authorization_bytes.decode(encoding="utf-8")
    log.info(
        f"Validating token againtst: {url}, Basic auth value length: {len(authorization_text)}"
    )
    headers = {
        "Authorization": f"Basic {authorization_bytes.decode(encoding='utf-8')}",
        "Cache-Control": "no-cache",
        "Content-Type": "application/json",
    }

    response = requests.post(url, headers=headers, data=request_data)
    if response.status_code == 401 or response.status_code == 403:
        log.info(f"{url} rejected: {response.status_code}: {response.text}")
        error_data = response.json()
        raise TokenValidatorError(
            f"Unauthorized: {response.status_code}: Twilio Error ({error_data['code']}): {error_data['message']}"
        )
    response.raise_for_status()
    response_data: TokenValidatorResponse = response.json()

    if response_data["valid"]:
        return response_data
    else:
        log.info(f"{url} invalid: {response.status_code}: {response.text}")
        raise TokenValidatorError(response_data["message"])


def authenticate_alb_flex_request(
    event: ALBEvent, account_sid: str
) -> TokenValidatorResponse:
    token_header = event["headers"].get("authorization")

    log.debug(f"Received Request with header : {token_header}")
    if token_header is None or not token_header.startswith("Bearer "):
        raise InvalidFlexRequestException("Authorization header is missing or invalid")
    token = token_header[len("Bearer ") :]
    return validate(token, account_sid, lookup_twilio_auth_token(account_sid))
