# Common AppleScript Patterns for Mail.app

Mail.appのAppleScriptでよく使うパターン集です。

## パターン1: 未読メールを取得して処理

### 基本形
```applescript
tell application "Mail"
    set unreadMessages to (messages of inbox whose read status is false)
    repeat with msg in unreadMessages
        log (subject of msg as string)
    end repeat
end tell
```

### 特定アカウントの未読メール
```applescript
tell application "Mail"
    set outlookAccount to account "Outlook"
    set unreadMessages to (messages of mailbox "INBOX" of outlookAccount whose read status is false)
    repeat with msg in unreadMessages
        log (subject of msg as string)
    end repeat
end tell
```

### 未読メールを既読にする
```applescript
tell application "Mail"
    set unreadMessages to (messages of inbox whose read status is false)
    repeat with msg in unreadMessages
        set read status of msg to true
    end repeat
end tell
```

## パターン2: メールの検索

### 件名で検索
```applescript
tell application "Mail"
    set foundMessages to (messages of inbox whose subject contains "会議")
    repeat with msg in foundMessages
        log (subject of msg & " : " & (date received of msg))
    end repeat
end tell
```

### 差出人で検索
```applescript
tell application "Mail"
    set foundMessages to (messages of inbox whose sender contains "example@outlook.com")
    repeat with msg in foundMessages
        log (subject of msg as string)
    end repeat
end tell
```

### 複数条件で検索
```applescript
tell application "Mail"
    set foundMessages to (messages of inbox whose subject contains "請求書" and read status is false)
    -- 処理
end tell
```

## パターン3: メールの送信

### 基本的な送信
```applescript
tell application "Mail"
    set newMessage to make new outgoing message with properties {subject:"件名", content:"本文", visible:false}
    tell newMessage
        make new to recipient at end of to recipients with properties {address:"to@example.com"}
        send
    end tell
end tell
```

### 複数宛先に送信
```applescript
tell application "Mail"
    set newMessage to make new outgoing message with properties {subject:"件名", content:"本文", visible:false}
    tell newMessage
        make new to recipient at end of to recipients with properties {address:"to1@example.com"}
        make new to recipient at end of to recipients with properties {address:"to2@example.com"}
        send
    end tell
end tell
```

### CC/BCC付きで送信
```applescript
tell application "Mail"
    set newMessage to make new outgoing message with properties {subject:"件名", content:"本文", visible:false}
    tell newMessage
        make new to recipient at end of to recipients with properties {address:"to@example.com"}
        make new cc recipient at end of cc recipients with properties {address:"cc@example.com"}
        make new bcc recipient at end of bcc recipients with properties {address:"bcc@example.com"}
        send
    end tell
end tell
```

### 添付ファイル付きで送信
```applescript
tell application "Mail"
    set newMessage to make new outgoing message with properties {subject:"件名", content:"本文", visible:false}
    tell newMessage
        make new to recipient at end of to recipients with properties {address:"to@example.com"}
        tell content
            make new attachment with properties {file name:"/path/to/file.pdf"} at after the last paragraph
        end tell
        send
    end tell
end tell
```

### 特定アカウントから送信
```applescript
tell application "Mail"
    set outlookAccount to account "Outlook"
    set newMessage to make new outgoing message with properties {subject:"件名", content:"本文", visible:false}
    tell newMessage
        make new to recipient at end of to recipients with properties {address:"to@example.com"}
        set sender to outlookAccount
        send
    end tell
end tell
```

## パターン4: メールのエクスポート

### 選択中のメールをテキストファイルに保存
```applescript
tell application "Mail"
    set selectedMessages to selection
    if (count of selectedMessages) > 0 then
        set theMessage to item 1 of selectedMessages
        set messageSubject to subject of theMessage
        set messageContent to content of theMessage
        set messageSender to sender of theMessage
        set messageDate to date received of theMessage

        set fileText to "件名: " & messageSubject & return
        set fileText to fileText & "差出人: " & messageSender & return
        set fileText to fileText & "受信日: " & (messageDate as string) & return
        set fileText to fileText & return & "----------" & return & return
        set fileText to fileText & messageContent

        set theFile to open for access (path to desktop folder as string) & messageSubject & ".txt" with write permission
        write fileText to theFile as «class utf8»
        close access theFile
    end if
end tell
```

