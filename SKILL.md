---
name: mail-applescript
description: Automate macOS Mail.app operations using AppleScript and osascript. Use this skill when Claude needs to - Read/retrieve emails (unread, filtered by criteria), - Send emails programmatically, - Search emails by subject/sender/content, - Export/save emails as files, - Manage email folders, - Manage Mail.app accounts. Works with any account already configured in Mail.app (Gmail, Outlook, IMAP) without requiring additional authentication or app passwords. Supports default account configuration and fuzzy account name matching.
---

# Mail Applescript

## Overview

This skill enables programmatic control of macOS Mail.app through AppleScript and osascript. It leverages existing Mail.app account configurations, making it ideal for automation without additional setup.

**Key Features:**
- Works with any account configured in Mail.app (no additional auth needed)
- Default account configuration for convenience
- Fuzzy account name matching (--auto-find)
- Account discovery and management tools

## Quick Start

### First-Time Setup

**1. List available accounts:**
```bash
python3 scripts/list_accounts.py
```

**2. Set default account (optional but recommended):**
```bash
python3 scripts/get_default_account.py --set "Outlook"
```

Now you can omit `--account` from commands!

### Basic Commands

**Check for unread emails:**
```bash
# Uses default account if set
python3 scripts/get_unread.py

# Specify account explicitly
python3 scripts/get_unread.py --account "Outlook" --json

# Auto-find account by partial name
python3 scripts/get_unread.py --account "Outlook" --auto-find
```

**Send an email:**
```bash
python3 scripts/send_mail.py "to@example.com" "Subject" "Body text"

# With default account
python3 scripts/send_mail.py "to@example.com" "Subject" "Body text" --account "Outlook"
```

**Search emails:**
```bash
python3 scripts/search_emails.py "keyword" --field subject --auto-find
```

**Save emails as text:**
```bash
python3 scripts/save_email.py ~/Documents/emails --condition 'subject contains "invoice"'
```

## Account Management

### List Accounts

View all configured accounts with details:

```bash
# Text format (default)
python3 scripts/list_accounts.py

# JSON format for scripting
python3 scripts/list_accounts.py --format json

# Simple format (names only)
python3 scripts/list_accounts.py --format simple
```

Output example:
```
Account: Outlook
  Email: user@outlook.com
  Full Name: John Doe
  Type: IMAP
  Enabled: true

Account: Gmail
  Email: user@gmail.com
  Full Name: John Doe
  Type: IMAP
  Enabled: true
```

### Find Accounts by Partial Name

When you don't remember the exact account name:

```bash
python3 scripts/list_accounts.py --find "outlook"
```

### Set Default Account

Avoid specifying `--account` every time:

```bash
python3 scripts/get_default_account.py --set "Outlook"
```

### Check/Clear Default Account

```bash
# Check current default
python3 scripts/get_default_account.py --get

# Clear default account
python3 scripts/get_default_account.py --clear
```

### Auto-Find Feature

Use `--auto-find` flag to automatically match partial account names:

```bash
# Will find "Outlook Work", "Outlook Personal", etc.
python3 scripts/get_unread.py --account "Outlook" --auto-find
```

## Reading Emails

### Get Unread Emails

**Using default account:**
```bash
python3 scripts/get_unread.py --json
```

**Specific account:**
```bash
python3 scripts/get_unread.py --account "Outlook" --json
```

**With auto-find (fuzzy matching):**
```bash
python3 scripts/get_unread.py --account "Gmail" --auto-find --limit 5
```

**Custom mailbox:**
```bash
python3 scripts/get_unread.py --account "Outlook" --mailbox "Archive"
```

### Direct AppleScript Examples

```applescript
-- Get unread emails with details
tell application "Mail"
    set unreadMessages to (messages of inbox whose read status is false)
    repeat with msg in unreadMessages
        log "Subject: " & (subject of msg)
        log "From: " & (sender of msg)
        log "Date: " & ((date received of msg) as string)
    end repeat
end tell
```

For more AppleScript patterns, see [references/patterns.md](references/patterns.md).

## Sending Emails

### Basic Email

```bash
# Uses default account if set
python3 scripts/send_mail.py "recipient@example.com" "Meeting Tomorrow" "Let's meet at 2pm"
```

### With Options

```bash
python3 scripts/send_mail.py \
  "recipient@example.com" \
  "Report Attached" \
  "Please find the report attached" \
  --account "Outlook" \
  --cc "manager@example.com" \
  --attach "/path/to/report.pdf"
```

### With Auto-Find

```bash
# Will automatically find account containing "Gmail"
python3 scripts/send_mail.py "to@example.com" "Subject" "Body" --account "Gmail" --auto-find
```

### Direct AppleScript Examples

```applescript
-- Send with CC/BCC
tell application "Mail"
    set newMessage to make new outgoing message with properties {subject:"Subject", content:"Body", visible:false}
    tell newMessage
        make new to recipient at end of to recipients with properties {address:"to@example.com"}
        make new cc recipient at end of cc recipients with properties {address:"cc@example.com"}
        send
    end tell
end tell
```

For more sending patterns, see [references/patterns.md](references/patterns.md).

## Searching Emails

### Search by Subject

```bash
# Uses default account or searches all
python3 scripts/search_emails.py "invoice" --field subject

# Specific account with auto-find
python3 scripts/search_emails.py "invoice" --field subject --account "Outlook" --auto-find
```

### Search by Sender

```bash
python3 scripts/search_emails.py "boss@company.com" --field sender
```

### Search Content

```bash
python3 scripts/search_emails.py "project deadline" --field content
```

### Direct AppleScript Examples

