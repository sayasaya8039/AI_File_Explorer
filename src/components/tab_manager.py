"""タブマネージャーコンポーネント"""
from pathlib import Path
from PySide6.QtWidgets import QTabWidget, QTabBar, QPushButton, QWidget, QHBoxLayout
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QMouseEvent


class TabBar(QTabBar):
    """カスタムタブバー：中クリックで閉じる"""

    tab_close_requested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMovable(True)
        self.setTabsClosable(True)
        self.setExpanding(False)

    def mouseReleaseEvent(self, event: QMouseEvent):
        """中クリックでタブを閉じる"""
        if event.button() == Qt.MouseButton.MiddleButton:
            index = self.tabAt(event.pos())
            if index >= 0:
                self.tab_close_requested.emit(index)
        super().mouseReleaseEvent(event)


class TabManager(QTabWidget):
    """タブ管理ウィジェット"""

    path_changed = Signal(Path)
    new_tab_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        # カスタムタブバーを設定
        self._tab_bar = TabBar()
        self.setTabBar(self._tab_bar)

        # タブ設定
        self.setDocumentMode(True)
        self.setTabsClosable(True)
        self.tabCloseRequested.connect(self._close_tab)
        self._tab_bar.tab_close_requested.connect(self._close_tab)

        # 新規タブボタン
        self._add_new_tab_button()

        # タブデータ
        self._tab_paths: dict[int, Path] = {}

    def _add_new_tab_button(self):
        """新規タブボタンを追加"""
        corner_widget = QWidget()
        corner_widget.setFixedHeight(36)
        layout = QHBoxLayout(corner_widget)
        layout.setContentsMargins(8, 4, 12, 4)
        layout.setSpacing(0)

        new_tab_btn = QPushButton("＋ 新規タブ")
        new_tab_btn.setFixedHeight(28)
        new_tab_btn.setMinimumWidth(90)
        new_tab_btn.setToolTip("新しいタブを開く (Ctrl+T)")
        new_tab_btn.setStyleSheet("""
            QPushButton {
                background-color: #38BDF8;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-weight: bold;
                color: #0F172A;
                padding: 4px 12px;
            }
            QPushButton:hover {
                background-color: #7DD3FC;
            }
            QPushButton:pressed {
                background-color: #0EA5E9;
            }
        """)
        new_tab_btn.clicked.connect(self.new_tab_requested.emit)
        layout.addWidget(new_tab_btn)

        self.setCornerWidget(corner_widget, Qt.Corner.TopRightCorner)

    def add_tab(self, widget: QWidget, path: Path, make_current: bool = True) -> int:
        """タブを追加"""
        title = path.name if path.name else str(path)
        if len(title) > 20:
            title = title[:17] + "..."

        index = self.addTab(widget, title)
        self._tab_paths[index] = path
        self.setTabToolTip(index, str(path))

        if make_current:
            self.setCurrentIndex(index)

        return index

    def update_tab_path(self, index: int, path: Path):
        """タブのパスを更新"""
        self._tab_paths[index] = path
        title = path.name if path.name else str(path)
        if len(title) > 20:
            title = title[:17] + "..."
        self.setTabText(index, title)
        self.setTabToolTip(index, str(path))

    def get_current_path(self) -> Path | None:
        """現在のタブのパスを取得"""
        index = self.currentIndex()
        return self._tab_paths.get(index)

    def _close_tab(self, index: int):
        """タブを閉じる"""
        if self.count() <= 1:
            return  # 最後のタブは閉じない

        widget = self.widget(index)
        self.removeTab(index)
        if widget:
            widget.deleteLater()

        # インデックスを再構築
        new_paths = {}
        for i in range(self.count()):
            old_index = list(self._tab_paths.keys())[i] if i < len(self._tab_paths) else i
            if old_index in self._tab_paths:
                new_paths[i] = self._tab_paths[old_index]
        self._tab_paths = new_paths

    def get_all_paths(self) -> list[Path]:
        """すべてのタブのパスを取得"""
        return list(self._tab_paths.values())
