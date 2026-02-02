#!/usr/bin/env python3
"""Save email as text file."""

import subprocess
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from get_default_account import resolve_account, find_account


def save_email_as_text(output_path, account=None, mailbox="INBOX", condition=None, auto_find=False):
    """
    Save emails as text files.

    Args:
        output_path: Directory to save text files
        account: Account name (optional)
        mailbox: Mailbox name (default: INBOX)
        condition: AppleScript condition (e.g., 'subject contains "invoice"')
        auto_find: If True, automatically find account by partial name match
    """
    # Resolve account
    resolved_account = resolve_account(account)

    # Auto-find account if enabled and no exact match
    if auto_find and not resolved_account and account:
        matches = find_account(account)
        if matches:
            resolved_account = matches.split(', ')[0]  # Use first match
            print(f"Using account: {resolved_account}", file=sys.stderr)

    account_filter = f'of account "{resolved_account}"' if resolved_account else ""
    condition_filter = f"whose {condition}" if condition else ""

    script = f'''
    tell application "Mail"
        set targetMessages to (messages of mailbox "{mailbox}" {account_filter} {condition_filter})
        repeat with msg in targetMessages
            set messageSubject to subject of msg
            set messageContent to content of msg
            set messageSender to sender of msg
            set messageDate to date received of msg

            set fileText to "件名: " & messageSubject & return
            set fileText to fileText & "差出人: " & messageSender & return
            set fileText to fileText & "受信日: " & (messageDate as string) & return
            set fileText to fileText & return & "----------" & return & return
            set fileText to fileText & messageContent

            set fileName to my sanitizeFilename(messageSubject)
            set filePath to POSIX file "{output_path}/" & fileName & ".txt"

            set theFile to open for access POSIX path of filePath with write permission
            write fileText to theFile as «class utf8»
            close access theFile
        end repeat
    end tell

    to sanitizeFilename(nameStr)
        set badChars to {{":", "/", "\\\\", "?", "*", '"', "<", ">", "|"}}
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
    '''

    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(f"Error: {result.stderr}", file=sys.stderr)
        sys.exit(1)

    return result.stdout


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Save emails as text files")
    parser.add_argument("output_path", help="Directory to save text files")
    parser.add_argument("--account", help="Account name. If not specified, uses default account.")
    parser.add_argument("--mailbox", default="INBOX", help="Mailbox name (default: INBOX)")
    parser.add_argument("--condition", help='AppleScript condition (e.g., \'subject contains "invoice"\')')
    parser.add_argument("--auto-find", action="store_true", help="Automatically find account by partial name match")

    args = parser.parse_args()

    # Create output directory if it doesn't exist
    Path(args.output_path).mkdir(parents=True, exist_ok=True)

    save_email_as_text(
        output_path=args.output_path,
        account=args.account,
        mailbox=args.mailbox,
        condition=args.condition,
        auto_find=args.auto_find
    )

    print(f"Emails saved to {args.output_path}")
