from abc import ABC, abstractmethod
from typing import BinaryIO


class StorageBackend(ABC):
    """Storage interface so local/S3 media backends are a config toggle, not two code paths."""

    @abstractmethod
    def upload(self, file: BinaryIO, key: str, content_type: str) -> str:
        """Persist the file under `key` and return the storage key."""

    @abstractmethod
    def get_url(self, storage_key: str) -> str:
        """Return a URL clients can use to fetch the stored file."""
