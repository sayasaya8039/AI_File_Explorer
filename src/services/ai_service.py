"""AI分類・タグ付けサービス"""
import json
from pathlib import Path
from typing import Optional

from src.models.settings import Settings


class AIService:
    """AIを使用したファイル分類・タグ付けサービス"""

    # ファイル分類カテゴリ
    CATEGORIES = [
        "仕事・業務",
        "個人・プライベート",
        "写真・画像",
        "音楽・オーディオ",
        "動画・映像",
        "ドキュメント・文書",
        "プログラミング・開発",
        "ゲーム",
        "ダウンロード・一時ファイル",
        "バックアップ",
        "その他"
    ]

    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = None

    def _get_client(self):
        """APIクライアントを取得"""
        if self._client is not None:
            return self._client

        if self.settings.ai_provider == "anthropic" and self.settings.anthropic_api_key:
            try:
                import anthropic
                self._client = anthropic.Anthropic(api_key=self.settings.anthropic_api_key)
                return self._client
            except ImportError:
                pass

        elif self.settings.ai_provider == "openai" and self.settings.openai_api_key:
            try:
                import openai
                self._client = openai.OpenAI(api_key=self.settings.openai_api_key)
                return self._client
            except ImportError:
                pass

        elif self.settings.ai_provider == "gemini" and self.settings.gemini_api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.settings.gemini_api_key)
                self._client = genai.GenerativeModel("gemini-1.5-flash")
                return self._client
            except ImportError:
                pass

        return None

    def classify_file(self, file_path: Path) -> dict:
        """ファイルを分類してタグと説明を生成"""
        client = self._get_client()

        # クライアントがない場合はルールベースで分類
        if client is None:
            return self._rule_based_classify(file_path)

        prompt = f"""以下のファイル情報を分析し、JSON形式で分類結果を返してください。

ファイル名: {file_path.name}
拡張子: {file_path.suffix}
パス: {file_path.parent}

以下の形式で返してください:
{{
    "category": "カテゴリ名（{', '.join(self.CATEGORIES)}のいずれか）",
    "tags": ["タグ1", "タグ2", "タグ3"],
    "summary": "このファイルの簡単な説明（20文字以内）"
}}

JSONのみを返してください。"""

        try:
            if self.settings.ai_provider == "anthropic":
                response = client.messages.create(
                    model="claude-3-haiku-20240307",
                    max_tokens=200,
                    messages=[{"role": "user", "content": prompt}]
                )
                result_text = response.content[0].text
            elif self.settings.ai_provider == "openai":
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    max_tokens=200,
                    messages=[{"role": "user", "content": prompt}]
                )
                result_text = response.choices[0].message.content
            elif self.settings.ai_provider == "gemini":
                response = client.generate_content(prompt)
                result_text = response.text
            else:
                return self._rule_based_classify(file_path)

            return json.loads(result_text)

        except Exception:
            return self._rule_based_classify(file_path)

    def _rule_based_classify(self, file_path: Path) -> dict:
        """ルールベースでファイルを分類"""
        ext = file_path.suffix.lower()
        name = file_path.name.lower()

        # 拡張子ベースの分類
        ext_categories = {
            "写真・画像": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".raw"],
            "音楽・オーディオ": [".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".wma"],
            "動画・映像": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"],
            "ドキュメント・文書": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".rtf"],
            "プログラミング・開発": [".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".java", ".cpp", ".c", ".h", ".rs", ".go"],
            "バックアップ": [".zip", ".rar", ".7z", ".tar", ".gz", ".bak"],
            "ゲーム": [".exe", ".msi"] if "game" in name or "steam" in str(file_path).lower() else [],
        }

        category = "その他"
        tags = []

        for cat, extensions in ext_categories.items():
            if ext in extensions:
                category = cat
                break

        # パスベースの追加分類
        path_str = str(file_path).lower()
        if "desktop" in path_str:
            tags.append("デスクトップ")
        if "download" in path_str:
            tags.append("ダウンロード")
            if category == "その他":
                category = "ダウンロード・一時ファイル"
        if "document" in path_str:
            tags.append("ドキュメント")
        if "work" in path_str or "仕事" in path_str:
            tags.append("仕事")
            category = "仕事・業務"

        # ファイル名からタグを生成
        if ext:
            tags.append(ext[1:].upper())

        return {
            "category": category,
            "tags": tags[:5],
            "summary": f"{ext[1:].upper()}ファイル" if ext else "ファイル"
        }

    def suggest_desktop_cleanup(self, desktop_path: Path) -> list[dict]:
        """デスクトップの整理提案を生成"""
        suggestions = []

        if not desktop_path.exists():
            return suggestions

        files_by_category: dict[str, list[Path]] = {}

        for item in desktop_path.iterdir():
            if item.name.startswith("."):
                continue

            classification = self._rule_based_classify(item)
            category = classification["category"]

            if category not in files_by_category:
                files_by_category[category] = []
            files_by_category[category].append(item)

        # 3つ以上同じカテゴリがあれば整理提案
        for category, files in files_by_category.items():
            if len(files) >= 3:
                suggestions.append({
                    "category": category,
                    "files": [f.name for f in files],
                    "suggestion": f"「{category}」フォルダにまとめる",
                    "target_folder": category.replace("・", "_").replace("／", "_")
                })

        return suggestions

    def batch_classify(
        self,
        paths: list[Path],
        progress_callback: Optional[callable] = None
    ) -> dict[Path, dict]:
        """複数ファイルを一括分類"""
        results = {}
        total = len(paths)

        for i, path in enumerate(paths):
            results[path] = self.classify_file(path)
            if progress_callback:
                progress_callback(i + 1, total, path.name)

        return results
