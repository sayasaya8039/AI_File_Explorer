"""設定ダイアログ"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QLabel, QLineEdit, QComboBox, QCheckBox, QSpinBox,
    QPushButton, QGroupBox, QFormLayout, QMessageBox
)
from PySide6.QtCore import Qt

from src.models.settings import Settings


class SettingsDialog(QDialog):
    """設定ダイアログ"""

    def __init__(self, settings: Settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self._setup_ui()
        self._load_settings()

    def _setup_ui(self):
        """UIを構築"""
        self.setWindowTitle("設定")
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout(self)

        # タブウィジェット
        tabs = QTabWidget()
        layout.addWidget(tabs)

        # AI設定タブ
        ai_tab = self._create_ai_tab()
        tabs.addTab(ai_tab, "AI設定")

        # 表示設定タブ
        display_tab = self._create_display_tab()
        tabs.addTab(display_tab, "表示")

        # 検索設定タブ
        search_tab = self._create_search_tab()
        tabs.addTab(search_tab, "検索")

        # ボタン
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("キャンセル")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self._save_settings)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _create_ai_tab(self) -> QWidget:
        """AI設定タブを作成"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # プロバイダー選択
        provider_group = QGroupBox("AIプロバイダー")
        provider_layout = QFormLayout(provider_group)

        self.provider_combo = QComboBox()
        self.provider_combo.addItem("Anthropic (Claude)", "anthropic")
        self.provider_combo.addItem("OpenAI (GPT)", "openai")
        self.provider_combo.addItem("Google (Gemini)", "gemini")
        provider_layout.addRow("プロバイダー:", self.provider_combo)

        layout.addWidget(provider_group)

        # Anthropic設定
        anthropic_group = QGroupBox("Anthropic設定")
        anthropic_layout = QFormLayout(anthropic_group)

        self.anthropic_key = QLineEdit()
        self.anthropic_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.anthropic_key.setPlaceholderText("sk-ant-...")
        anthropic_layout.addRow("APIキー:", self.anthropic_key)

        layout.addWidget(anthropic_group)

        # OpenAI設定
        openai_group = QGroupBox("OpenAI設定")
        openai_layout = QFormLayout(openai_group)

        self.openai_key = QLineEdit()
        self.openai_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.openai_key.setPlaceholderText("sk-...")
        openai_layout.addRow("APIキー:", self.openai_key)

        layout.addWidget(openai_group)

        # Gemini設定
        gemini_group = QGroupBox("Google Gemini設定")
        gemini_layout = QFormLayout(gemini_group)

        self.gemini_key = QLineEdit()
        self.gemini_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.gemini_key.setPlaceholderText("AIza...")
        gemini_layout.addRow("APIキー:", self.gemini_key)

        layout.addWidget(gemini_group)

        # 注意書き
        note = QLabel(
            "※ APIキーはローカルに保存され、外部に送信されません。\n"
            "※ APIキーを設定しない場合、ルールベースの分類が使用されます。"
        )
        note.setStyleSheet("color: #64748B; font-size: 11px;")
        layout.addWidget(note)

        layout.addStretch()
        return widget

    def _create_display_tab(self) -> QWidget:
        """表示設定タブを作成"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # テーマ
        theme_group = QGroupBox("テーマ")
        theme_layout = QFormLayout(theme_group)

        self.theme_combo = QComboBox()
        self.theme_combo.addItem("ライト", "light")
        self.theme_combo.addItem("ダーク", "dark")
        theme_layout.addRow("テーマ:", self.theme_combo)

        layout.addWidget(theme_group)

        # ビュー設定
        view_group = QGroupBox("ビュー設定")
        view_layout = QFormLayout(view_group)

        self.icon_size = QSpinBox()
        self.icon_size.setRange(16, 128)
        self.icon_size.setSingleStep(8)
        view_layout.addRow("アイコンサイズ:", self.icon_size)

        self.show_hidden = QCheckBox("表示する")
        view_layout.addRow("隠しファイル:", self.show_hidden)

        layout.addWidget(view_group)

        layout.addStretch()
        return widget

    def _create_search_tab(self) -> QWidget:
        """検索設定タブを作成"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # 検索オプション
        search_group = QGroupBox("検索オプション")
        search_layout = QVBoxLayout(search_group)

        self.search_content = QCheckBox("ファイル内容も検索する")
        search_layout.addWidget(self.search_content)

        self.search_index = QCheckBox("検索インデックスを使用する（高速化）")
        search_layout.addWidget(self.search_index)

        layout.addWidget(search_group)

        # 自動機能
        auto_group = QGroupBox("自動機能")
        auto_layout = QVBoxLayout(auto_group)

        self.auto_tag = QCheckBox("新規ファイルに自動でタグ付けする")
        auto_layout.addWidget(self.auto_tag)

        self.desktop_cleanup = QCheckBox("デスクトップ整理提案を有効にする")
        auto_layout.addWidget(self.desktop_cleanup)

        layout.addWidget(auto_group)

        layout.addStretch()
        return widget

    def _load_settings(self):
        """設定を読み込む"""
        # AI設定
        index = self.provider_combo.findData(self.settings.ai_provider)
        if index >= 0:
            self.provider_combo.setCurrentIndex(index)
        self.anthropic_key.setText(self.settings.anthropic_api_key)
        self.openai_key.setText(self.settings.openai_api_key)
        self.gemini_key.setText(self.settings.gemini_api_key)

        # 表示設定
        index = self.theme_combo.findData(self.settings.theme)
        if index >= 0:
            self.theme_combo.setCurrentIndex(index)
        self.icon_size.setValue(self.settings.icon_size)
        self.show_hidden.setChecked(self.settings.show_hidden_files)

        # 検索設定
        self.search_content.setChecked(self.settings.search_content)
        self.search_index.setChecked(self.settings.search_index_enabled)
        self.auto_tag.setChecked(self.settings.auto_tag_enabled)
        self.desktop_cleanup.setChecked(self.settings.desktop_cleanup_enabled)

    def _save_settings(self):
        """設定を保存"""
        # AI設定
        self.settings.ai_provider = self.provider_combo.currentData()
        self.settings.anthropic_api_key = self.anthropic_key.text()
        self.settings.openai_api_key = self.openai_key.text()
        self.settings.gemini_api_key = self.gemini_key.text()

        # 表示設定
        self.settings.theme = self.theme_combo.currentData()
        self.settings.icon_size = self.icon_size.value()
        self.settings.show_hidden_files = self.show_hidden.isChecked()

        # 検索設定
        self.settings.search_content = self.search_content.isChecked()
        self.settings.search_index_enabled = self.search_index.isChecked()
        self.settings.auto_tag_enabled = self.auto_tag.isChecked()
        self.settings.desktop_cleanup_enabled = self.desktop_cleanup.isChecked()

        # 保存
        try:
            self.settings.save()
            self.accept()
        except Exception as e:
            QMessageBox.warning(self, "エラー", f"設定の保存に失敗しました:\n{e}")
