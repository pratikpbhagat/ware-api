import shutil
from pathlib import Path
from typing import BinaryIO

from app.storage.base import StorageBackend


class LocalStorage(StorageBackend):
    def __init__(self, root: str, url_prefix: str):
        self.root = Path(root)
        self.url_prefix = url_prefix.rstrip("/")
        self.root.mkdir(parents=True, exist_ok=True)

    def upload(self, file: BinaryIO, key: str, content_type: str) -> str:
        destination = self.root / key
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("wb") as out_file:
            shutil.copyfileobj(file, out_file)
        return key

    def get_url(self, storage_key: str) -> str:
        return f"{self.url_prefix}/{storage_key}"
