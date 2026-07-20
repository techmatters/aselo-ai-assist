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
import re
from collections import deque
from operator import itemgetter
from privateai_client import PAIClient, request_objects

from transcript import Message
from config import load_credentials, load_config

DEFAULT_PAI_BATCH_SIZE_BYTES = 249000  # 250KB with some wiggle room
PAI_VERIFICATION_SENTENCE = (
    "My name is Jimbo Jones and I live at 1092 Evergreen Terrace."
)
log = logging.getLogger()

entity_detection = request_objects.entity_detection_obj(
    accuracy="standard_high_multilingual"
)


def anonymise_transcript_roles(
    transcript: list[Message],
) -> (list[Message], dict[str, str]):
    anonymized_transcript: list[Message] = []
    anonymized_participants: dict[str, str] = {}
    for message in transcript:
        message_from, content, role, date_created_iso, index = itemgetter(
            "from", "content", "role", "dateCreated", "index"
        )(message)
        if message_from not in anonymized_participants:
            anonymized_participants[message_from] = (
                f"redacted_{role}_{len(anonymized_participants) + 1}"
            )
        anonymized_transcript.append(
            {
                "from": anonymized_participants[message_from],
                "content": content,
                "role": role,
                "dateCreated": date_created_iso,
                "index": index,
            }
        )
    # reverse the dictionary to allow for reverse lookup when deanonymizing
    reverse_anonymized_participants = dict(
        (value, key) for key, value in anonymized_participants.items()
    )
    return anonymized_transcript, reverse_anonymized_participants


def redact_transcript_content(
    transcript: list[Message], batch_size_in_bytes: int = DEFAULT_PAI_BATCH_SIZE_BYTES
) -> list[Message]:
    def batch_transcript() -> list[list[Message]]:
        transcript_queue: deque = deque(transcript)
        current_transcript_text: list[Message] = []
        batch_bytes_for_transcript = batch_size_in_bytes - len(
            PAI_VERIFICATION_SENTENCE.encode("utf-8")
        )
        current_batch_bytes = 0
        while transcript_queue:
            message_from, content, role, date_created_iso, index = itemgetter(
                "from", "content", "role", "dateCreated", "index"
            )(transcript_queue.popleft())

            content_bytes = len(content.encode("utf-8"))
            if content_bytes > batch_bytes_for_transcript:
                log.warning(
                    f"Truncating message on transcript to the maximum size of {batch_bytes_for_transcript} bytes, from {content_bytes} bytes"
                )
                content = content.encode("utf-8")[:batch_size_in_bytes].decode(
                    "utf-8", "ignore"
                )
                content_bytes = len(content.encode("utf-8"))
            if current_batch_bytes + content_bytes > batch_size_in_bytes:
                yield current_transcript_text
                current_transcript_text = []
                current_batch_bytes = 0
            current_batch_bytes += content_bytes
            current_transcript_text.append(
                {
                    "from": message_from,
                    "role": role,
                    "content": content,
                    "dateCreated": date_created_iso,
                    "index": index,
                }
            )
        yield current_transcript_text

    credentials = load_credentials()
    config = load_config()
    client = PAIClient(
        url=config["privateai_url"],
        api_key=credentials["privateai_api_key"],
    )

    batches: list[list[Message]] = batch_transcript()
    redacted_transcript: list[Message] = []
    for batch in batches:
        text_request = request_objects.process_text_obj(
            text=[*[item["content"] for item in batch], PAI_VERIFICATION_SENTENCE],
            link_batch=True,
            entity_detection=entity_detection,
        )

        response = client.process_text(text_request)
        *processed_text, validator = response.processed_text

        if not re.search(r"\[\w+_\d+\]", validator):
            raise ValueError(
                f"The final validation sentence was not redacted as expected, received: {validator}"
            )

        redacted_transcript = [
            *redacted_transcript,
            *[
                {
                    "role": batch[i]["role"],
                    "content": redacted_content,
                    "from": batch[i]["from"],
                    "dateCreated": batch[i]["dateCreated"],
                    "index": batch[i]["index"],
                }
                for i, redacted_content in enumerate(processed_text)
            ],
        ]
    assert len(redacted_transcript) == len(transcript)
    return redacted_transcript
