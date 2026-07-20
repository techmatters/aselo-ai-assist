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

import boto3
from botocore.config import Config
from mypy_boto3_s3 import S3Client as BotoS3Client


class S3Client:
    client: BotoS3Client | None = None
    _config = Config(region_name="us-east-1")

    def __init__(self):
        self.init_client()

    def init_client(self):
        if self.client:
            return
        self.client = boto3.client("s3", config=self._config)

    def get_object(self, bucket: str, key: str):
        response = self.client.get_object(Bucket=bucket, Key=key)

        return response["Body"].read().decode("utf-8")

    def put_object(self, bucket: str, key: str, body: str):
        response = self.client.put_object(Bucket=bucket, Key=key, Body=body)

        return response

    def delete_object(self, bucket: str, key: str):
        response = self.client.delete_object(Bucket=bucket, Key=key)

        return response

    def get_object_keys(self, bucket: str, prefix: str):
        paginator = self.client.get_paginator("list_objects_v2")

        pages = paginator.paginate(Bucket=bucket, Prefix=prefix)

        objects = []

        for page in pages:
            for obj in page["Contents"]:
                objects.append(obj["Key"])

        return objects

    def object_exists(self, bucket: str, key: str):
        try:
            self.client.head_object(Bucket=bucket, Key=key)
            return True
        except self.client.exceptions.ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return False
            raise e
