#!/bin/bash
# =============================================================================
# EVE-NG API Authentication Script
# =============================================================================
# Authenticates with EVE-NG REST API and stores session cookie for reuse.
# Usage: source eve-ng-api-auth.sh [server-ip] [username] [password]
# =============================================================================

EVE_SERVER="${1:-10.10.20.204}"
EVE_USER="${2:-admin}"
EVE_PASS="${3:-eve}"
COOKIE_FILE="/tmp/eve-ng-cookie-$$"

echo "========================================="
echo "EVE-NG API Authentication"
echo "========================================="
echo "Server: $EVE_SERVER"
echo "User:   $EVE_USER"
echo ""

# Step 1: Authenticate
echo "[1/3] Authenticating..."
AUTH_RESPONSE=$(curl -s -w "\n%{http_code}" -c "$COOKIE_FILE" \
    -X POST \
    -H "Content-Type: application/json" \
    -d "{\"username\":\"$EVE_USER\",\"password\":\"$EVE_PASS\"}" \
    "http://$EVE_SERVER/api/auth/login")

HTTP_CODE=$(echo "$AUTH_RESPONSE" | tail -1)
BODY=$(echo "$AUTH_RESPONSE" | sed '$d')

if [ "$HTTP_CODE" -eq 200 ]; then
    echo "    ✓ Authentication successful"
    echo "    Cookie saved to: $COOKIE_FILE"
else
    echo "    ✗ Authentication failed (HTTP $HTTP_CODE)"
    echo "    Response: $BODY"
    exit 1
fi

# Step 2: Verify session
echo "[2/3] Verifying session..."
STATUS_RESPONSE=$(curl -s -w "\n%{http_code}" -b "$COOKIE_FILE" \
    "http://$EVE_SERVER/api/auth")

HTTP_CODE=$(echo "$STATUS_RESPONSE" | tail -1)
if [ "$HTTP_CODE" -eq 200 ]; then
    echo "    ✓ Session is valid"
else
    echo "    ✗ Session verification failed"
fi

# Step 3: List available labs
echo "[3/3] Listing labs..."
LABS_RESPONSE=$(curl -s -b "$COOKIE_FILE" \
    "http://$EVE_SERVER/api/labs")
echo "    Labs: $LABS_RESPONSE"

echo ""
echo "========================================="
echo "Session ready. Use cookie file for API calls:"
echo "  curl -b $COOKIE_FILE http://$EVE_SERVER/api/..."
echo ""
echo "Example commands:"
echo "  # List labs"
echo "  curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs"
echo ""
echo "  # Get lab details"
echo "  curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs/ccna-lab.unl"
echo ""
echo "  # List nodes"
echo "  curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs/ccna-lab.unl/nodes"
echo ""
echo "  # Start all nodes"
echo "  curl -s -b $COOKIE_FILE -X GET http://$EVE_SERVER/api/labs/ccna-lab.unl/nodes/start"
echo ""
echo "  # Logout"
echo "  curl -s -b $COOKIE_FILE -X DELETE http://$EVE_SERVER/api/auth/login"
echo "========================================="

# Export for use when sourced
export EVE_COOKIE="$COOKIE_FILE"
export EVE_SERVER