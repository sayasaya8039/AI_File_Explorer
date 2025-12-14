"""ファイルシステム操作サービス"""
import os
import shutil
from pathlib import Path
from typing import Generator, Optional
from send2trash import send2trash

from src.models.file_item import FileItem


class FileService:
    """ファイルシステム操作を提供するサービス"""

    @staticmethod
    def list_directory(path: Path, show_hidden: bool = False) -> list[FileItem]:
        """ディレクトリ内のファイル一覧を取得"""
        items: list[FileItem] = []
        try:
            for entry in path.iterdir():
                # 隠しファイルのフィルタリング
                if not show_hidden and entry.name.startswith("."):
                    continue
                try:
                    items.append(FileItem.from_path(entry))
                except (PermissionError, OSError):
                    continue
        except PermissionError:
            pass
        # フォルダを先に、その後ファイルを名前順で
        items.sort(key=lambda x: (not x.is_dir, x.name.lower()))
        return items

    @staticmethod
    def get_drives() -> list[Path]:
        """利用可能なドライブ一覧を取得（Windows用）"""
        drives = []
        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            drive = Path(f"{letter}:/")
            if drive.exists():
                drives.append(drive)
        return drives

    @staticmethod
    def get_quick_access_paths() -> list[tuple[str, Path]]:
        """クイックアクセスパスを取得"""
        home = Path.home()
        paths = [
            ("デスクトップ", home / "Desktop"),
            ("ドキュメント", home / "Documents"),
            ("ダウンロード", home / "Downloads"),
            ("ピクチャ", home / "Pictures"),
            ("ミュージック", home / "Music"),
            ("ビデオ", home / "Videos"),
        ]
        return [(name, p) for name, p in paths if p.exists()]

    @staticmethod
    def create_folder(parent: Path, name: str) -> Optional[Path]:
        """新規フォルダを作成"""
        new_path = parent / name
        try:
            new_path.mkdir(exist_ok=False)
            return new_path
        except Exception:
            return None

    @staticmethod
    def rename(path: Path, new_name: str) -> Optional[Path]:
        """ファイル/フォルダの名前を変更"""
        new_path = path.parent / new_name
        try:
            path.rename(new_path)
            return new_path
        except Exception:
            return None

    @staticmethod
    def delete(paths: list[Path], to_trash: bool = True) -> bool:
        """ファイル/フォルダを削除（デフォルトはゴミ箱へ）"""
        try:
            for path in paths:
                if to_trash:
                    send2trash(str(path))
                else:
                    if path.is_dir():
                        shutil.rmtree(path)
                    else:
                        path.unlink()
            return True
        except Exception:
            return False

    @staticmethod
    def copy(sources: list[Path], destination: Path) -> bool:
        """ファイル/フォルダをコピー"""
        try:
            for src in sources:
                dst = destination / src.name
                if src.is_dir():
                    shutil.copytree(src, dst)
                else:
                    shutil.copy2(src, dst)
            return True
        except Exception:
            return False

    @staticmethod
    def move(sources: list[Path], destination: Path) -> bool:
        """ファイル/フォルダを移動"""
        try:
            for src in sources:
                dst = destination / src.name
                shutil.move(str(src), str(dst))
            return True
        except Exception:
            return False

    @staticmethod
    def get_folder_size(path: Path) -> int:
        """フォルダの合計サイズを計算"""
        total = 0
        try:
            for entry in path.rglob("*"):
                if entry.is_file():
                    total += entry.stat().st_size
        except (PermissionError, OSError):
            pass
        return total

    @staticmethod
    def walk_directory(path: Path, max_depth: int = -1) -> Generator[FileItem, None, None]:
        """ディレクトリを再帰的に走査"""
        def _walk(current: Path, depth: int):
            if max_depth >= 0 and depth > max_depth:
                return
            try:
                for entry in current.iterdir():
                    try:
                        yield FileItem.from_path(entry)
                        if entry.is_dir():
                            yield from _walk(entry, depth + 1)
                    except (PermissionError, OSError):
                        continue
            except (PermissionError, OSError):
                pass

        yield from _walk(path, 0)
