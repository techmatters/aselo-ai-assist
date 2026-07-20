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

from datetime import datetime, timezone
import json

from config import load_config
from s3_client import S3Client
from transcript import Message


def record_in_s3(
    account_sid: str,
    contact_id: str,
    redacted_transcript: list[Message],
    anonymisation_map: dict[str, str],
    generated_summary: str,
) -> None:
    config = load_config()
    bucket = config["recording_bucket"]
    client = S3Client()
    timestamp = datetime.now(tz=timezone.utc).strftime("%Y%m%d%H%M%S")
    key = f"assistant/summarization/{account_sid}/records/{contact_id}/summary_{timestamp}.json"
    client.put_object(
        bucket,
        key,
        json.dumps(
            {
                "input_transcript": redacted_transcript,
                "anonymisation_map": anonymisation_map,
                "generated_summary": generated_summary,
            }
        ),
    )
