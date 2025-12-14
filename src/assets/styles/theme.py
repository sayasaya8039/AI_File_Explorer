"""テーマとスタイル定義"""

# カラーパレット（パステル水色系）
COLORS = {
    "light": {
        "background": "#F0F9FF",
        "background_sub": "#E0F2FE",
        "surface": "#FFFFFF",
        "text": "#0F172A",           # より濃い黒に変更
        "text_sub": "#475569",       # サブテキストも濃く
        "text_on_accent": "#0F172A", # アクセント上の文字
        "accent": "#7DD3FC",
        "accent_hover": "#38BDF8",
        "success": "#A7F3D0",
        "error": "#FECACA",
        "warning": "#FDE68A",
        "border": "#CBD5E1",
        "sidebar": "#E0F2FE",
        "tab_active": "#FFFFFF",
        "tab_inactive": "#F1F5F9",
    },
    "dark": {
        "background": "#0F172A",
        "background_sub": "#1E293B",
        "surface": "#1E293B",
        "text": "#F8FAFC",            # より明るい白に変更
        "text_sub": "#CBD5E1",        # サブテキストも明るく
        "text_on_accent": "#0F172A",  # アクセント上の文字
        "accent": "#38BDF8",
        "accent_hover": "#7DD3FC",
        "success": "#34D399",
        "error": "#F87171",
        "warning": "#FBBF24",
        "border": "#334155",
        "sidebar": "#1E293B",
        "tab_active": "#334155",
        "tab_inactive": "#1E293B",
    }
}


