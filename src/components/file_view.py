"""ファイルビューコンポーネント"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QListView,
    QTreeView, QHeaderView, QAbstractItemView, QMenu, QMessageBox,
    QInputDialog, QStyledItemDelegate, QStyle
)
from PySide6.QtCore import Signal, Qt, QModelIndex, QAbstractTableModel, QSize
from PySide6.QtGui import QAction, QIcon, QColor, QPainter, QKeyEvent

from src.models.file_item import FileItem
from src.services.file_service import FileService


class FileTableModel(QAbstractTableModel):
    """ファイルテーブルモデル"""

    COLUMNS = ["名前", "サイズ", "種類", "更新日時", "タグ"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items: list[FileItem] = []

    def set_items(self, items: list[FileItem]):
        """アイテムを設定"""
        self.beginResetModel()
        self._items = items
        self.endResetModel()

    def get_item(self, index: QModelIndex) -> FileItem | None:
        """インデックスからアイテムを取得"""
        if index.isValid() and 0 <= index.row() < len(self._items):
            return self._items[index.row()]
        return None

    def rowCount(self, parent=QModelIndex()):
        return len(self._items)

    def columnCount(self, parent=QModelIndex()):
        return len(self.COLUMNS)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.COLUMNS[section]
        return None

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None

        item = self._items[index.row()]
        col = index.column()

        if role == Qt.ItemDataRole.DisplayRole:
            if col == 0:
                return item.name
            elif col == 1:
                return item.size_str
            elif col == 2:
                return "フォルダ" if item.is_dir else item.extension[1:].upper() if item.extension else "ファイル"
            elif col == 3:
                return item.modified.strftime("%Y/%m/%d %H:%M") if item.modified else ""
            elif col == 4:
                return ", ".join(item.tags) if item.tags else ""

        elif role == Qt.ItemDataRole.DecorationRole and col == 0:
            return self._get_icon(item)

        elif role == Qt.ItemDataRole.UserRole:
            return item

        return None

    def _get_icon(self, item: FileItem) -> QIcon:
        """アイテムのアイコンを取得"""
        style = self.parent().style() if self.parent() else None
        if style:
            if item.is_dir:
                return style.standardIcon(QStyle.StandardPixmap.SP_DirIcon)
            else:
                return style.standardIcon(QStyle.StandardPixmap.SP_FileIcon)
        return QIcon()


class FileView(QWidget):
    """ファイル表示ウィジェット"""

    path_changed = Signal(Path)
    file_opened = Signal(Path)
    selection_changed = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_path: Path | None = None
        self._history: list[Path] = []
        self._history_index = -1
        self._view_mode = "details"  # icons, list, details, tiles

        self._setup_ui()

    def _setup_ui(self):
        """UIを構築"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # テーブルビュー（デフォルト）
        self._model = FileTableModel(self)
        self._table_view = QTableView()
        self._table_view.setModel(self._model)
        self._table_view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table_view.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self._table_view.setAlternatingRowColors(True)
        self._table_view.setSortingEnabled(True)
        self._table_view.setShowGrid(False)
        self._table_view.verticalHeader().setVisible(False)
        self._table_view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        # ヘッダー設定
        header = self._table_view.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(1, 100)
        header.resizeSection(2, 80)
        header.resizeSection(3, 140)
        header.resizeSection(4, 150)

        # シグナル接続
        self._table_view.doubleClicked.connect(self._on_double_click)
        self._table_view.customContextMenuRequested.connect(self._show_context_menu)
        self._table_view.selectionModel().selectionChanged.connect(self._on_selection_changed)

        layout.addWidget(self._table_view)

    def set_path(self, path: Path, add_history: bool = True):
        """表示パスを設定"""
        if not path.exists():
            return

        if add_history and self._current_path:
            self._history = self._history[:self._history_index + 1]
            self._history.append(self._current_path)
            self._history_index = len(self._history) - 1

        self._current_path = path
        self._load_directory()
        self.path_changed.emit(path)

    def _load_directory(self):
        """ディレクトリを読み込む"""
        if not self._current_path:
            return

        items = FileService.list_directory(self._current_path)
        self._model.set_items(items)

    def refresh(self):
        """表示を更新"""
        self._load_directory()

    def go_back(self) -> bool:
        """戻る"""
        if self._history_index > 0:
            self._history_index -= 1
            self.set_path(self._history[self._history_index], add_history=False)
            return True
        return False

    def go_forward(self) -> bool:
        """進む"""
        if self._history_index < len(self._history) - 1:
            self._history_index += 1
            self.set_path(self._history[self._history_index], add_history=False)
            return True
        return False

    def go_up(self) -> bool:
        """上の階層へ"""
        if self._current_path and self._current_path.parent != self._current_path:
            self.set_path(self._current_path.parent)
            return True
        return False

    def get_current_path(self) -> Path | None:
        """現在のパスを取得"""
        return self._current_path

    def get_selected_items(self) -> list[FileItem]:
        """選択されたアイテムを取得"""
        items = []
        for index in self._table_view.selectionModel().selectedRows():
            item = self._model.get_item(index)
            if item:
                items.append(item)
        return items

    def _on_double_click(self, index: QModelIndex):
        """ダブルクリック"""
        item = self._model.get_item(index)
        if item:
            if item.is_dir:
                self.set_path(item.path)
            else:
                self.file_opened.emit(item.path)

    def _on_selection_changed(self):
        """選択変更"""
        items = self.get_selected_items()
        self.selection_changed.emit(items)

    def _show_context_menu(self, pos):
        """コンテキストメニューを表示"""
        menu = QMenu(self)
        selected = self.get_selected_items()

        # 開く
        open_action = QAction("開く", self)
        open_action.triggered.connect(self._open_selected)
        menu.addAction(open_action)

        menu.addSeparator()

        # 新規フォルダ
        new_folder_action = QAction("新規フォルダ", self)
        new_folder_action.triggered.connect(self._create_folder)
        menu.addAction(new_folder_action)

        if selected:
            menu.addSeparator()

            # コピー
            copy_action = QAction("コピー", self)
            copy_action.setShortcut("Ctrl+C")
            menu.addAction(copy_action)

            # 切り取り
            cut_action = QAction("切り取り", self)
            cut_action.setShortcut("Ctrl+X")
            menu.addAction(cut_action)

            menu.addSeparator()

            # 名前変更
            rename_action = QAction("名前を変更", self)
            rename_action.setShortcut("F2")
            rename_action.triggered.connect(self._rename_selected)
            menu.addAction(rename_action)

            # 削除
            delete_action = QAction("削除", self)
            delete_action.setShortcut("Delete")
            delete_action.triggered.connect(self._delete_selected)
            menu.addAction(delete_action)

            menu.addSeparator()

            # AIで分類
            ai_action = QAction("AIで分類・タグ付け", self)
            menu.addAction(ai_action)

        menu.exec(self._table_view.viewport().mapToGlobal(pos))

    def _open_selected(self):
        """選択アイテムを開く"""
        for item in self.get_selected_items():
            if item.is_dir:
                self.set_path(item.path)
            else:
                self.file_opened.emit(item.path)

    def _create_folder(self):
        """新規フォルダを作成"""
        if not self._current_path:
            return

        name, ok = QInputDialog.getText(self, "新規フォルダ", "フォルダ名:")
        if ok and name:
            result = FileService.create_folder(self._current_path, name)
            if result:
                self.refresh()
            else:
                QMessageBox.warning(self, "エラー", "フォルダを作成できませんでした")

    def _rename_selected(self):
        """選択アイテムの名前を変更"""
        items = self.get_selected_items()
        if len(items) != 1:
            return

        item = items[0]
        new_name, ok = QInputDialog.getText(self, "名前を変更", "新しい名前:", text=item.name)
        if ok and new_name and new_name != item.name:
            result = FileService.rename(item.path, new_name)
            if result:
                self.refresh()
            else:
                QMessageBox.warning(self, "エラー", "名前を変更できませんでした")

    def _delete_selected(self):
        """選択アイテムを削除"""
        items = self.get_selected_items()
        if not items:
            return

        names = "\n".join([item.name for item in items[:5]])
        if len(items) > 5:
            names += f"\n...他{len(items) - 5}件"

        reply = QMessageBox.question(
            self, "削除の確認",
            f"以下のアイテムをゴミ箱に移動しますか？\n\n{names}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            paths = [item.path for item in items]
            if FileService.delete(paths, to_trash=True):
                self.refresh()
            else:
                QMessageBox.warning(self, "エラー", "削除できませんでした")

    def keyPressEvent(self, event: QKeyEvent):
        """キーイベント"""
        if event.key() == Qt.Key.Key_Backspace:
            self.go_up()
        elif event.key() == Qt.Key.Key_F5:
            self.refresh()
        elif event.key() == Qt.Key.Key_Delete:
            self._delete_selected()
        elif event.key() == Qt.Key.Key_F2:
            self._rename_selected()
        else:
            super().keyPressEvent(event)
