#!/usr/bin/env python3
"""List all Mail.app accounts with detailed information."""

import subprocess
import json
import sys


def list_accounts(format="text"):
    """
    List all accounts in Mail.app.

    Args:
        format: Output format - "text", "json", or "simple"

    Returns:
        Account information in specified format
    """
    if format == "json":
        script = '''
        tell application "Mail"
            set accountList to {}
            repeat with acc in every account
                set accountInfo to {}
                set accountInfo's end to {name:"name", value:(name of acc)}
                set accountInfo's end to {name:"email", value:(email addresses of acc as string)}
                set accountInfo's end to {name:"full_name", value:(full name of acc)}
                set accountInfo's end to {name:"account_type", value:(account type of acc)}
                set accountInfo's end to {name:"enabled", value:(enabled of acc)}
                set accountList's end to accountInfo
            end repeat
            return my jsonify(accountList)
        end tell

        on jsonify(data)
            set json to "{"
            repeat with itemNum from 1 to count of data
                if itemNum > 1 then set json to json & ", "
                set itemDict to item itemNum of data
                set json to json & "{" & my quote(name of itemDict) & ": " & my quote(value of itemDict)
                -- Add nested fields
                if name of itemDict is "email" then
                    set json to json & "}"
                else
                    set json to json & "}"
                end if
            end repeat
            set json to json & "}"
            return json
        end jsonify

        on quote(txt)
            return "\\"" & txt & "\\""
        end quote
        '''
    else:
        script = '''
        tell application "Mail"
            set output to ""
            repeat with acc in every account
                set output to output & "Account: " & (name of acc) & return
                set output to output & "  Email: " & (email addresses of acc as string) & return
                set output to output & "  Full Name: " & (full name of acc) & return
                set output to output & "  Type: " & (account type of acc) & return
                set output to output & "  Enabled: " & (enabled of acc as string) & return
                set output to output & return
            end repeat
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


def find_account(partial_name):
    """
    Find accounts matching partial name.

    Args:
        partial_name: Partial account name to search for

    Returns:
        Matching accounts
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
        print(f"Error: {result.stderr}", file=sys.stderr)
        sys.exit(1)

    return result.stdout.strip()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="List Mail.app accounts")
    parser.add_argument("--format", default="text", choices=["text", "json", "simple"], help="Output format")
    parser.add_argument("--find", help="Find accounts matching partial name")

    args = parser.parse_args()

    if args.find:
        matches = find_account(args.find)
        if matches:
            print(f"Accounts matching '{args.find}':")
            print(matches)
        else:
            print(f"No accounts found matching '{args.find}'")
    else:
        output = list_accounts(format=args.format)
        print(output)
