"""メインウィンドウ"""
import os
import subprocess
from pathlib import Path
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QStatusBar, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut, QAction, QIcon

from src.models.settings import Settings
from src.assets.styles.theme import get_stylesheet
from src.components.sidebar import Sidebar
from src.components.tab_manager import TabManager
from src.components.file_view import FileView
from src.components.toolbar import Toolbar
from src.components.search_bar import SearchBar
from src.components.ai_panel import AIPanel
from src.components.settings_dialog import SettingsDialog
from src.services.search_service import SearchService


class MainWindow(QMainWindow):
    """AI File Explorerメインウィンドウ"""

    def __init__(self):
        super().__init__()
        self.settings = Settings.load()
        self.search_service = SearchService()

        self._setup_ui()
        self._setup_shortcuts()
        self._apply_theme()

        # 初期ディレクトリを開く
        self._open_initial_directory()

        # データベースから既存タグを読み込んでサイドバーに追加
        self._load_existing_tags()

    def _load_existing_tags(self):
        """データベースから既存タグを読み込む"""
        existing_tags = self.search_service.get_all_tags()
        self.sidebar.add_tags(existing_tags)

    def _setup_ui(self):
        """UIを構築"""
        self.setWindowTitle("AI File Explorer")
        self.setMinimumSize(1000, 700)

        # ウィンドウアイコンを設定
        import sys
        if getattr(sys, 'frozen', False):
            # PyInstallerでビルドされた場合
            icon_path = Path(sys._MEIPASS) / "icon.ico"
        else:
            # 開発環境
            icon_path = Path(__file__).parent.parent.parent / "icon.ico"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.resize(
            self.settings.window_width,
            self.settings.window_height
        )

        # 中央ウィジェット
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ツールバー
        self.toolbar = Toolbar()
        self.toolbar.back_clicked.connect(self._go_back)
        self.toolbar.forward_clicked.connect(self._go_forward)
        self.toolbar.up_clicked.connect(self._go_up)
        self.toolbar.refresh_clicked.connect(self._refresh)
        self.toolbar.path_entered.connect(self._navigate_to)
        self.toolbar.settings_clicked.connect(self._show_settings)

        # 新しいツールバーシグナルを接続
        self.toolbar.new_folder_clicked.connect(self._new_folder)
        self.toolbar.new_file_clicked.connect(self._new_file)
        self.toolbar.cut_clicked.connect(self._cut)
        self.toolbar.copy_clicked.connect(self._copy)
        self.toolbar.paste_clicked.connect(self._paste)
        self.toolbar.rename_clicked.connect(self._rename)
        self.toolbar.delete_clicked.connect(self._delete)
        self.toolbar.sort_requested.connect(self._sort)
        self.toolbar.view_mode_changed.connect(self._change_view_mode)

        # 初期ボタン状態を設定
        self.toolbar.set_selection_state(False)
        self.toolbar.set_paste_enabled(False)

        main_layout.addWidget(self.toolbar)

        # 検索バー
        search_container = QWidget()
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(8, 4, 8, 4)

        self.search_bar = SearchBar()
        self.search_bar.search_requested.connect(self._search)
        self.search_bar.search_cleared.connect(self._clear_search)
        search_layout.addWidget(self.search_bar)

        main_layout.addWidget(search_container)

        # メインコンテンツ（スプリッター）
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # サイドバー
        self.sidebar = Sidebar()
        self.sidebar.path_selected.connect(self._navigate_to)
        self.sidebar.tag_selected.connect(self._search_by_tag)
        self.sidebar.cleanup_btn.clicked.connect(self._show_cleanup_dialog)
        splitter.addWidget(self.sidebar)

        # 中央エリア（タブ＋ファイルビュー）
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)

        self.tab_manager = TabManager()
        self.tab_manager.currentChanged.connect(self._on_tab_changed)
        self.tab_manager.new_tab_requested.connect(self._new_tab)
        center_layout.addWidget(self.tab_manager)

        splitter.addWidget(center_widget)

        # AIパネル
        self.ai_panel = AIPanel(self.settings)
        self.ai_panel.ai_info_applied.connect(self._on_ai_info_applied)
        self.ai_panel.all_tags_applied.connect(self._refresh)
        self.ai_panel.cleanup_requested.connect(self._on_cleanup_requested)
        splitter.addWidget(self.ai_panel)

        # スプリッターのサイズ設定
        splitter.setSizes([self.settings.sidebar_width, 700, 280])

        main_layout.addWidget(splitter, stretch=1)

        # ステータスバー
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("準備完了")

    def _setup_shortcuts(self):
        """キーボードショートカットを設定"""
        # 検索フォーカス
        QShortcut(QKeySequence("Ctrl+F"), self, self.search_bar.focus)

        # 新規タブ
        QShortcut(QKeySequence("Ctrl+T"), self, self._new_tab)

        # タブを閉じる
        QShortcut(QKeySequence("Ctrl+W"), self, self._close_current_tab)

        # 更新
        QShortcut(QKeySequence("F5"), self, self._refresh)

        # 戻る・進む
        QShortcut(QKeySequence("Alt+Left"), self, self._go_back)
        QShortcut(QKeySequence("Alt+Right"), self, self._go_forward)
        QShortcut(QKeySequence("Alt+Up"), self, self._go_up)

        # 設定
        QShortcut(QKeySequence("Ctrl+,"), self, self._show_settings)

        # ファイル操作
        QShortcut(QKeySequence("Ctrl+C"), self, self._copy)
        QShortcut(QKeySequence("Ctrl+X"), self, self._cut)
        QShortcut(QKeySequence("Ctrl+V"), self, self._paste)
        QShortcut(QKeySequence("Delete"), self, self._delete)
        QShortcut(QKeySequence("F2"), self, self._rename)

    def _apply_theme(self):
        """テーマを適用"""
        stylesheet = get_stylesheet(self.settings.theme)
        self.setStyleSheet(stylesheet)

    def _open_initial_directory(self):
        """初期ディレクトリを開く"""
        # デスクトップから開始
        initial_path = Path.home() / "Desktop"
        if not initial_path.exists():
            initial_path = Path.home()

        self._create_tab(initial_path)

    def _create_tab(self, path: Path) -> FileView:
        """新しいタブを作成"""
        file_view = FileView()
        file_view.path_changed.connect(self._on_path_changed)
        file_view.file_opened.connect(self._open_file)
        file_view.selection_changed.connect(self._on_selection_changed)
        file_view.clipboard_changed.connect(self._on_clipboard_changed)
        file_view.set_path(path)

        self.tab_manager.add_tab(file_view, path)
        return file_view

    def _get_current_file_view(self) -> FileView | None:
        """現在のファイルビューを取得"""
        widget = self.tab_manager.currentWidget()
        if isinstance(widget, FileView):
            return widget
        return None

    def _navigate_to(self, path: Path):
        """指定パスに移動"""
        view = self._get_current_file_view()
        if view:
            view.set_path(path)

    def _on_path_changed(self, path: Path):
        """パスが変更された"""
        self.toolbar.set_path(path)

        # タブタイトルを更新
        index = self.tab_manager.currentIndex()
        self.tab_manager.update_tab_path(index, path)

        # ステータスバー更新
        view = self._get_current_file_view()
        if view:
            items = view._table_model._items
            dirs = sum(1 for i in items if i.is_dir)
            files = len(items) - dirs
            self.status_bar.showMessage(f"{dirs}個のフォルダ、{files}個のファイル")

            # AI情報を読み込んでFileItemに反映
            self._load_ai_info_for_items(items)

    def _load_ai_info_for_items(self, items: list):
        """FileItemにAI情報を読み込む"""
        if not items:
            return

        paths = [item.path for item in items]
        ai_info = self.search_service.get_ai_info_for_paths(paths)

        for item in items:
            if item.path in ai_info:
                info = ai_info[item.path]
                item.tags = info.get("tags", [])
                item.ai_category = info.get("category", "")
                item.ai_summary = info.get("summary", "")

    def _on_tab_changed(self, index: int):
        """タブが切り替わった"""
        view = self._get_current_file_view()
        if view and view.get_current_path():
            self.toolbar.set_path(view.get_current_path())

    def _on_selection_changed(self, items: list):
        """選択が変更された"""
        # AIパネルに全ての選択アイテムを渡す（複数ファイル対応）
        self.ai_panel.set_files(items)

        # ツールバーボタンの状態を更新
        has_selection = len(items) > 0
        single_selection = len(items) == 1
        self.toolbar.set_selection_state(has_selection, single_selection)

        # ステータスバー更新
        if items:
            total_size = sum(i.size for i in items if not i.is_dir)
            self.status_bar.showMessage(f"{len(items)}個選択中（{self._format_size(total_size)}）")

    def _on_clipboard_changed(self, has_data: bool):
        """クリップボードの状態が変更された"""
        self.toolbar.set_paste_enabled(has_data)

    def _format_size(self, size: int) -> str:
        """サイズをフォーマット"""
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def _go_back(self):
        """戻る"""
        view = self._get_current_file_view()
        if view:
            view.go_back()

    def _go_forward(self):
        """進む"""
        view = self._get_current_file_view()
        if view:
            view.go_forward()

    def _go_up(self):
        """上の階層へ"""
        view = self._get_current_file_view()
        if view:
            view.go_up()

    def _refresh(self):
        """更新"""
        view = self._get_current_file_view()
        if view:
            view.refresh()

    def _new_tab(self):
        """新しいタブを開く"""
        current_view = self._get_current_file_view()
        if current_view and current_view.get_current_path():
            path = current_view.get_current_path()
        else:
            path = Path.home()
        self._create_tab(path)

    def _close_current_tab(self):
        """現在のタブを閉じる"""
        if self.tab_manager.count() > 1:
            index = self.tab_manager.currentIndex()
            self.tab_manager.tabCloseRequested.emit(index)

    # ファイル操作
    def _new_folder(self):
        """新規フォルダを作成"""
        view = self._get_current_file_view()
        if view:
            view.create_folder()

    def _new_file(self):
        """新規ファイルを作成"""
        view = self._get_current_file_view()
        if view:
            view.create_file()

    def _cut(self):
        """切り取り"""
        view = self._get_current_file_view()
        if view:
            view.cut_selected()
            self.toolbar.set_paste_enabled(True)
            self.status_bar.showMessage("切り取りしました")

    def _copy(self):
        """コピー"""
        view = self._get_current_file_view()
        if view:
            view.copy_selected()
            self.toolbar.set_paste_enabled(True)
            self.status_bar.showMessage("コピーしました")

    def _paste(self):
        """貼り付け"""
        view = self._get_current_file_view()
        if view:
            view.paste()
            self.status_bar.showMessage("貼り付けしました")

    def _rename(self):
        """名前を変更"""
        view = self._get_current_file_view()
        if view:
            view.rename_selected()

    def _delete(self):
        """削除"""
        view = self._get_current_file_view()
        if view:
            view.delete_selected()

    def _sort(self, column: str, ascending: bool):
        """ソート"""
        view = self._get_current_file_view()
        if view:
            view.sort_by(column, ascending)
            order = "昇順" if ascending else "降順"
            self.status_bar.showMessage(f"{column}で{order}にソートしました")

    def _change_view_mode(self, mode: str):
        """表示モードを変更"""
        view = self._get_current_file_view()
        if view:
            view.set_view_mode(mode)
            mode_names = {
                "icons": "アイコン",
                "list": "リスト",
                "details": "詳細",
                "tiles": "タイル"
            }
            self.status_bar.showMessage(f"表示モード: {mode_names.get(mode, mode)}")

    def _search(self, query: str):
        """検索を実行"""
        view = self._get_current_file_view()
        if not view or not view.get_current_path():
            return

        self.status_bar.showMessage(f"「{query}」を検索中...")

        # クイックサーチ
        results = self.search_service.quick_search(
            query,
            view.get_current_path()
        )

        if results:
            view._model.set_items(results)
            self.status_bar.showMessage(f"{len(results)}件見つかりました")
        else:
            self.status_bar.showMessage("見つかりませんでした")

    def _clear_search(self):
        """検索をクリア"""
        view = self._get_current_file_view()
        if view:
            view.refresh()

    def _search_by_tag(self, tag: str):
        """タグでファイルを検索"""
        view = self._get_current_file_view()
        if not view:
            return

        self.status_bar.showMessage(f"タグ「{tag}」を検索中...")

        results = self.search_service.search_by_tag(tag)

        # 結果をセット（0件でも空リストをセット）
        view._table_model.set_items(results)
        view._list_model.set_items(results)
        self.toolbar.set_path(Path(f"タグ検索: {tag}"))

        if results:
            self.status_bar.showMessage(f"タグ「{tag}」: {len(results)}件見つかりました")
        else:
            self.status_bar.showMessage(f"タグ「{tag}」に一致するファイルがありません")

    def _open_file(self, path: Path):
        """ファイルを開く"""
        try:
            os.startfile(str(path))
        except Exception as e:
            QMessageBox.warning(self, "エラー", f"ファイルを開けませんでした:\n{e}")

    def _show_settings(self):
        """設定ダイアログを表示"""
        dialog = SettingsDialog(self.settings, self)
        if dialog.exec():
            self._apply_theme()

    def _show_cleanup_dialog(self):
        """デスクトップ整理ダイアログを表示"""
        self.ai_panel._show_cleanup_suggestions()

    def _on_ai_info_applied(self, path: Path, category: str, summary: str, tags: list):
        """AI分析情報が適用された"""
        self.search_service.update_ai_info(path, category, summary, tags)
        self.status_bar.showMessage(f"AI情報を適用しました: {category} - {', '.join(tags)}")

        # サイドバーにタグを追加
        self.sidebar.add_tags(tags)

    def _on_cleanup_requested(self, suggestions: list):
        """整理が要求された"""
        if not suggestions:
            return

        msg = "以下の整理を実行しますか？\n\n"
        for s in suggestions[:3]:
            msg += f"• {s['suggestion']} ({len(s['files'])}件)\n"

        reply = QMessageBox.question(
            self, "デスクトップ整理",
            msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self._execute_cleanup(suggestions)

    def _execute_cleanup(self, suggestions: list):
        """整理を実行"""
        desktop = Path.home() / "Desktop"

        for s in suggestions:
            folder_name = s["target_folder"]
            folder_path = desktop / folder_name

            try:
                folder_path.mkdir(exist_ok=True)

                for file_name in s["files"]:
                    src = desktop / file_name
                    if src.exists():
                        dst = folder_path / file_name
                        src.rename(dst)

            except Exception as e:
                QMessageBox.warning(
                    self, "エラー",
                    f"整理中にエラーが発生しました:\n{e}"
                )
                return

        self._refresh()
        self.status_bar.showMessage("デスクトップを整理しました")

    def closeEvent(self, event):
        """ウィンドウを閉じる"""
        # ウィンドウサイズを保存
        self.settings.window_width = self.width()
        self.settings.window_height = self.height()
        self.settings.save()
        event.accept()
