"""AI File Explorer - エントリーポイント"""
import sys
from pathlib import Path

# srcディレクトリをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from src.main_window import MainWindow


def main():
    """アプリケーションを起動"""
    # High DPI対応
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)

    # アプリケーション情報
    app.setApplicationName("AI File Explorer")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("AI File Explorer")

    # フォント設定
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # メインウィンドウを表示
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
