#!/usr/bin/env python3
"""Test helper functions for mail-applescript scripts."""

import os
import sys
import json
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Test get_default_account helpers
def test_default_account_config():
    """Test default account configuration file handling."""
    import get_default_account as gda_module

    # Create a temp config file for testing
    temp_dir = tempfile.mkdtemp()
    test_config_path = os.path.join(temp_dir, "test_config.json")

    # Monkey-patch the DEFAULT_CONFIG_PATH
    original_path = gda_module.DEFAULT_CONFIG_PATH
    gda_module.DEFAULT_CONFIG_PATH = test_config_path

    try:
        # Mock subprocess.run and sys.exit to skip account verification
        with patch('get_default_account.subprocess.run') as mock_run, \
             patch('get_default_account.sys.exit'):
            # Test 1: No default account initially
            default = gda_module.get_default_account()
            assert default is None, "Expected None when no config exists"
            print("✓ Test 1 passed: No default account when config doesn't exist")

            # Test 2: Set default account (mock returns the account we're setting)
            mock_result = MagicMock()
            mock_result.returncode = 0
            mock_result.stdout = "TestAccount"
            mock_run.return_value = mock_result

            result = gda_module.set_default_account("TestAccount")
            assert result == "TestAccount", "Failed to set default account"
            assert os.path.exists(test_config_path), "Config file not created"

            # Verify config file contents
            with open(test_config_path, 'r') as f:
                config = json.load(f)
            assert config['default_account'] == "TestAccount", "Config file has wrong value"
            print("✓ Test 2 passed: Set default account")

            # Test 3: Get default account
            default = gda_module.get_default_account()
            assert default == "TestAccount", f"Expected 'TestAccount', got {default}"
            print("✓ Test 3 passed: Get default account")

            # Test 4: Update default account (update mock to return new account)
            mock_result.stdout = "AnotherAccount,TestAccount"

            gda_module.set_default_account("AnotherAccount")
            default = gda_module.get_default_account()
            assert default == "AnotherAccount", "Failed to update default account"
            print("✓ Test 4 passed: Update default account")

            print("\n✅ All default account tests passed!")

    finally:
        # Restore original path and cleanup
        gda_module.DEFAULT_CONFIG_PATH = original_path
        if os.path.exists(test_config_path):
            os.remove(test_config_path)
        os.rmdir(temp_dir)


def test_resolve_account():
    """Test account resolution logic."""
    import get_default_account as gda_module

    # Mock the config
    temp_dir = tempfile.mkdtemp()
    test_config_path = os.path.join(temp_dir, "test_config.json")

    original_path = gda_module.DEFAULT_CONFIG_PATH
    gda_module.DEFAULT_CONFIG_PATH = test_config_path

    try:
        # Test 1: Explicit account takes precedence
        result = gda_module.resolve_account("ExplicitAccount")
        assert result == "ExplicitAccount", f"Expected 'ExplicitAccount', got {result}"
        print("✓ Test 1 passed: Explicit account takes precedence")

        # Test 2: Use default when no explicit account
        with open(test_config_path, 'w') as f:
            json.dump({'default_account': 'DefaultAccount'}, f)

        result = gda_module.resolve_account(None)
        assert result == "DefaultAccount", f"Expected 'DefaultAccount', got {result}"
        print("✓ Test 2 passed: Use default account when no explicit account")

        # Test 3: Return None when no default and no explicit
        os.remove(test_config_path)
        result = gda_module.resolve_account(None)
        assert result is None, f"Expected None, got {result}"
        print("✓ Test 3 passed: Return None when no account specified")

        print("\n✅ All resolve account tests passed!")

    finally:
        gda_module.DEFAULT_CONFIG_PATH = original_path
        if os.path.exists(test_config_path):
            os.remove(test_config_path)
        os.rmdir(temp_dir)


def test_script_compilation():
    """Test that all scripts compile without errors."""
    script_dir = os.path.dirname(os.path.abspath(__file__))

    scripts = [
        'get_unread.py',
        'send_mail.py',
        'search_emails.py',
        'save_email.py',
        'list_accounts.py',
        'get_default_account.py'
    ]

    for script in scripts:
        script_path = os.path.join(script_dir, script)
        result = subprocess.run([sys.executable, '-m', 'py_compile', script_path],
                              capture_output=True, text=True)
        assert result.returncode == 0, f"Failed to compile {script}: {result.stderr}"
        print(f"✓ {script} compiles successfully")

    print("\n✅ All scripts compile successfully!")


if __name__ == "__main__":
    import subprocess

    print("=" * 50)
    print("Testing mail-applescript helper functions")
    print("=" * 50)

    try:
        print("\n🧪 Testing default account configuration...")
        test_default_account_config()

        print("\n🧪 Testing account resolution...")
        test_resolve_account()

        print("\n🧪 Testing script compilation...")
        test_script_compilation()

        print("\n" + "=" * 50)
        print("✅ ALL TESTS PASSED!")
        print("=" * 50)

    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
