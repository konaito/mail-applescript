#!/usr/bin/env python3
"""Search emails in Mail.app."""

import subprocess
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from get_default_account import resolve_account, find_account


def search_emails(search_term, field="subject", account=None, mailbox=None, auto_find=False):
    """
    Search emails in Mail.app.

    Args:
        search_term: Term to search for
        field: Field to search in (subject, sender, content)
        account: Account name (optional)
        mailbox: Mailbox name (optional, default: inbox)
        auto_find: If True, automatically find account by partial name match

    Returns:
        AppleScript output with matching emails
    """
    # Resolve account
    resolved_account = resolve_account(account)

    # Auto-find account if enabled and no exact match
    if auto_find and not resolved_account and account:
        matches = find_account(account)
        if matches:
            resolved_account = matches.split(', ')[0]  # Use first match
            print(f"Using account: {resolved_account}", file=sys.stderr)

    mailbox_str = f'mailbox "{mailbox}" of ' if mailbox else ""
    account_str = f'account "{resolved_account}"' if resolved_account else ""

    if field == "subject":
        filter_str = f'subject contains "{search_term}"'
    elif field == "sender":
        filter_str = f'sender contains "{search_term}"'
    elif field == "content":
        filter_str = f'content contains "{search_term}"'
    else:
        filter_str = f'subject contains "{search_term}"'

    script = f'''
    tell application "Mail"
        set foundMessages to (messages of {mailbox_str}{account_str} whose {filter_str})
        repeat with msg in foundMessages
            log "Subject: " & (subject of msg)
            log "From: " & (sender of msg)
            log "Date: " & ((date received of msg) as string)
            log "---"
        end repeat
        return (count of foundMessages) as string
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

    parser = argparse.ArgumentParser(description="Search emails in Mail.app")
    parser.add_argument("search_term", help="Term to search for")
    parser.add_argument("--field", default="subject", choices=["subject", "sender", "content"], help="Field to search in")
    parser.add_argument("--account", help="Account name. If not specified, uses default account or searches all.")
    parser.add_argument("--mailbox", help="Mailbox name")
    parser.add_argument("--auto-find", action="store_true", help="Automatically find account by partial name match")

    args = parser.parse_args()

    output = search_emails(
        search_term=args.search_term,
        field=args.field,
        account=args.account,
        mailbox=args.mailbox,
        auto_find=args.auto_find
    )

    print(output)
