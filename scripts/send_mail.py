#!/usr/bin/env python3
"""Send email via Mail.app."""

import subprocess
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from get_default_account import resolve_account, find_account


def send_email(to, subject, body, account=None, cc=None, bcc=None, attachments=None, auto_find=False):
    """
    Send an email using Mail.app.

    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body content
        account: Account name to send from (optional)
        cc: CC recipient (optional)
        bcc: BCC recipient (optional)
        attachments: List of file paths to attach (optional)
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

    # Escape quotes in body and subject
    subject_escaped = subject.replace('"', '\\"')
    body_escaped = body.replace('"', '\\"')

    script = f'''
    tell application "Mail"
        set newMessage to make new outgoing message with properties {{subject:"{subject_escaped}", content:"{body_escaped}", visible:false}}
        tell newMessage
            make new to recipient at end of to recipients with properties {{address:"{to}"}}
            '''

    if cc:
        script += f'''
            make new cc recipient at end of cc recipients with properties {{address:"{cc}"}}
            '''

    if bcc:
        script += f'''
            make new bcc recipient at end of bcc recipients with properties {{address:"{bcc}"}}
            '''

    if resolved_account:
        script += f'''
            set sender to account "{resolved_account}"
            '''

    if attachments:
        for att in attachments:
            script += f'''
            tell content
                make new attachment with properties {{file name:"{att}"}} at after the last paragraph
            end tell
            '''

    script += '''
            send
        end tell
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

    return True


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Send email via Mail.app")
    parser.add_argument("to", help="Recipient email address")
    parser.add_argument("subject", help="Email subject")
    parser.add_argument("body", help="Email body")
    parser.add_argument("--account", help="Account name to send from. If not specified, uses default account.")
    parser.add_argument("--cc", help="CC recipient")
    parser.add_argument("--bcc", help="BCC recipient")
    parser.add_argument("--attach", action="append", dest="attachments", help="File attachments (can be used multiple times)")
    parser.add_argument("--auto-find", action="store_true", help="Automatically find account by partial name match")

    args = parser.parse_args()

    send_email(
        to=args.to,
        subject=args.subject,
        body=args.body,
        account=args.account,
        cc=args.cc,
        bcc=args.bcc,
        attachments=args.attachments,
        auto_find=args.auto_find
    )

    print("Email sent successfully!")
