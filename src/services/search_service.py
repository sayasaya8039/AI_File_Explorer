"""高速検索サービス"""
import sqlite3
import threading
from pathlib import Path
from typing import Optional, Callable
from datetime import datetime

from src.models.file_item import FileItem


class SearchService:
    """ファイル検索とインデックス管理を提供するサービス"""

    def __init__(self, db_path: Optional[Path] = None):
        if db_path is None:
            db_path = Path.home() / ".ai_file_explorer" / "index.db"
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self._init_db()
        self._lock = threading.Lock()

    def _init_db(self) -> None:
        """データベースを初期化"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS files (
                    id INTEGER PRIMARY KEY,
                    path TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    extension TEXT,
                    is_dir INTEGER,
                    size INTEGER,
                    modified REAL,
                    indexed_at REAL,
                    tags TEXT,
                    ai_category TEXT,
                    ai_summary TEXT
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_name ON files(name)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_extension ON files(extension)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_tags ON files(tags)")

    def index_directory(
        self,
        path: Path,
        progress_callback: Optional[Callable[[int, str], None]] = None
    ) -> int:
        """ディレクトリをインデックス化"""
        count = 0
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                try:
                    for entry in path.rglob("*"):
                        try:
                            stat = entry.stat()
                            conn.execute("""
                                INSERT OR REPLACE INTO files
                                (path, name, extension, is_dir, size, modified, indexed_at)
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                            """, (
                                str(entry),
                                entry.name,
                                entry.suffix.lower() if entry.is_file() else "",
                                1 if entry.is_dir() else 0,
                                stat.st_size if entry.is_file() else 0,
                                stat.st_mtime,
                                datetime.now().timestamp()
                            ))
                            count += 1
                            if progress_callback and count % 100 == 0:
                                progress_callback(count, str(entry))
                        except (PermissionError, OSError):
                            continue
                    conn.commit()
                except Exception:
                    pass
        return count

    def search(
        self,
        query: str,
        path: Optional[Path] = None,
        extensions: Optional[list[str]] = None,
        tags: Optional[list[str]] = None,
        limit: int = 100
    ) -> list[FileItem]:
        """ファイルを検索"""
        results: list[FileItem] = []
        conditions = ["name LIKE ?"]
        params: list = [f"%{query}%"]

        if path:
            conditions.append("path LIKE ?")
            params.append(f"{path}%")

        if extensions:
            placeholders = ",".join("?" * len(extensions))
            conditions.append(f"extension IN ({placeholders})")
            params.extend(extensions)

        if tags:
            tag_conditions = " OR ".join(["tags LIKE ?" for _ in tags])
            conditions.append(f"({tag_conditions})")
            params.extend([f"%{tag}%" for tag in tags])

        where_clause = " AND ".join(conditions)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(f"""
                SELECT path, name, extension, is_dir, size, modified, tags, ai_category, ai_summary
                FROM files
                WHERE {where_clause}
                ORDER BY is_dir DESC, name ASC
                LIMIT ?
            """, params + [limit])

            for row in cursor.fetchall():
                try:
                    p = Path(row[0])
                    if p.exists():
                        item = FileItem(
                            path=p,
                            name=row[1],
                            extension=row[2],
                            is_dir=bool(row[3]),
                            size=row[4],
                            modified=datetime.fromtimestamp(row[5]) if row[5] else None,
                            tags=row[6].split(",") if row[6] else [],
                            ai_category=row[7] or "",
                            ai_summary=row[8] or ""
                        )
                        results.append(item)
                except Exception:
                    continue

        return results

    def quick_search(self, query: str, path: Path, limit: int = 50) -> list[FileItem]:
        """リアルタイム検索（インデックスなし）"""
        results: list[FileItem] = []
        query_lower = query.lower()

        try:
            for entry in path.iterdir():
                if query_lower in entry.name.lower():
                    try:
                        results.append(FileItem.from_path(entry))
                        if len(results) >= limit:
                            break
                    except (PermissionError, OSError):
                        continue
        except (PermissionError, OSError):
            pass

        results.sort(key=lambda x: (not x.is_dir, x.name.lower()))
        return results

    def update_tags(self, path: Path, tags: list[str]) -> None:
        """ファイルのタグを更新（ファイルが存在しなければ追加）"""
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                # まず更新を試みる
                cursor = conn.execute(
                    "UPDATE files SET tags = ? WHERE path = ?",
                    (",".join(tags), str(path))
                )
                # 更新されなかった場合は新規挿入
                if cursor.rowcount == 0:
                    try:
                        stat = path.stat()
                        conn.execute("""
                            INSERT INTO files
                            (path, name, extension, is_dir, size, modified, indexed_at, tags)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            str(path),
                            path.name,
                            path.suffix.lower() if path.is_file() else "",
                            1 if path.is_dir() else 0,
                            stat.st_size if path.is_file() else 0,
                            stat.st_mtime,
                            datetime.now().timestamp(),
                            ",".join(tags)
                        ))
                    except (PermissionError, OSError):
                        pass
                conn.commit()

    def update_ai_info(self, path: Path, category: str, summary: str, tags: list[str] = None) -> None:
        """AIによる分類情報を更新（ファイルが存在しなければ追加）"""
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                if tags is not None:
                    cursor = conn.execute(
                        "UPDATE files SET ai_category = ?, ai_summary = ?, tags = ? WHERE path = ?",
                        (category, summary, ",".join(tags), str(path))
                    )
                else:
                    cursor = conn.execute(
                        "UPDATE files SET ai_category = ?, ai_summary = ? WHERE path = ?",
                        (category, summary, str(path))
                    )
                # 更新されなかった場合は新規挿入
                if cursor.rowcount == 0:
                    try:
                        stat = path.stat()
                        conn.execute("""
                            INSERT INTO files
                            (path, name, extension, is_dir, size, modified, indexed_at, ai_category, ai_summary, tags)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            str(path),
                            path.name,
                            path.suffix.lower() if path.is_file() else "",
                            1 if path.is_dir() else 0,
                            stat.st_size if path.is_file() else 0,
                            stat.st_mtime,
                            datetime.now().timestamp(),
                            category,
                            summary,
                            ",".join(tags) if tags else ""
                        ))
                    except (PermissionError, OSError):
                        pass
                conn.commit()

    def get_all_tags(self) -> list[str]:
        """データベースに保存されている全タグを取得"""
        tags = set()
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT DISTINCT tags FROM files WHERE tags IS NOT NULL AND tags != ''")
            for row in cursor.fetchall():
                if row[0]:
                    for tag in row[0].split(","):
                        tag = tag.strip()
                        if tag:
                            tags.add(tag)
        return sorted(tags)

    def search_by_tag(self, tag: str, limit: int = 100) -> list[FileItem]:
        """タグでファイルを検索"""
        results: list[FileItem] = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT path, name, extension, is_dir, size, modified, tags, ai_category, ai_summary
                FROM files
                WHERE tags LIKE ?
                ORDER BY is_dir DESC, name ASC
                LIMIT ?
            """, (f"%{tag}%", limit))

            for row in cursor.fetchall():
                try:
                    p = Path(row[0])
                    if p.exists():
                        item = FileItem(
                            path=p,
                            name=row[1],
                            extension=row[2],
                            is_dir=bool(row[3]),
                            size=row[4],
                            modified=datetime.fromtimestamp(row[5]) if row[5] else None,
                            tags=row[6].split(",") if row[6] else [],
                            ai_category=row[7] or "",
                            ai_summary=row[8] or ""
                        )
                        results.append(item)
                except Exception:
                    continue

        return results

    def get_ai_info_for_paths(self, paths: list[Path]) -> dict[Path, dict]:
        """複数パスのAI情報を取得"""
        result = {}
        if not paths:
            return result

        with sqlite3.connect(self.db_path) as conn:
            placeholders = ",".join("?" * len(paths))
            cursor = conn.execute(f"""
                SELECT path, tags, ai_category, ai_summary
                FROM files
                WHERE path IN ({placeholders})
            """, [str(p) for p in paths])

            for row in cursor.fetchall():
                path = Path(row[0])
                result[path] = {
                    "tags": row[1].split(",") if row[1] else [],
                    "category": row[2] or "",
                    "summary": row[3] or ""
                }

        return result

    def clear_index(self) -> None:
        """インデックスをクリア"""
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM files")
                conn.commit()
