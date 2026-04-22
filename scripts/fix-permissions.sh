#!/bin/bash
# =============================================================================
# EVE-NG Permission Fix Script
# =============================================================================
# Fixes file ownership and permissions after SCP uploads or manual changes.
# Run this on the EVE-NG server after any file modification.
#
# Usage: ./fix-permissions.sh  (run on EVE-NG server as root)
#    or: ssh root@10.10.20.204 'bash -s' < fix-permissions.sh
# =============================================================================

echo "========================================="
echo "EVE-NG Permission Fix"
echo "========================================="

# Check if running as root
if [ "$(id -u)" -ne 0 ]; then
    echo "ERROR: This script must be run as root"
    exit 1
fi

# Method 1: Use the built-in wrapper (preferred)
echo "[1/4] Running EVE-NG fixpermissions wrapper..."
if [ -x /opt/unetlab/wrappers/unl_wrapper ]; then
    /opt/unetlab/wrappers/unl_wrapper -a fixpermissions
    echo "    ✓ Wrapper fixpermissions complete"
else
    echo "    ✗ Wrapper not found, using manual method"
fi

# Method 2: Manual permission fixes (backup method)
echo "[2/4] Fixing lab file permissions..."
if [ -d /opt/unetlab/labs ]; then
    chown -R www-data:www-data /opt/unetlab/labs/
    chmod -R 755 /opt/unetlab/labs/
    echo "    ✓ Labs: www-data:www-data, 755"
fi

echo "[3/4] Fixing image permissions..."
if [ -d /opt/unetlab/addons ]; then
    chown -R root:root /opt/unetlab/addons/
    chmod -R 755 /opt/unetlab/addons/
    echo "    ✓ Addons: root:root, 755"
fi

echo "[4/4] Fixing tmp directory permissions..."
if [ -d /opt/unetlab/tmp ]; then
    chown -R root:root /opt/unetlab/tmp/
    chmod -R 755 /opt/unetlab/tmp/
    echo "    ✓ Tmp: root:root, 755"
fi

# Verify
echo ""
echo "========================================="
echo "Verification:"
echo "  Labs owner:   $(stat -c '%U:%G' /opt/unetlab/labs/ 2>/dev/null || echo 'N/A')"
echo "  Addons owner: $(stat -c '%U:%G' /opt/unetlab/addons/ 2>/dev/null || echo 'N/A')"
echo "  Tmp owner:    $(stat -c '%U:%G' /opt/unetlab/tmp/ 2>/dev/null || echo 'N/A')"
echo "========================================="
echo "Done."