```applescript
-- Multiple criteria
tell application "Mail"
    set foundMessages to (messages of inbox whose subject contains "会議" and read status is false)
    repeat with msg in foundMessages
        log (subject of msg & " : " & (date received of msg))
    end repeat
end tell
```

## Exporting Emails

### Save as Text Files

**All emails in inbox (using default account):**
```bash
python3 scripts/save_email.py ~/Documents/saved_emails
```

**Specific account:**
```bash
python3 scripts/save_email.py ~/Documents/saved_emails --account "Outlook"
```

**Filtered emails:**
```bash
python3 scripts/save_email.py ~/Documents/invoices --condition 'subject contains "請求書"'
```

**Unread only with auto-find:**
```bash
python3 scripts/save_email.py ~/Documents/unread --condition 'read status is false' --auto-find
```

### Direct AppleScript Examples

```applescript
-- Save selected email as text
tell application "Mail"
    set selectedMessages to selection
    if (count of selectedMessages) > 0 then
        set theMessage to item 1 of selectedMessages
        set messageSubject to subject of theMessage
        set messageContent to content of theMessage

        set fileText to "Subject: " & messageSubject & return & return & messageContent
        set theFile to open for access (path to desktop folder as string) & messageSubject & ".txt" with write permission
        write fileText to theFile as «class utf8»
        close access theFile
    end if
end tell
```

## Managing Folders

### Move Emails to Folder

```applescript
tell application "Mail"
    set targetMessages to (messages of inbox whose subject contains "[重要]")
    set targetFolder to mailbox "重要" of account "Outlook"
    repeat with msg in targetMessages
        move msg to targetFolder
    end repeat
end tell
```

### Delete Emails

```applescript
tell application "Mail"
    set selectedMessages to selection
    repeat with msg in selectedMessages
        delete msg
    end repeat
end tell
```

## Configuration File

Default account is stored in:
```
~/.claude/mail_applescript_config.json
```

Format:
```json
{
  "default_account": "Outlook"
}
```

## Common Patterns

For frequently used AppleScript patterns including:
- Filename sanitization
- Attachment handling
- Date filtering
- Folder operations

See [references/patterns.md](references/patterns.md).

## API Reference

For complete Mail.app AppleScript API documentation including:
- Account properties and methods
- Message properties
- Outgoing message creation
- Attachment handling
- Filter queries

See [references/applescript_api.md](references/applescript_api.md).

## Command-Line Reference

### list_accounts.py
List all Mail.app accounts

```bash
python3 scripts/list_accounts.py [--format {text|json|simple}] [--find PARTIAL_NAME]
```

### get_default_account.py
Manage default account

```bash
python3 scripts/get_default_account.py [--set ACCOUNT] [--get] [--clear]
```

### get_unread.py
Get unread emails

```bash
python3 scripts/get_unread.py [--account ACCOUNT] [--mailbox MAILBOX] [--limit N] [--json] [--auto-find]
```

### send_mail.py
Send email

```bash
python3 scripts/send_mail.py TO SUBJECT BODY [--account ACCOUNT] [--cc CC] [--bcc BCC] [--attach FILE] [--auto-find]
```

### search_emails.py
Search emails

```bash
python3 scripts/search_emails.py SEARCH_TERM [--field {subject|sender|content}] [--account ACCOUNT] [--mailbox MAILBOX] [--auto-find]
```

### save_email.py
Save emails as text

```bash
python3 scripts/save_email.py OUTPUT_PATH [--account ACCOUNT] [--mailbox MAILBOX] [--condition CONDITION] [--auto-find]
```

## Notes

1. **Account Names**: Use `list_accounts.py` to see exact account names
2. **Default Account**: Set once, use everywhere with `--set`
3. **Auto-Find**: Use `--auto-find` for fuzzy account name matching
4. **Mail.app Must Be Running**: AppleScript requires Mail.app to be running
5. **Japanese Text**: Use `«class utf8»` when writing files to avoid encoding issues
6. **Error Handling**: Scripts include basic error handling; enhance for production use

## Troubleshooting

**Account not found**:
```bash
# List all accounts to find exact name
python3 scripts/list_accounts.py

# Or use auto-find
python3 scripts/get_unread.py --account "partial-name" --auto-find
```

**Permission denied**: Ensure Mail.app has necessary permissions in System Settings

**Mail.app not responding**: Start Mail.app manually before running scripts

**Default account not working**:
```bash
# Check if default is set
python3 scripts/get_default_account.py --get

# Clear and reset
python3 scripts/get_default_account.py --clear
python3 scripts/get_default_account.py --set "Correct Account Name"
```

## Testing

### Quick Test

Run the quick test suite to verify basic functionality:

```bash
./scripts/test.sh
```

This checks:
- Script syntax and compilation
- Account listing
- Default account management
- Helper functions (unit tests)

### Unit Tests

Test helper functions without requiring Mail.app:

```bash
python3 scripts/test_helpers.py
```

Tests include:
- Default account configuration file handling
- Account resolution logic
- AppleScript command generation

### Integration Tests

Full integration tests that interact with Mail.app:

```bash
# Make sure Mail.app is running first
open -a Mail

# Run integration tests
python3 scripts/integration_test.py
```

Tests include:
- Direct AppleScript calls
- List accounts
- Default account management
- Find account by partial name
- Get unread emails

**Note**: Integration tests require Mail.app to be running and configured with at least one account.

### Manual Testing

Test individual scripts manually:

```bash
# Test listing accounts
python3 scripts/list_accounts.py --format json

# Test default account
python3 scripts/get_default_account.py --set "TestAccount"
python3 scripts/get_default_account.py --get

# Test with auto-find (no emails sent)
python3 scripts/get_unread.py --auto-find --limit 1
```
