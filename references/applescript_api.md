# Mail.app AppleScript API Reference

Mail.appのAppleScript APIの主要なクラス、プロパティ、メソッドについてのリファレンスです。

## Account (アカウント)

### プロパティ
- `name` : アカウント名
- `email addresses` : メールアドレスのリスト
- `full name` : フルネーム

### 使用例
```applescript
tell application "Mail"
    get the name of every account
    set outlookAccount to account "Outlook"
end tell
```

## Mailbox (メールボックス)

### プロパティ
- `name` : メールボックス名（例: "INBOX", "Sent", "Drafts"）
- `account` : 所属するアカウント

### 使用例
```applescript
tell application "Mail"
    set inbox to mailbox "INBOX" of account "Outlook"
    set messages to messages of inbox
end tell
```

## Message (メッセージ)

### プロパティ

#### 基本情報
- `subject` : 件名（テキスト）
- `sender` : 差出人（テキスト）
- `recipient` : 宛先（テキスト）
- `cc recipients` : CC宛先（リスト）
- `bcc recipients` : BCC宛先（リスト）
- `content` : 本文（テキスト）
- `source` : ソース（テキスト、生のメールデータ）

#### 状態
- `read status` : 既読状態（真偽値）
- `flagged status` : フラグ状態（真偽値）
- `junk status` : 迷惑メール状態（真偽値）

#### 日時
- `date sent` : 送信日時（日付）
- `date received` : 受信日時（日付）

#### ID
- `id` : メッセージID（整数）
- `message id` : メッセージIDヘッダー（テキスト）

#### 添付ファイル
- `mail attachments` : 添付ファイルのリスト

### 使用例
```applescript
tell application "Mail"
    set msg to item 1 of (get selection)

    -- 基本情報
    set msgSubject to subject of msg
    set msgSender to sender of msg
    set msgContent to content of msg

    -- 状態
    set isRead to read status of msg
    set isFlagged to flagged status of msg

    -- 既読にする
    set read status of msg to true

    -- フラグを付ける
    set flagged status of msg to true
end tell
```

## Outgoing Message (送信メッセージ)

### 作成
```applescript
tell application "Mail"
    set newMessage to make new outgoing message with properties {subject:"件名", content:"本文", visible:true}
end tell
```

### 宛先の追加
```applescript
tell newMessage
    -- To
    make new to recipient at end of to recipients with properties {address:"to@example.com"}

    -- CC
    make new cc recipient at end of cc recipients with properties {address:"cc@example.com"}

    -- BCC
    make new bcc recipient at end of bcc recipients with properties {address:"bcc@example.com"}
end tell
```

### 添付ファイルの追加
```applescript
tell content of newMessage
    make new attachment with properties {file name:"/path/to/file.pdf"} at after the last paragraph
end tell
```

### 送信
```applescript
tell newMessage
    send
end tell
```

### アカウントを指定して送信
```applescript
tell application "Mail"
    set newMessage to make new outgoing message with properties {subject:"件名", content:"本文"}
    tell newMessage
        make new to recipient at end of to recipients with properties {address:"to@example.com"}
        set sender to account "Outlook"
        send
    end tell
end tell
```

## Attachment (添付ファイル)

### プロパティ
- `name` : ファイル名
- `file` : ファイルパス

### 保存
```applescript
tell application "Mail"
    set msg to item 1 of (get selection)
    repeat with att in mail attachments of msg
        set savePath to "/path/to/save/" & (name of att)
        save att in savePath
    end repeat
end tell
```

## Selection (選択中のメッセージ)

```applescript
tell application "Mail"
    set selectedMessages to selection
    repeat with msg in selectedMessages
        -- 処理
    end repeat
end tell
```

## フィルタークエリ

### 基本的なフィルター
```applescript
-- 未読
messages whose read status is false

-- 件名に含む
messages whose subject contains "keyword"

-- 差出人に含む
messages whose sender contains "example@outlook.com"

-- 日付でフィルター
messages whose date received is date "Monday, February 3, 2025"
```

### 複合条件
```applescript
-- AND条件
messages whose subject contains "請求書" and read status is false

-- OR条件（AppleScriptでは直接サポートされていないため、スクリプトで処理）
```

## よく使う操作パターン

### メールを移動する
```applescript
tell application "Mail"
    set msg to item 1 of (get selection)
    set targetFolder to mailbox "Archive" of account "Outlook"
    move msg to targetFolder
end tell
```

### メールを削除する
```applescript
tell application "Mail"
    set msg to item 1 of (get selection)
    delete msg
end tell
```

### メールに返信する
```applescript
tell application "Mail"
    set msg to item 1 of (get selection)
    set replyMessage to reply msg with opening window
    -- replyMessageに内容を追加して送信
end tell
```

### メールを転送する
```applescript
tell application "Mail"
    set msg to item 1 of (get selection)
    set forwardMessage to forward msg with opening window
end tell
```

## 注意点

1. **visibleプロパティ**: `make new outgoing message` の `visible` を `true` にすると、メール作成ウィンドウが表示されます。`false` にするとバックグラウンドで送信されます。

2. **エラー処理**: メールボックスやアカウントが存在しない場合、エラーが発生します。適切なエラーハンドリングを実装してください。

3. **日本語の処理**: 日本語を含むテキストを扱う場合、`«class utf8»` を指定して文字化けを防ぎます。

4. **ファイルパス**: AppleScriptではHFS形式（コロン区切り）とPOSIX形式（スラッシュ区切り）の両方を使えますが、`POSIX file` で変換するのが安全です。
