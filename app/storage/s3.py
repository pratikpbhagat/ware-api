from typing import BinaryIO

import boto3

from app.storage.base import StorageBackend


class S3Storage(StorageBackend):
    def __init__(
        self,
        bucket: str,
        region: str,
        endpoint_url: str | None = None,
        access_key_id: str | None = None,
        secret_access_key: str | None = None,
        public_url_base: str | None = None,
    ):
        self.bucket = bucket
        self.public_url_base = public_url_base.rstrip("/") if public_url_base else None
        self.client = boto3.client(
            "s3",
            region_name=region,
            endpoint_url=endpoint_url or None,
            aws_access_key_id=access_key_id or None,
            aws_secret_access_key=secret_access_key or None,
        )

    def upload(self, file: BinaryIO, key: str, content_type: str) -> str:
        self.client.upload_fileobj(file, self.bucket, key, ExtraArgs={"ContentType": content_type})
        return key

    def get_url(self, storage_key: str) -> str:
        if self.public_url_base:
            return f"{self.public_url_base}/{storage_key}"
        return self.client.generate_presigned_url(
            "get_object", Params={"Bucket": self.bucket, "Key": storage_key}, ExpiresIn=3600
        )
