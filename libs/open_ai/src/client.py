#!/usr/bin/env python3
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
import importlib
import random
import time
from typing import Callable

import openai
from openai.types.chat import ChatCompletion


script_dir = os.path.dirname(__file__)


# https://cookbook.openai.com/examples/how_to_handle_rate_limits
# define a retry decorator
def retry_with_exponential_backoff(
    func,
    initial_delay: float = 1,
    exponential_base: float = 2,
    jitter: bool = True,
    max_retries: int = 10,
    errors: tuple = (openai.RateLimitError,),
):
    """Retry a function with exponential backoff."""

    def wrapper(*args, **kwargs):
        # Initialize variables
        num_retries = 0
        delay = initial_delay

        # Loop until a successful response or max_retries is hit or an exception is raised
        while True:
            try:
                return func(*args, **kwargs)

            # Retry on specified errors
            except errors:
                # Increment retries
                num_retries += 1

                # Check if max retries has been reached
                if num_retries > max_retries:
                    raise Exception(
                        f"Maximum number of retries ({max_retries}) exceeded."
                    )

                # Increment the delay
                delay *= exponential_base * (1 + jitter * random.random())

                # Sleep for the delay
                time.sleep(delay)

            # Raise exceptions for any errors not specified
            except Exception as e:
                raise e

    return wrapper


Message = {"role": str, "content": str}


@retry_with_exponential_backoff
def summarize_client(
    config: dict[str, str],
    credentials: dict[str, str],
    prompt_module: object,
) -> Callable[[list[Message], int], ChatCompletion]:
    """
    Returns a callable that summarizes a transcript using OpenAI API.

    Args:
        config: dict containing model parameters
        credentials: dict containing API keys
        prompt_module: module containing a prompt with 'instructions' and 'conversation' attributes.
    """

    instructions = getattr(prompt_module, "instructions", None)
    conversation_raw = getattr(prompt_module, "conversation", None)

    client = openai.OpenAI(api_key=credentials["openai_api_key"])

    def summarizer(
        messages: list[Message],
        seed: int,
    ) -> ChatCompletion:
        conversation = conversation_raw.format(messages=messages)

        # TODO: structure the response
        chat_completion = client.chat.completions.create(
            model=config["model"],
            messages=[
                {"role": "system", "content": instructions},
                {"role": "user", "content": conversation},
            ],
            seed=seed,
        )
        return chat_completion

    return summarizer


@retry_with_exponential_backoff
def categorize_client(
    config: dict[str, str], credentials: dict[str, str], categories_dict: dict
) -> Callable[[list[Message], int, bool], ChatCompletion]:
    prompt_name = config["categorize_prompt"]
    prompt_module = importlib.import_module(f"libs.open_ai.prompts.{prompt_name}")

    instructions_raw = getattr(prompt_module, "instructions", None)
    conversation_raw = getattr(prompt_module, "conversation", None)

    response_schema = {
        "type": "json_schema",
        "json_schema": {
            "name": "predicted_categories",
            "schema": {
                "type": "object",
                "properties": {},
                "additionalProperties": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1,
                },
            },
        },
    }

    client = openai.OpenAI(api_key=credentials["openai_api_key"])

    def categorizer(
        messages: list[Message],
        seed: int,
        use_response_schema: bool,
    ) -> ChatCompletion:
        instructions = instructions_raw.format(categories=categories_dict)
        conversation = conversation_raw.format(messages=messages)

        chat_completion = client.chat.completions.create(
            model=config["model"],
            messages=[
                {"role": "system", "content": instructions},
                {"role": "user", "content": conversation},
            ],
            response_format=response_schema if use_response_schema else None,
            seed=seed,
        )

        return chat_completion

    return categorizer


def extract_content(chat_completion: ChatCompletion) -> str:
    return chat_completion.choices[0].message.content
