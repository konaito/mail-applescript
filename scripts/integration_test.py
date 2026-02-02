#!/usr/bin/env python3
"""
Integration tests for mail-applescript scripts.
These tests require Mail.app to be running and configured.
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path


def run_command(cmd):
    """Run a command and return the result."""
    print(f"  Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result


def test_list_accounts():
    """Test listing accounts."""
    print("\n📋 Test: List accounts")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    cmd = [sys.executable, os.path.join(script_dir, "list_accounts.py")]

    result = run_command(cmd)

    if result.returncode != 0:
        print(f"  ❌ Failed: {result.stderr}")
        return False

    output = result.stdout.strip()
    if not output or "Account:" not in output:
        print(f"  ❌ Unexpected output: {output}")
        return False

    print(f"  ✅ Passed - Found accounts:\n{output[:100]}...")
    return True


def test_default_account():
    """Test default account management."""
    print("\n⚙️  Test: Default account management")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    script_path = os.path.join(script_dir, "get_default_account.py")

    # Get current default (might be None)
    result = run_command([sys.executable, script_path, "--get"])
    print(f"  Current default: {result.stdout.strip()}")

    # List accounts to find a valid one
    list_result = run_command([sys.executable, os.path.join(script_dir, "list_accounts.py"), "--format", "simple"])
    if list_result.returncode != 0:
        print(f"  ❌ Could not list accounts")
        return False

    accounts = list_result.stdout.strip().split(', ')
    if not accounts or not accounts[0]:
        print(f"  ⚠️  No accounts found, skipping test")
        return True

    test_account = accounts[0].strip()
    print(f"  Using test account: {test_account}")

    # Set default
    result = run_command([sys.executable, script_path, "--set", test_account])
    if result.returncode != 0:
        print(f"  ❌ Failed to set default: {result.stderr}")
        return False
    print(f"  ✅ Set default account")

    # Verify default
    result = run_command([sys.executable, script_path, "--get"])
    if test_account not in result.stdout:
        print(f"  ❌ Default not set correctly: {result.stdout}")
        return False
    print(f"  ✅ Default account verified")

    # Clear default
    result = run_command([sys.executable, script_path, "--clear"])
    if result.returncode != 0:
        print(f"  ❌ Failed to clear default: {result.stderr}")
        return False
    print(f"  ✅ Cleared default account")

    return True


def test_find_account():
    """Test finding accounts by partial name."""
    print("\n🔍 Test: Find account by partial name")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    script_path = os.path.join(script_dir, "list_accounts.py")

    # List accounts first
    result = run_command([sys.executable, script_path])
    if result.returncode != 0:
        print(f"  ❌ Could not list accounts")
        return False

    # Try to find a common partial name
    for partial in ["mail", "outlook", "google", "icloud"]:
        result = run_command([sys.executable, script_path, "--find", partial])
        if result.returncode == 0 and result.stdout.strip():
            print(f"  ✅ Found accounts matching '{partial}': {result.stdout.strip()}")
            return True

    print(f"  ⚠️  No matching accounts found for common partial names")
    return True


def test_get_unread():
    """Test getting unread emails."""
    print("\n📧 Test: Get unread emails")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    script_path = os.path.join(script_dir, "get_unread.py")

    # Test with auto-find
    result = run_command([sys.executable, script_path, "--auto-find", "--limit", "1"])

    if result.returncode != 0:
        print(f"  ❌ Failed: {result.stderr}")
        return False

    print(f"  ✅ Passed - Output: {result.stdout.strip()[:100]}...")
    return True


def test_applescript_direct():
    """Test direct osascript calls."""
    print("\n🍎 Test: Direct AppleScript calls")

    # Test listing accounts
    script = 'tell application "Mail" to get the name of every account'
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)

    if result.returncode != 0:
        print(f"  ❌ Failed to list accounts via osascript: {result.stderr}")
        return False

    accounts = result.stdout.strip()
    if not accounts:
        print(f"  ⚠️  No accounts found")
        return True

    print(f"  ✅ Found accounts via osascript: {accounts}")

    # Test getting unread count
    script = 'tell application "Mail" to return (count of (messages of inbox whose read status is false)) as string'
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)

    if result.returncode != 0:
        print(f"  ❌ Failed to get unread count: {result.stderr}")
        return False

    print(f"  ✅ Unread count: {result.stdout.strip()}")

    return True


def check_mail_app_running():
    """Check if Mail.app is running."""
    result = subprocess.run(
        ["osascript", "-e", 'tell application "System Events" to get name of every process whose name contains "Mail"'],
        capture_output=True,
        text=True
    )

    if "Mail" in result.stdout:
        return True
    return False


if __name__ == "__main__":
    print("=" * 60)
    print("Integration Tests for mail-applescript")
    print("=" * 60)

    # Check if Mail.app is running
    if not check_mail_app_running():
        print("\n⚠️  WARNING: Mail.app does not appear to be running.")
        print("    Please start Mail.app before running these tests.")
        print("    Tests will continue but may fail.\n")

    tests = [
        ("Direct AppleScript", test_applescript_direct),
        ("List Accounts", test_list_accounts),
        ("Default Account", test_default_account),
        ("Find Account", test_find_account),
        ("Get Unread", test_get_unread),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  ❌ Error in {name}: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    if failed > 0:
        sys.exit(1)
    else:
        print("\n✅ ALL TESTS PASSED!")
        sys.exit(0)
