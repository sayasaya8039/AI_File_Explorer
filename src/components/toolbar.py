"""ツールバーコンポーネント"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QToolButton, QLineEdit,
    QMenu, QButtonGroup, QFrame
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIcon, QAction


class Toolbar(QWidget):
    """ナビゲーション＆ツールバー"""

    # ナビゲーションシグナル
    back_clicked = Signal()
    forward_clicked = Signal()
    up_clicked = Signal()
    refresh_clicked = Signal()
    path_entered = Signal(Path)
    view_mode_changed = Signal(str)  # icons, list, details, tiles
    settings_clicked = Signal()

    # ファイル操作シグナル
    new_folder_clicked = Signal()
    new_file_clicked = Signal()
    cut_clicked = Signal()
    copy_clicked = Signal()
    paste_clicked = Signal()
    rename_clicked = Signal()
    delete_clicked = Signal()
    sort_requested = Signal(str, bool)  # column, ascending

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        """UIを構築"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(2)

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
                color: #1E293B;
            }
            QLineEdit:focus {
                border-color: #7DD3FC;
            }
        """)
        self.path_bar.returnPressed.connect(self._on_path_entered)
        layout.addWidget(self.path_bar, stretch=1)

        layout.addSpacing(8)

        # 区切り線
        layout.addWidget(self._create_separator())
        layout.addSpacing(4)

        # 新規作成ボタン（ドロップダウン付き）
        self.new_btn = self._create_tool_button("＋", "新規作成")
        self.new_btn.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        new_menu = QMenu(self)
        new_folder_action = new_menu.addAction("📁 新しいフォルダー")
        new_folder_action.triggered.connect(self.new_folder_clicked.emit)
        new_file_action = new_menu.addAction("📄 新しいファイル")
        new_file_action.triggered.connect(self.new_file_clicked.emit)
        self.new_btn.setMenu(new_menu)
        self.new_btn.clicked.connect(self.new_folder_clicked.emit)
        layout.addWidget(self.new_btn)

        layout.addSpacing(4)
        layout.addWidget(self._create_separator())
        layout.addSpacing(4)

        # 切り取り
        self.cut_btn = self._create_tool_button("✂", "切り取り (Ctrl+X)")
        self.cut_btn.clicked.connect(self.cut_clicked.emit)
        layout.addWidget(self.cut_btn)

        # コピー
        self.copy_btn = self._create_tool_button("⎘", "コピー (Ctrl+C)")
        self.copy_btn.clicked.connect(self.copy_clicked.emit)
        layout.addWidget(self.copy_btn)

        # 貼り付け
        self.paste_btn = self._create_tool_button("📋", "貼り付け (Ctrl+V)")
        self.paste_btn.clicked.connect(self.paste_clicked.emit)
        layout.addWidget(self.paste_btn)

        layout.addSpacing(4)
        layout.addWidget(self._create_separator())
        layout.addSpacing(4)

        # 名前を変更
        self.rename_btn = self._create_tool_button("✏", "名前を変更 (F2)")
        self.rename_btn.clicked.connect(self.rename_clicked.emit)
        layout.addWidget(self.rename_btn)

        # 削除
        self.delete_btn = self._create_tool_button("🗑", "削除 (Delete)")
        self.delete_btn.clicked.connect(self.delete_clicked.emit)
        layout.addWidget(self.delete_btn)

        layout.addSpacing(4)
        layout.addWidget(self._create_separator())
        layout.addSpacing(4)

        # 並べ替え
        self.sort_btn = self._create_tool_button("↕", "並べ替え")
        self.sort_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        sort_menu = QMenu(self)
        sort_name_asc = sort_menu.addAction("名前 (昇順)")
        sort_name_asc.triggered.connect(lambda: self.sort_requested.emit("name", True))
        sort_name_desc = sort_menu.addAction("名前 (降順)")
        sort_name_desc.triggered.connect(lambda: self.sort_requested.emit("name", False))
        sort_menu.addSeparator()
        sort_date_asc = sort_menu.addAction("更新日時 (古い順)")
        sort_date_asc.triggered.connect(lambda: self.sort_requested.emit("date", True))
        sort_date_desc = sort_menu.addAction("更新日時 (新しい順)")
        sort_date_desc.triggered.connect(lambda: self.sort_requested.emit("date", False))
        sort_menu.addSeparator()
        sort_size_asc = sort_menu.addAction("サイズ (小さい順)")
        sort_size_asc.triggered.connect(lambda: self.sort_requested.emit("size", True))
        sort_size_desc = sort_menu.addAction("サイズ (大きい順)")
        sort_size_desc.triggered.connect(lambda: self.sort_requested.emit("size", False))
        sort_menu.addSeparator()
        sort_type_asc = sort_menu.addAction("種類 (昇順)")
        sort_type_asc.triggered.connect(lambda: self.sort_requested.emit("type", True))
        self.sort_btn.setMenu(sort_menu)
        layout.addWidget(self.sort_btn)

        # 表示モード切替（ドロップダウン）
        self.view_btn = self._create_tool_button("☰", "表示")
        self.view_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        view_menu = QMenu(self)

        icons_action = view_menu.addAction("⊞ アイコン")
        icons_action.triggered.connect(lambda: self.view_mode_changed.emit("icons"))
        list_action = view_menu.addAction("≡ リスト")
        list_action.triggered.connect(lambda: self.view_mode_changed.emit("list"))
        details_action = view_menu.addAction("☰ 詳細")
        details_action.triggered.connect(lambda: self.view_mode_changed.emit("details"))
        tiles_action = view_menu.addAction("⊟ タイル")
        tiles_action.triggered.connect(lambda: self.view_mode_changed.emit("tiles"))

        self.view_btn.setMenu(view_menu)
        layout.addWidget(self.view_btn)

        layout.addSpacing(4)
        layout.addWidget(self._create_separator())
        layout.addSpacing(4)

        # 設定ボタン
        self.settings_btn = self._create_tool_button("⚙", "設定")
        self.settings_btn.clicked.connect(self.settings_clicked.emit)
        layout.addWidget(self.settings_btn)

    def _create_tool_button(self, text: str, tooltip: str, checkable: bool = False) -> QToolButton:
        """ツールボタンを作成"""
        btn = QToolButton()
        btn.setText(text)
        btn.setToolTip(tooltip)
        btn.setFixedSize(36, 32)
        btn.setCheckable(checkable)
        btn.setStyleSheet("""
            QToolButton {
                font-size: 16px;
                border: none;
                border-radius: 4px;
                background: transparent;
                color: #E0F2FE;
            }
            QToolButton:hover {
                background-color: rgba(125, 211, 252, 0.3);
                color: #FFFFFF;
            }
            QToolButton:pressed {
                background-color: rgba(125, 211, 252, 0.5);
            }
            QToolButton:checked {
                background-color: rgba(125, 211, 252, 0.5);
            }
            QToolButton:disabled {
                color: #64748B;
            }
            QToolButton::menu-indicator {
                image: none;
                width: 8px;
            }
            QToolButton::menu-button {
                border: none;
                width: 12px;
            }
        """)
        return btn

    def _create_separator(self) -> QFrame:
        """区切り線を作成"""
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("color: rgba(255, 255, 255, 0.3);")
        return separator

    def _on_path_entered(self):
        """パス入力確定"""
        text = self.path_bar.text().strip()
        if text:
            path = Path(text)
            if path.exists():
                self.path_entered.emit(path)

    def set_path(self, path: Path):
        """パスを表示"""
        self.path_bar.setText(str(path))

    def set_navigation_state(self, can_back: bool, can_forward: bool, can_up: bool):
        """ナビゲーションボタンの状態を設定"""
        self.back_btn.setEnabled(can_back)
        self.forward_btn.setEnabled(can_forward)
        self.up_btn.setEnabled(can_up)

    def set_selection_state(self, has_selection: bool, single_selection: bool = False):
        """選択状態に応じてボタンを有効/無効化"""
        self.cut_btn.setEnabled(has_selection)
        self.copy_btn.setEnabled(has_selection)
        self.rename_btn.setEnabled(single_selection)
        self.delete_btn.setEnabled(has_selection)

    def set_paste_enabled(self, enabled: bool):
        """貼り付けボタンの有効/無効を設定"""
        self.paste_btn.setEnabled(enabled)
