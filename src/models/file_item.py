"""ファイルアイテムのデータモデル"""
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional


@dataclass
class FileItem:
    """ファイル/フォルダの情報を保持するデータクラス"""
    path: Path
    name: str
    is_dir: bool
    size: int = 0
    modified: Optional[datetime] = None
    created: Optional[datetime] = None
    extension: str = ""
    tags: list[str] = field(default_factory=list)
    ai_category: str = ""
    ai_summary: str = ""

    @classmethod
    def from_path(cls, path: Path) -> "FileItem":
        """パスからFileItemを生成"""
        stat = path.stat()
        return cls(
            path=path,
            name=path.name,
            is_dir=path.is_dir(),
            size=stat.st_size if not path.is_dir() else 0,
            modified=datetime.fromtimestamp(stat.st_mtime),
            created=datetime.fromtimestamp(stat.st_ctime),
            extension=path.suffix.lower() if not path.is_dir() else "",
        )

    @property
    def size_str(self) -> str:
        """人間が読みやすいサイズ表示"""
        if self.is_dir:
            return ""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if self.size < 1024:
                return f"{self.size:.1f} {unit}"
            self.size /= 1024
        return f"{self.size:.1f} PB"

    @property
    def icon_type(self) -> str:
        """アイコンタイプを返す"""
        if self.is_dir:
            return "folder"
        ext_map = {
            ".txt": "text", ".md": "text", ".log": "text",
            ".py": "code", ".js": "code", ".ts": "code", ".html": "code",
            ".css": "code", ".json": "code", ".xml": "code",
            ".jpg": "image", ".jpeg": "image", ".png": "image",
            ".gif": "image", ".bmp": "image", ".svg": "image", ".webp": "image",
            ".mp3": "audio", ".wav": "audio", ".flac": "audio", ".m4a": "audio",
            ".mp4": "video", ".avi": "video", ".mkv": "video", ".mov": "video",
            ".pdf": "pdf", ".doc": "document", ".docx": "document",
            ".xls": "spreadsheet", ".xlsx": "spreadsheet",
            ".ppt": "presentation", ".pptx": "presentation",
            ".zip": "archive", ".rar": "archive", ".7z": "archive", ".tar": "archive",
            ".exe": "executable", ".msi": "executable",
        }
        return ext_map.get(self.extension, "file")
