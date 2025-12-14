"""AIパネルコンポーネント"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QProgressBar, QTextEdit
)
from PySide6.QtCore import Signal, Qt, QThread, QObject

from src.models.file_item import FileItem
from src.models.settings import Settings
from src.services.ai_service import AIService


class AIWorker(QObject):
    """AI処理ワーカー"""
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, ai_service: AIService, file_path: Path):
        super().__init__()
        self.ai_service = ai_service
        self.file_path = file_path

    def run(self):
        """分類を実行"""
        try:
            result = self.ai_service.classify_file(self.file_path)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class AIPanel(QWidget):
    """AI分類・情報パネル"""

    tag_applied = Signal(Path, list)
    cleanup_requested = Signal(list)

    def __init__(self, settings: Settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.ai_service = AIService(settings)
        self._current_item: FileItem | None = None
        self._setup_ui()

    def _setup_ui(self):
        """UIを構築"""
        self.setObjectName("aiPanel")
        self.setMaximumWidth(300)

        # 白系スタイル
        label_style = "font-weight: bold; color: #FFFFFF;"
        text_style = "color: #FFFFFF;"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        # タイトル
        title = QLabel("AI分析")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(title)

        # ファイル情報
        self.file_info = QLabel("ファイルを選択してください")
        self.file_info.setWordWrap(True)
        self.file_info.setStyleSheet("color: #E0F2FE;")
        layout.addWidget(self.file_info)

        # セパレータ
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep1)

        # カテゴリ
        cat_label = QLabel("カテゴリ")
        cat_label.setStyleSheet(label_style)
        layout.addWidget(cat_label)

        self.category_label = QLabel("-")
        self.category_label.setStyleSheet("""
            background-color: rgba(125, 211, 252, 0.3);
            border-radius: 8px;
            padding: 8px;
            color: #FFFFFF;
        """)
        layout.addWidget(self.category_label)

        # タグ
        tag_label = QLabel("タグ")
        tag_label.setStyleSheet(label_style)
        layout.addWidget(tag_label)

        self.tags_container = QWidget()
        self.tags_layout = QHBoxLayout(self.tags_container)
        self.tags_layout.setContentsMargins(0, 0, 0, 0)
        self.tags_layout.setSpacing(4)
        layout.addWidget(self.tags_container)

        # 説明
        desc_label = QLabel("説明")
        desc_label.setStyleSheet(label_style)
        layout.addWidget(desc_label)

        self.description_label = QLabel("-")
        self.description_label.setWordWrap(True)
        self.description_label.setStyleSheet(text_style)
        layout.addWidget(self.description_label)

        # セパレータ
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep2)

        # 分析ボタン
        self.analyze_btn = QPushButton("AIで分析")
        self.analyze_btn.clicked.connect(self._analyze_file)
        self.analyze_btn.setEnabled(False)
        layout.addWidget(self.analyze_btn)

        # プログレスバー
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setTextVisible(False)
        self.progress.setMaximum(0)  # 不定
        layout.addWidget(self.progress)

        # タグ適用ボタン
        self.apply_tags_btn = QPushButton("タグを適用")
        self.apply_tags_btn.clicked.connect(self._apply_tags)
        self.apply_tags_btn.setEnabled(False)
        self.apply_tags_btn.setVisible(False)
        layout.addWidget(self.apply_tags_btn)

        layout.addStretch()

        # デスクトップ整理セクション
        sep3 = QFrame()
        sep3.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep3)

        cleanup_label = QLabel("デスクトップ整理")
        cleanup_label.setStyleSheet("font-weight: bold; color: #FFFFFF;")
        layout.addWidget(cleanup_label)

        self.cleanup_btn = QPushButton("整理提案を表示")
        self.cleanup_btn.clicked.connect(self._show_cleanup_suggestions)
        layout.addWidget(self.cleanup_btn)

        self.cleanup_info = QLabel("")
        self.cleanup_info.setWordWrap(True)
        self.cleanup_info.setStyleSheet("color: #E0F2FE; font-size: 11px;")
        layout.addWidget(self.cleanup_info)

    def set_file(self, item: FileItem | None):
        """表示するファイルを設定"""
        self._current_item = item
        self._current_result = None

        if item:
            self.file_info.setText(f"{item.name}\n{item.size_str}")
            self.analyze_btn.setEnabled(True)

            # 既存のAI情報があれば表示
            if item.ai_category:
                self.category_label.setText(item.ai_category)
            else:
                self.category_label.setText("-")

            self._update_tags(item.tags)

            if item.ai_summary:
                self.description_label.setText(item.ai_summary)
            else:
                self.description_label.setText("-")
        else:
            self.file_info.setText("ファイルを選択してください")
            self.analyze_btn.setEnabled(False)
            self.category_label.setText("-")
            self._update_tags([])
            self.description_label.setText("-")

        self.apply_tags_btn.setVisible(False)

    def _update_tags(self, tags: list[str]):
        """タグ表示を更新"""
        # 既存のタグをクリア
        while self.tags_layout.count():
            child = self.tags_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        if tags:
            for tag in tags[:5]:
                tag_label = QLabel(tag)
                tag_label.setObjectName("tagLabel")
                tag_label.setStyleSheet("""
                    background-color: rgba(125, 211, 252, 0.5);
                    border-radius: 10px;
                    padding: 4px 8px;
                    font-size: 11px;
                    color: #FFFFFF;
                """)
                self.tags_layout.addWidget(tag_label)
            self.tags_layout.addStretch()
        else:
            no_tags = QLabel("タグなし")
            no_tags.setStyleSheet("color: #E0F2FE;")
            self.tags_layout.addWidget(no_tags)

    def _analyze_file(self):
        """ファイルをAIで分析"""
        if not self._current_item:
            return

        self.progress.setVisible(True)
        self.analyze_btn.setEnabled(False)

        # AI分析を実行
        result = self.ai_service.classify_file(self._current_item.path)
        self._on_analysis_complete(result)

    def _on_analysis_complete(self, result: dict):
        """分析完了"""
        self.progress.setVisible(False)
        self.analyze_btn.setEnabled(True)

        self._current_result = result
        self.category_label.setText(result.get("category", "-"))
        self._update_tags(result.get("tags", []))
        self.description_label.setText(result.get("summary", "-"))

        self.apply_tags_btn.setVisible(True)
        self.apply_tags_btn.setEnabled(True)

    def _apply_tags(self):
        """タグを適用"""
        if self._current_item and self._current_result:
            tags = self._current_result.get("tags", [])
            self.tag_applied.emit(self._current_item.path, tags)
            self.apply_tags_btn.setEnabled(False)
            self.apply_tags_btn.setText("適用済み")

    def _show_cleanup_suggestions(self):
        """デスクトップ整理提案を表示"""
        desktop = Path.home() / "Desktop"
        suggestions = self.ai_service.suggest_desktop_cleanup(desktop)

        if suggestions:
            info_text = "整理提案:\n"
            for s in suggestions[:3]:
                info_text += f"• {len(s['files'])}件 → {s['suggestion']}\n"
            self.cleanup_info.setText(info_text)
            self.cleanup_requested.emit(suggestions)
        else:
            self.cleanup_info.setText("デスクトップは整理されています")
