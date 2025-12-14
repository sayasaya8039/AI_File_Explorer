"""ファイルビューコンポーネント"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QListView,
    QTreeView, QHeaderView, QAbstractItemView, QMenu, QMessageBox,
    QInputDialog, QStyledItemDelegate, QStyle, QApplication, QToolTip, QLabel
)
from PySide6.QtCore import Signal, Qt, QModelIndex, QAbstractTableModel, QSize, QMimeData, QUrl, QPoint, QEvent
from PySide6.QtGui import QAction, QIcon, QColor, QPainter, QKeyEvent, QClipboard, QPixmap, QImage

from src.models.file_item import FileItem
from src.services.file_service import FileService


# 画像ファイル拡張子
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.ico', '.tiff', '.tif'}


class ImagePreviewWidget(QLabel):
    """画像プレビュー用ウィジェット"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet("""
            QLabel {
                background-color: #1E293B;
                border: 2px solid #7DD3FC;
                border-radius: 8px;
                padding: 8px;
            }
        """)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._max_size = 250

    def show_image(self, path: Path, pos: QPoint):
        """画像を表示"""
        try:
            pixmap = QPixmap(str(path))
            if pixmap.isNull():
                return False

            # 最大サイズに収める
            if pixmap.width() > self._max_size or pixmap.height() > self._max_size:
                pixmap = pixmap.scaled(
                    self._max_size, self._max_size,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )

            self.setPixmap(pixmap)
            self.adjustSize()

            # 画面内に収まるように位置調整
            screen = QApplication.primaryScreen().availableGeometry()
            x = pos.x() + 20
            y = pos.y() + 20

            if x + self.width() > screen.right():
                x = pos.x() - self.width() - 10
            if y + self.height() > screen.bottom():
                y = pos.y() - self.height() - 10

            self.move(x, y)
            self.show()
            return True
        except Exception:
            return False


class FileTableModel(QAbstractTableModel):
    """ファイルテーブルモデル"""

    COLUMNS = ["名前", "サイズ", "種類", "更新日時", "タグ"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items: list[FileItem] = []
        self._sort_column = 0
        self._sort_ascending = True

    def set_items(self, items: list[FileItem]):
        """アイテムを設定"""
        self.beginResetModel()
        self._items = items
        self._apply_sort()
        self.endResetModel()

    def get_item(self, index: QModelIndex) -> FileItem | None:
        """インデックスからアイテムを取得"""
        if index.isValid() and 0 <= index.row() < len(self._items):
            return self._items[index.row()]
        return None

    def sort_items(self, column: str, ascending: bool):
        """アイテムをソート"""
        self._sort_column = column
        self._sort_ascending = ascending
        self.beginResetModel()
        self._apply_sort()
        self.endResetModel()

    def _apply_sort(self):
        """ソートを適用"""
        if self._sort_column == "name" or self._sort_column == 0:
            self._items.sort(
                key=lambda x: (not x.is_dir, x.name.lower()),
                reverse=not self._sort_ascending
            )
        elif self._sort_column == "size" or self._sort_column == 1:
            self._items.sort(
                key=lambda x: (not x.is_dir, x.size),
                reverse=not self._sort_ascending
            )
        elif self._sort_column == "type" or self._sort_column == 2:
            self._items.sort(
                key=lambda x: (not x.is_dir, x.extension.lower() if x.extension else ""),
                reverse=not self._sort_ascending
            )
        elif self._sort_column == "date" or self._sort_column == 3:
            self._items.sort(
                key=lambda x: (not x.is_dir, x.modified if x.modified else ""),
                reverse=not self._sort_ascending
            )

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
    clipboard_changed = Signal(bool)  # クリップボードにデータがあるか

    # クリップボード（クラス変数で共有）
    _clipboard_paths: list[Path] = []
    _clipboard_cut: bool = False

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_path: Path | None = None
        self._history: list[Path] = []
        self._history_index = -1
        self._view_mode = "details"  # icons, list, details, tiles

        # 画像プレビュー
        self._preview_widget = ImagePreviewWidget()
        self._last_hover_index = None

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

        # マウストラッキングを有効化（ホバー検出用）
        self._table_view.setMouseTracking(True)
        self._table_view.viewport().installEventFilter(self)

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

    def eventFilter(self, obj, event):
        """イベントフィルター（画像プレビュー用）"""
        if obj == self._table_view.viewport():
            if event.type() == QEvent.Type.MouseMove:
                pos = event.pos()
                index = self._table_view.indexAt(pos)

                if index.isValid():
                    item = self._model.get_item(index)
                    if item and not item.is_dir:
                        ext = item.extension.lower() if item.extension else ""
                        if ext in IMAGE_EXTENSIONS:
                            if self._last_hover_index != index.row():
                                self._last_hover_index = index.row()
                                global_pos = self._table_view.viewport().mapToGlobal(pos)
                                self._preview_widget.show_image(item.path, global_pos)
                            return False

                # 画像以外の場合はプレビューを隠す
                self._preview_widget.hide()
                self._last_hover_index = None

            elif event.type() == QEvent.Type.Leave:
                self._preview_widget.hide()
                self._last_hover_index = None

        return super().eventFilter(obj, event)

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

    def sort_by(self, column: str, ascending: bool):
        """指定カラムでソート"""
        self._model.sort_items(column, ascending)

    # クリップボード操作
    def copy_selected(self):
        """選択アイテムをコピー"""
        items = self.get_selected_items()
        if items:
            FileView._clipboard_paths = [item.path for item in items]
            FileView._clipboard_cut = False
            self.clipboard_changed.emit(True)

    def cut_selected(self):
        """選択アイテムを切り取り"""
        items = self.get_selected_items()
        if items:
            FileView._clipboard_paths = [item.path for item in items]
            FileView._clipboard_cut = True
            self.clipboard_changed.emit(True)

    def paste(self):
        """貼り付け"""
        if not FileView._clipboard_paths or not self._current_path:
            return

        success = False
        if FileView._clipboard_cut:
            success = FileService.move(FileView._clipboard_paths, self._current_path)
            if success:
                FileView._clipboard_paths = []
                FileView._clipboard_cut = False
                self.clipboard_changed.emit(False)
        else:
            success = FileService.copy(FileView._clipboard_paths, self._current_path)

        if success:
            self.refresh()
        else:
            QMessageBox.warning(self, "エラー", "ファイルの操作に失敗しました")

    def has_clipboard_data(self) -> bool:
        """クリップボードにデータがあるか"""
        return len(FileView._clipboard_paths) > 0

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
        new_folder_action.triggered.connect(self.create_folder)
        menu.addAction(new_folder_action)

        # 新規ファイル
        new_file_action = QAction("新規ファイル", self)
        new_file_action.triggered.connect(self.create_file)
        menu.addAction(new_file_action)

        if selected:
            menu.addSeparator()

            # コピー
            copy_action = QAction("コピー", self)
            copy_action.setShortcut("Ctrl+C")
            copy_action.triggered.connect(self.copy_selected)
            menu.addAction(copy_action)

            # 切り取り
            cut_action = QAction("切り取り", self)
            cut_action.setShortcut("Ctrl+X")
            cut_action.triggered.connect(self.cut_selected)
            menu.addAction(cut_action)

        # 貼り付け
        if FileView._clipboard_paths:
            paste_action = QAction("貼り付け", self)
            paste_action.setShortcut("Ctrl+V")
            paste_action.triggered.connect(self.paste)
            menu.addAction(paste_action)

        if selected:
            menu.addSeparator()

            # 名前変更
            rename_action = QAction("名前を変更", self)
            rename_action.setShortcut("F2")
            rename_action.triggered.connect(self.rename_selected)
            menu.addAction(rename_action)

            # 削除
            delete_action = QAction("削除", self)
            delete_action.setShortcut("Delete")
            delete_action.triggered.connect(self.delete_selected)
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

    def create_folder(self):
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

    def create_file(self):
        """新規ファイルを作成"""
        if not self._current_path:
            return

        name, ok = QInputDialog.getText(self, "新規ファイル", "ファイル名:")
        if ok and name:
            new_path = self._current_path / name
            try:
                new_path.touch()
                self.refresh()
            except Exception:
                QMessageBox.warning(self, "エラー", "ファイルを作成できませんでした")

    def rename_selected(self):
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

    def delete_selected(self):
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
            self.delete_selected()
        elif event.key() == Qt.Key.Key_F2:
            self.rename_selected()
        elif event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            if event.key() == Qt.Key.Key_C:
                self.copy_selected()
            elif event.key() == Qt.Key.Key_X:
                self.cut_selected()
            elif event.key() == Qt.Key.Key_V:
                self.paste()
            else:
                super().keyPressEvent(event)
        else:
            super().keyPressEvent(event)
