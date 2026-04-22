#!/bin/bash
# =============================================================================
# IOL License Fix Script for EVE-NG
# =============================================================================
# Diagnoses and fixes the common "AF_UNIX socket failure" error caused by
# incorrect iourc license file configuration.
#
# Usage: ssh root@10.10.20.204 'bash -s' < iol-license-fix.sh
#    or: Run directly on the EVE-NG server as root
# =============================================================================

IOURC_PATH="/opt/unetlab/addons/iol/bin/iourc"
KEYGEN_PATH="/opt/unetlab/addons/iol/bin/CiscoIOUKeygen.py"

echo "========================================="
echo "IOL License Diagnostic & Fix"
echo "========================================="

# Check if running as root
if [ "$(id -u)" -ne 0 ]; then
    echo "ERROR: This script must be run as root"
    exit 1
fi

# Step 1: Check hostname
echo ""
echo "[1/6] Checking server hostname..."
HOSTNAME=$(hostname)
echo "    Hostname: $HOSTNAME"

# Step 2: Check if iourc file exists
echo ""
echo "[2/6] Checking iourc file..."
if [ -f "$IOURC_PATH" ]; then
    echo "    ✓ File exists: $IOURC_PATH"
    echo "    Owner: $(stat -c '%U:%G' "$IOURC_PATH")"
    echo "    Perms: $(stat -c '%a' "$IOURC_PATH")"
    echo "    Size:  $(stat -c '%s' "$IOURC_PATH") bytes"
else
    echo "    ✗ File NOT found: $IOURC_PATH"
    echo "    This is likely the problem!"
fi

# Step 3: Check for wrong filenames
echo ""
echo "[3/6] Checking for common filename mistakes..."
WRONG_FILES=(".iourc" "iourc.txt" "IOURC" ".IOURC")
for wrong in "${WRONG_FILES[@]}"; do
    CHECK="/opt/unetlab/addons/iol/bin/$wrong"
    if [ -f "$CHECK" ]; then
        echo "    ✗ FOUND wrong filename: $CHECK"
        echo "      → Rename to: $IOURC_PATH"
    fi
done

# Step 4: Validate iourc content
echo ""
echo "[4/6] Validating iourc content..."
if [ -f "$IOURC_PATH" ]; then
    echo "    Current content:"
    cat "$IOURC_PATH" | sed 's/^/      /'

    # Check if hostname matches
    if grep -q "$HOSTNAME" "$IOURC_PATH"; then
        echo ""
        echo "    ✓ Hostname '$HOSTNAME' found in license file"
    else
        echo ""
        echo "    ✗ HOSTNAME MISMATCH!"
        echo "      Server hostname: $HOSTNAME"
        echo "      License file references different hostname"
        echo "      This is the most common cause of IOL failures!"
    fi

    # Check for Windows line endings
    if file "$IOURC_PATH" | grep -q "CRLF"; then
        echo "    ✗ Windows line endings (CRLF) detected!"
        echo "      Fix with: dos2unix $IOURC_PATH"
    else
        echo "    ✓ Unix line endings (LF)"
    fi

    # Check for trailing whitespace
    if grep -qP '\s+$' "$IOURC_PATH"; then
        echo "    ⚠ Trailing whitespace detected (may cause issues)"
    fi
fi

# Step 5: Offer to regenerate
echo ""
echo "[5/6] License key generation..."
if [ -f "$KEYGEN_PATH" ]; then
    echo "    Key generator found: $KEYGEN_PATH"
    echo "    To regenerate, run:"
    echo "      python3 $KEYGEN_PATH"
else
    echo "    ⚠ Key generator not found at: $KEYGEN_PATH"
    echo "    You may need to generate the key manually"
fi

# Step 6: Fix permissions
echo ""
echo "[6/6] Fixing iourc permissions..."
if [ -f "$IOURC_PATH" ]; then
    chmod 644 "$IOURC_PATH"
    chown root:root "$IOURC_PATH"
    echo "    ✓ Permissions set to 644 root:root"
fi

echo ""
echo "========================================="
echo "Diagnostic complete."
echo ""
echo "If the issue persists:"
echo "  1. Regenerate license: python3 $KEYGEN_PATH"
echo "  2. Update iourc with new key"
echo "  3. Ensure hostname matches: hostname"
echo "  4. Run fixpermissions: /opt/unetlab/wrappers/unl_wrapper -a fixpermissions"
echo "  5. Restart nodes"
echo "========================================="