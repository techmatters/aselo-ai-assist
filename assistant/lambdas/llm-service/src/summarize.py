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
import logging

from aws_lambda_typing.events import ALBEvent
from aws_lambda_typing.responses import ALBResponse

from libs.open_ai.src.client import summarize_client
from libs.open_ai.src.prompt_selector import PromptSelector
from alb import ok_json_response
from config import load_config, load_credentials
from record_summarization import record_in_s3
from redact import anonymise_transcript_roles, redact_transcript_content
from tokenize_transcript import transcript_tokens
from transcript import Message

log = logging.getLogger()

SummarizeResponse = {
    "id": str,
    "summaryText": str,
}


# The 'service layer' of the endpoint, where the business logic is implemented
# Can live in the same files as the HTTP handler while the logic is simple
class SummarizeService:
    def __init__(self):
        self.config = load_config()
        self.credentials = load_credentials()
        self.selector = PromptSelector()

    def summarize(
        self, account_sid: str, unredacted_transcript: list[Message], contact_id: str
    ) -> dict:
        anonymized_transcript, redacted_transcript, role_map = (
            self._preprocess_transcript(unredacted_transcript)
        )

        prompt_module = self._select_prompt_module(anonymized_transcript)

        summarizer = summarize_client(
            self.config, self.credentials, prompt_module=prompt_module
        )

        open_ai_chat_completion = summarizer(anonymized_transcript, self.config["seed"])
        log.debug(open_ai_chat_completion)
        if len(open_ai_chat_completion.choices) == 0:
            raise ValueError(
                f"Failed to generate a summary for this contact: {contact_id}"
            )
        log.info(
            f"OpenAI chat completion for summary generated for contact: {contact_id}"
        )
        summary_text = open_ai_chat_completion.choices[0].message.content
        record_in_s3(
            account_sid, contact_id, redacted_transcript, role_map, summary_text
        )
        return {
            "id": open_ai_chat_completion.id,
            "summaryText": summary_text,
        }

    def _preprocess_transcript(self, transcript: list[Message]):
        """
        Redact and anonymize roles.
        Returns anonymized transcript, redacted transcript, and role map.
        """
        redacted = redact_transcript_content(transcript)
        anonymized, role_map = anonymise_transcript_roles(redacted)
        return anonymized, redacted, role_map

    def _select_prompt_module(self, transcript: list[Message]):
        """
        Select a prompt module based on token count of the transcript.
        Returns the imported prompt module.
        """
        num_tokens = len(transcript_tokens(transcript, model_name=self.config["model"]))
        prompt_module, _ = self.selector.select_prompt("summarize", num_tokens)

        if not hasattr(prompt_module, "instructions") or not hasattr(
            prompt_module, "conversation"
        ):
            raise ValueError(
                "Prompt module must define 'instructions' and 'conversation'"
            )

        return prompt_module


def summarize_handler(
    account_sid: str, event: ALBEvent, summarize_path: str
) -> ALBResponse:
    contact_id = summarize_path
    log.debug(f"OpenAI chat completion for summary generated for contact {contact_id}:")
    request_json = event["body"]
    unredacted_transcript: list[Message] = json.loads(request_json)["transcript"]

    service = SummarizeService()

    response_body = service.summarize(account_sid, unredacted_transcript, contact_id)

    return ok_json_response(response_body)
