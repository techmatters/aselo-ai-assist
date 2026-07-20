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

import logging

from aws_lambda_typing.events import ALBEvent
from aws_lambda_typing.responses import ALBResponse
from aws_lambda_typing.context import Context

from alb import (
    not_found_json_response,
    internal_error_json_response_from_last_error,
    bad_request_json_response,
    unauthorized_json_response,
    ok_empty_response,
)
from twilio_flex_token_validator import (
    authenticate_alb_flex_request,
    InvalidFlexRequestException,
    TokenValidatorError,
)
from summarize import summarize_handler

ROOT_PATH = "/lambda/ai/llm-service/"

log = logging.getLogger()
log.setLevel(logging.INFO)

log.info("Starting Lambda Function")


def lambda_handler(event: ALBEvent, context: Context) -> ALBResponse:
    log.debug(f"Received Event: {event}")
    if event["httpMethod"].upper() == "OPTIONS":
        return ok_empty_response()
    if event["path"].startswith(ROOT_PATH):
        try:
            internal_path: str = event["path"][len(ROOT_PATH) :]
            account_sid, operation_part, *parameter_parts = internal_path.split("/")
            log.debug(
                f"Received Request From Account : {account_sid} Operation : {operation_part} Parameters : {parameter_parts}"
            )
            authenticate_alb_flex_request(event, account_sid)
            if operation_part == "summarize":
                log.debug(
                    f"Routing to summarize handler. Parameters : {parameter_parts}"
                )
                return summarize_handler(account_sid, event, *parameter_parts)
        except InvalidFlexRequestException as ifre:
            return bad_request_json_response(str(ifre))
        except TokenValidatorError as tve:
            return unauthorized_json_response(str(tve))
        except Exception:
            return internal_error_json_response_from_last_error()
    return not_found_json_response()
