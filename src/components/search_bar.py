"""検索バーコンポーネント"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QPushButton,
    QCompleter, QListView
)
from PySide6.QtCore import Signal, Qt, QTimer, QStringListModel
from PySide6.QtGui import QKeyEvent


class SearchBar(QWidget):
    """検索バー：リアルタイム検索対応"""

    search_requested = Signal(str)  # 検索実行
    search_cleared = Signal()  # 検索クリア

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._debounce_timer = QTimer()
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.timeout.connect(self._emit_search)

    def _setup_ui(self):
        """UIを構築"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # 検索入力欄
        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchBar")
        self.search_input.setPlaceholderText("ファイルを検索... (Ctrl+F)")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self._on_text_changed)
        self.search_input.returnPressed.connect(self._on_return_pressed)

        # オートコンプリート
        self._completer = QCompleter()
        self._completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self._completer_model = QStringListModel()
        self._completer.setModel(self._completer_model)
        self.search_input.setCompleter(self._completer)

        layout.addWidget(self.search_input)

        # AI検索ボタン
        self.ai_search_btn = QPushButton("AI検索")
        self.ai_search_btn.setFixedWidth(80)
        self.ai_search_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7DD3FC, stop:1 #38BDF8);
            }
        """)
        layout.addWidget(self.ai_search_btn)

    def _on_text_changed(self, text: str):
        """テキスト変更時（デバウンス付き）"""
        self._debounce_timer.stop()
        if text:
            self._debounce_timer.start(300)  # 300ms待ってから検索
        else:
            self.search_cleared.emit()

    def _on_return_pressed(self):
        """Enterキー押下"""
        self._debounce_timer.stop()
        self._emit_search()

    def _emit_search(self):
        """検索シグナルを発行"""
        text = self.search_input.text().strip()
        if text:
            self.search_requested.emit(text)

    def set_suggestions(self, suggestions: list[str]):
        """サジェストを設定"""
        self._completer_model.setStringList(suggestions)

    def clear(self):
        """検索をクリア"""
        self.search_input.clear()

    def get_text(self) -> str:
        """検索テキストを取得"""
        return self.search_input.text().strip()

    def focus(self):
        """フォーカスを設定"""
        self.search_input.setFocus()
        self.search_input.selectAll()
