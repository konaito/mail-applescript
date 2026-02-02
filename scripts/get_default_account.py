#!/usr/bin/env python3
"""Get or set default Mail.app account."""

import os
import json
import subprocess
import sys
from pathlib import Path


DEFAULT_CONFIG_PATH = os.path.expanduser("~/.claude/mail_applescript_config.json")


def get_default_account():
    """Get default account from config."""
    if not os.path.exists(DEFAULT_CONFIG_PATH):
        return None

    with open(DEFAULT_CONFIG_PATH, 'r') as f:
        config = json.load(f)
        return config.get('default_account')


def set_default_account(account_name):
    """Set default account in config."""
    # Verify account exists
    result = subprocess.run(
        ["osascript", "-e", f'tell application "Mail" to get the name of every account'],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(f"Error: {result.stderr}", file=sys.stderr)
        sys.exit(1)

    accounts = result.stdout.strip().split(', ')
    if account_name not in accounts:
        print(f"Error: Account '{account_name}' not found. Available accounts: {', '.join(accounts)}", file=sys.stderr)
        sys.exit(1)

    # Save to config
    config = {'default_account': account_name}
    os.makedirs(os.path.dirname(DEFAULT_CONFIG_PATH), exist_ok=True)
    with open(DEFAULT_CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=2)

    print(f"Default account set to: {account_name}")
    return account_name


def resolve_account(account=None):
    """
    Resolve account name - use provided account or default.

    Args:
        account: Account name or None

    Returns:
        Resolved account name or None
    """
    if account:
        return account

    default = get_default_account()
    if default:
        return default

    return None


def find_account(partial_name):
    """
    Find accounts matching partial name.

    Args:
        partial_name: Partial account name to search for

    Returns:
        Comma-separated list of matching accounts or empty string
    """
    script = f'''
    tell application "Mail"
        set matchingAccounts to {{}}
        repeat with acc in every account
            if (name of acc) contains "{partial_name}" then
                set end of matchingAccounts to (name of acc)
            end if
        end repeat
        return matchingAccounts as string
    end tell
    '''

    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return ""

    return result.stdout.strip()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Manage default Mail.app account")
    parser.add_argument("--set", help="Set default account")
    parser.add_argument("--get", action="store_true", help="Get default account")
    parser.add_argument("--clear", action="store_true", help="Clear default account")

    args = parser.parse_args()

    if args.set:
        set_default_account(args.set)
    elif args.get:
        default = get_default_account()
        if default:
            print(f"Default account: {default}")
        else:
            print("No default account set. Use --set to configure one.")
    elif args.clear:
        if os.path.exists(DEFAULT_CONFIG_PATH):
            os.remove(DEFAULT_CONFIG_PATH)
            print("Default account cleared")
        else:
            print("No default account to clear")
    else:
        # Show current default
        default = get_default_account()
        if default:
            print(f"Default account: {default}")
        else:
            print("No default account set")
