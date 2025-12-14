# AI File Explorer

AIを活用したWindowsファイルエクスプローラーアプリケーション。

## 機能

- **タブ管理**: 複数のフォルダを同時に開ける
- **超速検索**: リアルタイム検索とインデックス検索
- **AI分類**: ファイルを自動でカテゴリ分け
- **自動タグ付け**: AIがファイルに適切なタグを提案
- **デスクトップ整理**: 散らかったデスクトップの整理提案
- **カスタムビュー**: アイコン/リスト/詳細表示の切り替え
- **ダーク/ライトモード**: パステル水色系のかわいいデザイン

## スクリーンショット

（起動後の画面をご確認ください）

## インストール

### EXEから起動

1. `AI_File_Explorer/AI_File_Explorer.exe` をダブルクリック

### 開発環境から起動

```bash
# 仮想環境を作成
python -m venv venv

# 仮想環境を有効化
venv\Scripts\activate

# 依存関係をインストール
pip install -r requirements.txt

# 実行
python run.py
```

## 設定

### AIプロバイダー

設定画面（⚙ボタン）から以下を設定できます：

- **Anthropic (Claude)**: Claude APIキーを設定
- **OpenAI (GPT)**: OpenAI APIキーを設定

APIキーを設定しない場合は、ルールベースの分類が使用されます。

### テーマ

- ライトモード（デフォルト）
- ダークモード

## キーボードショートカット

| ショートカット | 機能 |
|--------------|------|
| Ctrl+F | 検索にフォーカス |
| Ctrl+T | 新しいタブ |
| Ctrl+W | タブを閉じる |
| F5 | 更新 |
| Alt+← | 戻る |
| Alt+→ | 進む |
| Alt+↑ | 上の階層へ |
| F2 | 名前を変更 |
| Delete | 削除（ゴミ箱へ） |

## 技術スタック

- **Python 3.10+**
- **PySide6** - GUI フレームワーク
- **SQLite** - 検索インデックス
- **Anthropic/OpenAI API** - AI分類

## ライセンス

MIT License

## 作者

AI File Explorer Team
