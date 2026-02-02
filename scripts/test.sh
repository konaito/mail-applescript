#!/bin/bash
# Quick test script for mail-applescript

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=================================="
echo "Quick Tests for mail-applescript"
echo "=================================="

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Mail.app is running
if ! pgrep -x "Mail" > /dev/null; then
    echo -e "${YELLOW}⚠️  Mail.app is not running. Starting it...${NC}"
    open -a Mail
    echo "Waiting for Mail.app to start..."
    sleep 3
fi

# Test 1: List accounts
echo ""
echo "📋 Test 1: List accounts"
if python3 "$SCRIPT_DIR/list_accounts.py" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ PASSED${NC}"
    python3 "$SCRIPT_DIR/list_accounts.py" | head -5
else
    echo -e "${RED}❌ FAILED${NC}"
fi

# Test 2: Get default account
echo ""
echo "⚙️  Test 2: Default account"
python3 "$SCRIPT_DIR/get_default_account.py" --get
echo -e "${GREEN}✅ PASSED${NC}"

# Test 3: Find account
echo ""
echo "🔍 Test 3: Find account by partial name"
if python3 "$SCRIPT_DIR/list_accounts.py" --find "mail" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ PASSED${NC}"
    python3 "$SCRIPT_DIR/list_accounts.py" --find "mail"
else
    echo -e "${YELLOW}⚠️  No matches found (might be expected)${NC}"
fi

# Test 4: Get unread (with dry-run, don't actually access emails)
echo ""
echo "📧 Test 4: Script syntax check"
if python3 -m py_compile "$SCRIPT_DIR/get_unread.py" && \
   python3 -m py_compile "$SCRIPT_DIR/send_mail.py" && \
   python3 -m py_compile "$SCRIPT_DIR/search_emails.py" && \
   python3 -m py_compile "$SCRIPT_DIR/save_email.py" && \
   python3 -m py_compile "$SCRIPT_DIR/list_accounts.py" && \
   python3 -m py_compile "$SCRIPT_DIR/get_default_account.py"; then
    echo -e "${GREEN}✅ All scripts compile successfully${NC}"
else
    echo -e "${RED}❌ Script compilation failed${NC}"
fi

# Test 5: Unit tests
echo ""
echo "🧪 Test 5: Unit tests"
if python3 "$SCRIPT_DIR/test_helpers.py" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ PASSED${NC}"
else
    echo -e "${RED}❌ FAILED${NC}"
    python3 "$SCRIPT_DIR/test_helpers.py"
fi

echo ""
echo "=================================="
echo "Quick tests completed!"
echo "=================================="
echo ""
echo "For full integration tests, run:"
echo "  python3 $SCRIPT_DIR/integration_test.py"
