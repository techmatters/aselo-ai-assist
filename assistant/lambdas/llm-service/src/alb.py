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
import sys
import traceback

from aws_lambda_typing.responses import ALBResponse

CORS_HEADERS = {
    "Access-Control-Allow-Headers": "content-type,authorization",
    "Access-Control-Allow-Origin": "*",  # Allow from anywhere
    "Access-Control-Allow-Methods": "GET,HEAD,PUT,PATCH,POST,DELETE",
}


def ok_empty_response() -> ALBResponse:
    return {
        "isBase64Encoded": False,
        "statusCode": 200,
        "statusDescription": "200 OK",
        "headers": {**CORS_HEADERS, "Content-Type": "application/json"},
    }


def ok_json_response(body) -> ALBResponse:
    return {
        **ok_empty_response(),
        "body": json.dumps(body),
    }


def bad_request_json_response(message: str) -> ALBResponse:
    return {
        "isBase64Encoded": False,
        "statusCode": 400,
        "statusDescription": "400 Bad Request",
        "headers": {**CORS_HEADERS, "Content-Type": "application/json"},
        "body": json.dumps({"message": message}),
    }


def unauthorized_json_response(message: str) -> ALBResponse:
    return {
        "isBase64Encoded": False,
        "statusCode": 401,
        "statusDescription": "404 Unauthorized",
        "headers": {**CORS_HEADERS, "Content-Type": "application/json"},
        "body": json.dumps({"message": message}),
    }


def not_found_json_response(message: str = "Not Found") -> ALBResponse:
    return {
        "isBase64Encoded": False,
        "statusCode": 404,
        "statusDescription": "404 Not Found",
        "headers": {**CORS_HEADERS, "Content-Type": "application/json"},
        "body": json.dumps({"message": message}),
    }


def internal_error_json_response(message: str) -> ALBResponse:
    return {
        "isBase64Encoded": False,
        "statusCode": 500,
        "statusDescription": "500 Internal Server Error",
        "headers": {**CORS_HEADERS, "Content-Type": "application/json"},
        "body": json.dumps({"message": message}),
    }


def internal_error_json_response_from_last_error() -> ALBResponse:
    return internal_error_json_response(
        "".join(traceback.format_exception(*sys.exc_info()))
    )
