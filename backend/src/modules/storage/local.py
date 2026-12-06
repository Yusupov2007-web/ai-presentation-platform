from pathlib import Path
from src.core.config import get_settings


class LocalStorageService:
    """Local filesystem storage adapter (replaceable with S3/MinIO)."""

    def __init__(self, base_dir: str | None = None) -> None:
        settings = get_settings()
        self.base_path = Path(base_dir or settings.STORAGE_DIR).resolve()
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save_bytes(self, relative_path: str, data: bytes) -> str:
        target = (self.base_path / relative_path).resolve()
        if not str(target).startswith(str(self.base_path)):
            raise ValueError("Noto'g'ri fayl yo'li.")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return relative_path

    def get_absolute_path(self, relative_path: str) -> Path:
        target = (self.base_path / relative_path).resolve()
        if not str(target).startswith(str(self.base_path)):
            raise ValueError("Noto'g'ri fayl yo'li.")
        return target

    def exists(self, relative_path: str) -> bool:
        return self.get_absolute_path(relative_path).is_file()