### メールをHTMLとして保存
```applescript
tell application "Mail"
    set theMessage to item 1 of (get selection)
    set messageSource to source of theMessage
    set theFile to open for access (path to desktop folder as string) & (subject of theMessage) & ".html" with write permission
    write messageSource to theFile as «class utf8»
    close access theFile
end tell
```

## パターン5: ファイル名のサニタイズ

ファイル名に使えない文字を置換する関数：

```applescript
to sanitizeFilename(nameStr)
    set badChars to {":", "/", "\\", "?", "*", "\"", "<", ">", "|"}
    repeat with badChar in badChars
        set nameStr to my replaceText(nameStr, badChar, "_")
    end repeat
    return nameStr
end sanitizeFilename

to replaceText(txt, srch, repl)
    set AppleScript's text item delimiters to the srch
    set theItems to every text item of txt
    set AppleScript's text item delimiters to the repl
    set txt to theItems as string
    set AppleScript's text item delimiters to ""
    return txt
end replaceText
```

使用例：
```applescript
tell application "Mail"
    set msg to item 1 of (get selection)
    set fileName to my sanitizeFilename(subject of msg)
    -- fileNameを使ってファイル保存
end tell
```

## パターン6: 添付ファイルの処理

### 添付ファイルを保存
```applescript
tell application "Mail"
    set theMessage to item 1 of (get selection)
    set messageSubject to subject of theMessage

    if (count of mail attachments of theMessage) > 0 then
        set attachmentFolder to (path to desktop folder as string) & messageSubject & "_attachments"
        do shell script "mkdir -p " & quoted form of POSIX path of attachmentFolder

        repeat with theAttachment in mail attachments of theMessage
            try
                set attachmentName to name of theAttachment
                set savePath to attachmentFolder & ":" & attachmentName
                save theAttachment in savePath
            end try
        end repeat
    end if
end tell
```

### 添付ファイルの数を取得
```applescript
tell application "Mail"
    set theMessage to item 1 of (get selection)
    set attachmentCount to count of mail attachments of theMessage
    return attachmentCount
end tell
```

## パターン7: 日付の処理

### 今日受信したメール
```applescript
tell application "Mail"
    set today to current date
    set todaysMessages to (messages of inbox whose date received is today)
    return (count of todaysMessages)
end tell
```

### 特定の日付範囲のメール
```applescript
tell application "Mail"
    set startDate to date "Monday, February 1, 2025"
    set endDate to date "Monday, February 28, 2025"

    set messages to messages of inbox
    set filteredMessages to {}
    repeat with msg in messages
        if (date received of msg) ≥ startDate and (date received of msg) ≤ endDate then
            set end of filteredMessages to msg
        end if
    end repeat

    return (count of filteredMessages)
end tell
```

## パターン8: フォルダー操作

### メールをフォルダーに移動
```applescript
tell application "Mail"
    set msg to item 1 of (get selection)
    set targetFolder to mailbox "Archive" of account "Outlook"
    move msg to targetFolder
end tell
```

### 条件に一致するメールをまとめて移動
```applescript
tell application "Mail"
    set targetMessages to (messages of inbox whose subject contains "[重要]")
    set targetFolder to mailbox "重要" of account "Outlook"

    repeat with msg in targetMessages
        move msg to targetFolder
    end repeat
end tell
```

## パターン9: メールのカウント

### 未読メールの数
```applescript
tell application "Mail"
    set unreadCount to count of (messages of inbox whose read status is false)
    return unreadCount
end tell
```

### 特定フォルダーのメール数
```applescript
tell application "Mail"
    set inboxMessages to messages of inbox
    return (count of inboxMessages)
end tell
```

## パターン10: 選択中のメールの操作

### 選択中のメールを取得
```applescript
tell application "Mail"
    set selectedMessages to selection
    if (count of selectedMessages) > 0 then
        -- 選択がある場合の処理
        repeat with msg in selectedMessages
            log (subject of msg)
        end repeat
    end if
end tell
```

### 選択中のメールにフラグを付ける
```applescript
tell application "Mail"
    set selectedMessages to selection
    repeat with msg in selectedMessages
        set flagged status of msg to true
    end repeat
end tell
```
