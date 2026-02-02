#!/usr/bin/env python3
"""Get unread emails from Mail.app inbox."""

import subprocess
import json
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from get_default_account import resolve_account, find_account


def get_unread_emails(account=None, mailbox="INBOX", limit=None, auto_find=False):
    """
    Get unread emails from Mail.app.

    Args:
        account: Account name (e.g., "Outlook", "Gmail"). If None, uses default account or searches all.
        mailbox: Mailbox name (default: "INBOX")
        limit: Maximum number of emails to return (default: no limit)
        auto_find: If True, automatically find account by partial name match

    Returns:
        List of dicts with email info (subject, sender, date)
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

    script = f'''
    tell application "Mail"
        set unreadMessages to (messages of mailbox "{mailbox}" {account_filter} whose read status is false)
        set output to "{{"
        repeat with i from 1 to count of unreadMessages
            if i > 1 then set output to output & ", "
            set msg to item i of unreadMessages
            set output to output & "\\"" & i & "\\" : {{"
            set output to output & "\\"subject\\": \\"" & (subject of msg) & "\\", "
            set output to output & "\\"sender\\": \\"" & (sender of msg) & "\\", "
            set output to output & "\\"date\\": \\"" & ((date received of msg) as string) & "\\"}}"
            {"if i = {limit} then exit repeat" if limit else ""}
        end repeat
        set output to output & "}}"
        return output
    end tell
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

    parser = argparse.ArgumentParser(description="Get unread emails from Mail.app")
    parser.add_argument("--account", help="Account name (e.g., Outlook, Gmail). If not specified, uses default account.")
    parser.add_argument("--mailbox", default="INBOX", help="Mailbox name (default: INBOX)")
    parser.add_argument("--limit", type=int, help="Maximum number of emails to return")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--auto-find", action="store_true", help="Automatically find account by partial name match")

    args = parser.parse_args()

    output = get_unread_emails(
        account=args.account,
        mailbox=args.mailbox,
        limit=args.limit,
        auto_find=args.auto_find
    )

    if args.json:
        print(output)
    else:
        print(output)
