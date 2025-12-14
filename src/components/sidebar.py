"""サイドバーコンポーネント"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem,
    QLabel, QPushButton, QFrame
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIcon

from src.services.file_service import FileService


class Sidebar(QWidget):
    """サイドバー：クイックアクセス・ドライブ・タグ"""

    path_selected = Signal(Path)
    tag_selected = Signal(str)  # タグ検索用シグナル

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setMinimumWidth(200)
        self.setMaximumWidth(300)
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        """UIを構築"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # サイドバーラベル用スタイル（白系）
        label_style = "font-weight: bold; font-size: 14px; color: #FFFFFF;"
        tree_style = """
            QTreeWidget {
                background-color: transparent;
                border: none;
                color: #FFFFFF;
            }
            QTreeWidget::item {
                padding: 4px;
                color: #FFFFFF;
            }
            QTreeWidget::item:hover {
                background-color: rgba(255, 255, 255, 0.2);
            }
            QTreeWidget::item:selected {
                background-color: rgba(255, 255, 255, 0.3);
            }
        """

        # クイックアクセス
        quick_label = QLabel("クイックアクセス")
        quick_label.setStyleSheet(label_style)
        layout.addWidget(quick_label)

        self.quick_tree = QTreeWidget()
        self.quick_tree.setHeaderHidden(True)
        self.quick_tree.setIndentation(16)
        self.quick_tree.setMaximumHeight(200)
        self.quick_tree.setStyleSheet(tree_style)
        self.quick_tree.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.quick_tree)

        # セパレータ
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep1)

        # ドライブ
        drive_label = QLabel("ドライブ")
        drive_label.setStyleSheet(label_style)
        layout.addWidget(drive_label)

        self.drive_tree = QTreeWidget()
        self.drive_tree.setHeaderHidden(True)
        self.drive_tree.setIndentation(16)
        self.drive_tree.setMaximumHeight(150)
        self.drive_tree.setStyleSheet(tree_style)
        self.drive_tree.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.drive_tree)

        # セパレータ
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep2)

        # タグ
        tag_label = QLabel("タグ")
        tag_label.setStyleSheet(label_style)
        layout.addWidget(tag_label)

        self.tag_tree = QTreeWidget()
        self.tag_tree.setHeaderHidden(True)
        self.tag_tree.setIndentation(16)
        self.tag_tree.setStyleSheet(tree_style)
        self.tag_tree.itemClicked.connect(self._on_tag_clicked)
        layout.addWidget(self.tag_tree)

        # スペーサー
        layout.addStretch()

        # AIデスクトップ整理ボタン
        self.cleanup_btn = QPushButton("デスクトップを整理")
        self.cleanup_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7DD3FC, stop:1 #38BDF8);
                border-radius: 12px;
                padding: 10px;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.cleanup_btn)

    def _load_data(self):
        """データを読み込む"""
        # クイックアクセス
        self.quick_tree.clear()
        for name, path in FileService.get_quick_access_paths():
            item = QTreeWidgetItem([name])
            item.setData(0, Qt.ItemDataRole.UserRole, path)
            self.quick_tree.addTopLevelItem(item)

        # ドライブ
        self.drive_tree.clear()
        for drive in FileService.get_drives():
            item = QTreeWidgetItem([str(drive)])
            item.setData(0, Qt.ItemDataRole.UserRole, drive)
            self.drive_tree.addTopLevelItem(item)

        # デフォルトタグ
        self._load_tags()

    def _load_tags(self):
        """タグを読み込む"""
        self.tag_tree.clear()
        self._existing_tags = set()  # 既存タグを追跡
        default_tags = [
            "仕事",
            "個人",
            "重要",
            "あとで見る",
            "アーカイブ",
        ]
        for tag in default_tags:
            self._add_tag_item(tag)

    def _add_tag_item(self, tag: str):
        """タグアイテムを追加（内部用）"""
        if tag and tag not in self._existing_tags:
            item = QTreeWidgetItem([f"# {tag}"])
            item.setData(0, Qt.ItemDataRole.UserRole, tag)
            self.tag_tree.addTopLevelItem(item)
            self._existing_tags.add(tag)

    def _on_item_clicked(self, item: QTreeWidgetItem, column: int):
        """アイテムがクリックされた"""
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if isinstance(path, Path):
            self.path_selected.emit(path)

    def _on_tag_clicked(self, item: QTreeWidgetItem, column: int):
        """タグがクリックされた"""
        tag = item.data(0, Qt.ItemDataRole.UserRole)
        if tag:
            self.tag_selected.emit(tag)

    def add_tag(self, tag: str):
        """タグを追加（重複チェック付き）"""
        self._add_tag_item(tag)

    def add_tags(self, tags: list[str]):
        """複数タグを追加（重複チェック付き）"""
        for tag in tags:
            self._add_tag_item(tag)
