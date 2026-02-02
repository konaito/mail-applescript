# mail-applescript

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

macOSのメールアプリ（Mail.app）をAppleScriptとosascriptで自動操作するためのClaude Codeスキルです。

## 特徴

- 🎯 **Mail.app完全対応**: Gmail、Outlook、iCloud、IMAPなど、Mail.appに登録済みのすべてのアカウントで動作
- ⚙️ **アカウント管理**: アカウント一覧表示、デフォルトアカウント設定、あいまい検索
- 📧 **メール操作**: 未読取得、メール送信、検索、ファイル保存
- 🔧 **設定不要**: 追加の認証やアプリパスワードが不要
- ✅ **テスト完備**: ユニットテスト、統合テスト付き

## インストール

Claude Codeにこのスキルをインストールしてください。

## 使い方

### クイックスタート

```bash
# アカウント一覧を表示
python3 scripts/list_accounts.py

# デフォルトアカウントを設定
python3 scripts/get_default_account.py --set "Gmail"

# 未読メールを取得
python3 scripts/get_unread.py --limit 10

# メールを送信
python3 scripts/send_mail.py "to@example.com" "件名" "本文"

# メールを検索
python3 scripts/search_emails.py "キーワード" --field subject

# 過去30日間のメールを取得
python3 scripts/get_emails_by_date.py --days 30 --limit 50
```

## スクリプト一覧

| スクリプト | 説明 |
|----------|------|
| `list_accounts.py` | アカウント一覧表示・検索 |
| `get_default_account.py` | デフォルトアカウント管理 |
| `get_unread.py` | 未読メール取得 |
| `send_mail.py` | メール送信 |
| `search_emails.py` | メール検索 |
| `save_email.py` | メールをテキストファイルに保存 |
| `get_emails_by_date.py` | 日付範囲を指定してメール取得 |

## オプション

すべてのスクリプトで以下のオプションが使用可能:

- `--account`: アカウント名を指定（デフォルトアカウントが設定されている場合は省略可能）
- `--auto-find`: アカウント名のあいまい検索（部分一致）

## テスト

```bash
# ユニットテスト
python3 scripts/test_helpers.py

# 統合テスト（Mail.appが必要）
python3 scripts/integration_test.py

# クイックテスト
./scripts/test.sh
```

## 例

### Gmailの未読メールを取得

```bash
python3 scripts/get_unread.py --account "Gmail" --limit 20
```

### Outlookからメール送信

```bash
python3 scripts/send_mail.py \
  "recipient@example.com" \
  "報告書" \
  "添付の報告書をご確認ください" \
  --account "Outlook" \
  --attach "/path/to/report.pdf"
```

### 特定の差出人からメールを検索

```bash
python3 scripts/search_emails.py "boss@company.com" --field sender
```

### 過去1週間のメールをすべて保存

```bash
python3 scripts/save_email.py ~/Documents/emails --days 7
```

## 動作環境

- macOS
- Mail.appがインストールされ、設定済みであること
- Python 3.6+

## ライセンス

MIT License

## 作者

Kota Naito

## 関連プロジェクト

- [mail-applescript](https://github.com/) - Claude Codeスキル
