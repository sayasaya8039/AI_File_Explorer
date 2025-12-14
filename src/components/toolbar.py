"""ツールバーコンポーネント"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QToolButton, QLineEdit,
    QMenu, QButtonGroup
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIcon, QAction


class Toolbar(QWidget):
    """ナビゲーション＆ツールバー"""

    back_clicked = Signal()
    forward_clicked = Signal()
    up_clicked = Signal()
    refresh_clicked = Signal()
    path_entered = Signal(Path)
    view_mode_changed = Signal(str)  # icons, list, details, tiles
    settings_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        """UIを構築"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(4)

        # ナビゲーションボタン
        self.back_btn = self._create_tool_button("←", "戻る (Alt+Left)")
        self.back_btn.clicked.connect(self.back_clicked.emit)
        layout.addWidget(self.back_btn)

        self.forward_btn = self._create_tool_button("→", "進む (Alt+Right)")
        self.forward_btn.clicked.connect(self.forward_clicked.emit)
        layout.addWidget(self.forward_btn)

        self.up_btn = self._create_tool_button("↑", "上へ (Alt+Up)")
        self.up_btn.clicked.connect(self.up_clicked.emit)
        layout.addWidget(self.up_btn)

        self.refresh_btn = self._create_tool_button("⟳", "更新 (F5)")
        self.refresh_btn.clicked.connect(self.refresh_clicked.emit)
        layout.addWidget(self.refresh_btn)

        layout.addSpacing(8)

        # パスバー
        self.path_bar = QLineEdit()
        self.path_bar.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.8);
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 6px 12px;
            }
            QLineEdit:focus {
                border-color: #7DD3FC;
            }
        """)
        self.path_bar.returnPressed.connect(self._on_path_entered)
        layout.addWidget(self.path_bar, stretch=1)

        layout.addSpacing(8)

        # ビューモード切替
        self.view_group = QButtonGroup(self)
        self.view_group.setExclusive(True)

        self.icon_view_btn = self._create_tool_button("⊞", "アイコン表示", checkable=True)
        self.icon_view_btn.setProperty("view_mode", "icons")
        self.view_group.addButton(self.icon_view_btn)
        layout.addWidget(self.icon_view_btn)

        self.list_view_btn = self._create_tool_button("≡", "リスト表示", checkable=True)
        self.list_view_btn.setProperty("view_mode", "list")
        self.view_group.addButton(self.list_view_btn)
        layout.addWidget(self.list_view_btn)

        self.detail_view_btn = self._create_tool_button("☰", "詳細表示", checkable=True)
        self.detail_view_btn.setProperty("view_mode", "details")
        self.detail_view_btn.setChecked(True)
        self.view_group.addButton(self.detail_view_btn)
        layout.addWidget(self.detail_view_btn)

        self.view_group.buttonClicked.connect(self._on_view_mode_clicked)

        layout.addSpacing(8)

        # 設定ボタン
        self.settings_btn = self._create_tool_button("⚙", "設定")
        self.settings_btn.clicked.connect(self.settings_clicked.emit)
        layout.addWidget(self.settings_btn)

    def _create_tool_button(self, text: str, tooltip: str, checkable: bool = False) -> QToolButton:
        """ツールボタンを作成"""
        btn = QToolButton()
        btn.setText(text)
        btn.setToolTip(tooltip)
        btn.setFixedSize(32, 32)
        btn.setCheckable(checkable)
        btn.setStyleSheet("""
            QToolButton {
                font-size: 16px;
                border: none;
                border-radius: 6px;
                background: transparent;
            }
            QToolButton:hover {
                background-color: rgba(125, 211, 252, 0.3);
            }
            QToolButton:checked {
                background-color: rgba(125, 211, 252, 0.5);
            }
        """)
        return btn

    def _on_path_entered(self):
        """パス入力確定"""
        text = self.path_bar.text().strip()
        if text:
            path = Path(text)
            if path.exists():
                self.path_entered.emit(path)

    def _on_view_mode_clicked(self, button: QToolButton):
        """ビューモード切替"""
        mode = button.property("view_mode")
        if mode:
            self.view_mode_changed.emit(mode)

    def set_path(self, path: Path):
        """パスを表示"""
        self.path_bar.setText(str(path))

    def set_navigation_state(self, can_back: bool, can_forward: bool, can_up: bool):
        """ナビゲーションボタンの状態を設定"""
        self.back_btn.setEnabled(can_back)
        self.forward_btn.setEnabled(can_forward)
        self.up_btn.setEnabled(can_up)
