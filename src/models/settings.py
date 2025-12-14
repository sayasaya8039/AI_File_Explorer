"""設定管理モデル"""
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional


@dataclass
class Settings:
    """アプリケーション設定"""
    # AI設定
    ai_provider: str = "anthropic"  # "anthropic", "openai", "gemini"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    gemini_api_key: str = ""

    # 表示設定
    theme: str = "light"  # "light" または "dark"
    view_mode: str = "details"  # "icons", "list", "details", "tiles"
    icon_size: int = 32
    show_hidden_files: bool = False

    # 検索設定
    search_content: bool = True  # ファイル内容も検索
    search_index_enabled: bool = True

    # 自動整理設定
    auto_tag_enabled: bool = True
    desktop_cleanup_enabled: bool = True

    # ウィンドウ設定
    window_width: int = 1200
    window_height: int = 800
    sidebar_width: int = 250

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Settings":
        """設定をファイルから読み込む"""
        if path is None:
            path = Path.home() / ".ai_file_explorer" / "settings.json"

        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return cls(**data)
            except Exception:
                pass
        return cls()

    def save(self, path: Optional[Path] = None) -> None:
        """設定をファイルに保存"""
        if path is None:
            path = Path.home() / ".ai_file_explorer" / "settings.json"

        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, indent=2, ensure_ascii=False)