def get_stylesheet(theme: str = "light") -> str:
    """テーマに応じたQSSスタイルシートを返す"""
    c = COLORS.get(theme, COLORS["light"])

    return f"""
    /* メインウィンドウ */
    QMainWindow {{
        background-color: {c['background']};
    }}

    /* 汎用ウィジェット */
    QWidget {{
        background-color: transparent;
        color: {c['text']};
        font-family: "Segoe UI", "Yu Gothic UI", sans-serif;
        font-size: 13px;
    }}

    /* サイドバー */
    #sidebar {{
        background-color: {c['sidebar']};
        border-right: 1px solid {c['border']};
    }}

    /* タブバー */
    QTabWidget::pane {{
        border: none;
        background-color: {c['surface']};
    }}

    QTabBar::tab {{
        background-color: {c['tab_inactive']};
        color: {c['text_sub']};
        padding: 8px 16px;
        margin-right: 2px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        min-width: 120px;
    }}

    QTabBar::tab:selected {{
        background-color: {c['tab_active']};
        color: {c['text']};
    }}

    QTabBar::tab:hover:!selected {{
        background-color: {c['accent']};
    }}

    /* 検索バー */
    #searchBar {{
        background-color: {c['surface']};
        border: 2px solid {c['border']};
        border-radius: 20px;
        padding: 8px 16px;
        font-size: 14px;
    }}

    #searchBar:focus {{
        border-color: {c['accent']};
    }}

    /* ツリービュー・リストビュー */
    QTreeView, QListView, QTableView {{
        background-color: {c['surface']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 4px;
        outline: none;
    }}

    QTreeView::item, QListView::item, QTableView::item {{
        padding: 6px 8px;
        border-radius: 4px;
    }}

    QTreeView::item:hover, QListView::item:hover, QTableView::item:hover {{
        background-color: {c['background_sub']};
    }}

    QTreeView::item:selected, QListView::item:selected, QTableView::item:selected {{
        background-color: {c['accent']};
        color: {c['text_on_accent']};
    }}

    /* ヘッダー */
    QHeaderView::section {{
        background-color: {c['background_sub']};
        color: {c['text']};
        padding: 8px;
        border: none;
        border-right: 1px solid {c['border']};
        font-weight: bold;
    }}

    /* ボタン */
    QPushButton {{
        background-color: {c['accent']};
        color: {c['text_on_accent']};
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: bold;
    }}

    QPushButton:hover {{
        background-color: {c['accent_hover']};
    }}

    QPushButton:pressed {{
        background-color: {c['accent']};
    }}

    /* ツールボタン */
    QToolButton {{
        background-color: transparent;
        border: none;
        border-radius: 6px;
        padding: 6px;
    }}

    QToolButton:hover {{
        background-color: {c['background_sub']};
    }}

    /* スクロールバー */
    QScrollBar:vertical {{
        background-color: {c['background']};
        width: 12px;
        border-radius: 6px;
    }}

    QScrollBar::handle:vertical {{
        background-color: {c['border']};
        border-radius: 6px;
        min-height: 30px;
    }}

    QScrollBar::handle:vertical:hover {{
        background-color: {c['accent']};
    }}

    QScrollBar:horizontal {{
        background-color: {c['background']};
        height: 12px;
        border-radius: 6px;
    }}

    QScrollBar::handle:horizontal {{
        background-color: {c['border']};
        border-radius: 6px;
        min-width: 30px;
    }}

    QScrollBar::add-line, QScrollBar::sub-line {{
        height: 0px;
        width: 0px;
    }}

    /* メニュー */
    QMenu {{
        background-color: {c['surface']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 4px;
    }}

    QMenu::item {{
        padding: 8px 24px;
        border-radius: 4px;
    }}

    QMenu::item:selected {{
        background-color: {c['accent']};
        color: {c['text_on_accent']};
    }}

    /* ツールチップ */
    QToolTip {{
        background-color: {c['surface']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 6px;
    }}

    /* ステータスバー */
    QStatusBar {{
        background-color: {c['background_sub']};
        color: {c['text']};
    }}

    /* プログレスバー */
    QProgressBar {{
        background-color: {c['background_sub']};
        border-radius: 6px;
        text-align: center;
    }}

    QProgressBar::chunk {{
        background-color: {c['accent']};
        border-radius: 6px;
    }}

    /* 入力フィールド */
    QLineEdit, QTextEdit, QPlainTextEdit {{
        background-color: {c['surface']};
        border: 2px solid {c['border']};
        border-radius: 8px;
        padding: 8px;
    }}

    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
        border-color: {c['accent']};
    }}

    /* コンボボックス */
    QComboBox {{
        background-color: {c['surface']};
        border: 2px solid {c['border']};
        border-radius: 8px;
        padding: 8px;
    }}

    QComboBox:hover {{
        border-color: {c['accent']};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 30px;
    }}

    /* チェックボックス */
    QCheckBox {{
        spacing: 8px;
    }}

    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border-radius: 4px;
        border: 2px solid {c['border']};
        background-color: {c['surface']};
    }}

    QCheckBox::indicator:checked {{
        background-color: {c['accent']};
        border-color: {c['accent']};
    }}

    /* タグラベル */
    #tagLabel {{
        background-color: {c['accent']};
        color: {c['text_on_accent']};
        border-radius: 12px;
        padding: 4px 12px;
        font-size: 11px;
        font-weight: bold;
    }}

    /* AIパネル */
    #aiPanel {{
        background-color: {c['surface']};
        border: 1px solid {c['border']};
        border-radius: 12px;
        padding: 12px;
    }}

    /* メッセージボックス */
    QMessageBox {{
        background-color: {c['surface']};
    }}

    QMessageBox QLabel {{
        color: {c['text']};
        font-size: 14px;
    }}

    /* 入力ダイアログ */
    QInputDialog {{
        background-color: {c['surface']};
    }}

    QInputDialog QLabel {{
        color: {c['text']};
    }}

    QInputDialog QLineEdit {{
        color: {c['text']};
        background-color: {c['background']};
    }}

    /* ダイアログ全般 */
    QDialog {{
        background-color: {c['surface']};
        color: {c['text']};
    }}

    QDialog QLabel {{
        color: {c['text']};
    }}
    """
