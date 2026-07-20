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

import os
from libs.aws.src.ssm_cache import get_parameter

Config = {"summarize_prompt": str, "model": str, "seed": int}

Credentials = {"openai_api_key": str}

CONFIG: Config = {
    "summarize_prompt": os.environ.get("OPEN_AI_SUMMARIZE_PROMPT"),
    "model": os.environ.get("OPEN_AI_SUMMARIZE_MODEL"),
    "seed": int(os.environ.get("OPEN_AI_SUMMARIZE_SEED", 0)),
    "privateai_url": os.environ.get("PRIVATE_AI_URL"),
    "recording_bucket": os.environ.get("RECORDING_BUCKET"),
}

CREDENTIALS: Credentials = {
    "openai_api_key": os.environ.get("OPEN_AI_KEY"),
    "privateai_api_key": os.environ.get("PRIVATE_AI_KEY"),
}


def load_config() -> Config:
    return CONFIG


def load_credentials() -> Credentials:
    return CREDENTIALS


def lookup_twilio_auth_token(account_sid: str) -> str:
    if not account_sid:
        raise ValueError("Account SID required to get Twilio credentials from SSM")
    environment = os.environ.get("ASELO_ENV")
    if not environment:
        raise ValueError(
            "ASELO_ENV environment variable must be set to get Twilio credentials from SSM"
        )

    auth_token = get_parameter(name=f"/{environment}/twilio/{account_sid}/auth_token")
    if not auth_token:
        raise Exception(f"Could not find auth_token for {account_sid} in {environment}")

    return auth_token
