#!/bin/bash
# =============================================================================
# SCP Upload Script for EVE-NG qcow2 Images
# =============================================================================
# Uploads qcow2 images to the correct EVE-NG directory structure.
# EVE-NG expects: /opt/unetlab/addons/qemu/<image-name>/virtioa.qcow2
#
# Usage: ./scp-upload-images.sh [server-ip] [image-directory]
# =============================================================================

EVE_SERVER="${1:-10.10.20.204}"
IMAGE_DIR="${2:-.}"
EVE_QEMU_PATH="/opt/unetlab/addons/qemu"

echo "========================================="
echo "EVE-NG Image Upload via SCP"
echo "========================================="
echo "Server:    $EVE_SERVER"
echo "Image Dir: $IMAGE_DIR"
echo ""

# Find all qcow2 files
IMAGES=$(find "$IMAGE_DIR" -maxdepth 1 -name "*.qcow2" -type f)

if [ -z "$IMAGES" ]; then
    echo "No .qcow2 files found in $IMAGE_DIR"
    exit 1
fi

COUNT=$(echo "$IMAGES" | wc -l)
echo "Found $COUNT qcow2 image(s) to upload."
echo ""

CURRENT=0
for img in $IMAGES; do
    CURRENT=$((CURRENT + 1))
    BASENAME=$(basename "$img" .qcow2)
    SIZE=$(du -h "$img" | cut -f1)

    echo "[$CURRENT/$COUNT] Uploading: $BASENAME ($SIZE)"

    # Create target directory on EVE-NG
    echo "    Creating directory: $EVE_QEMU_PATH/$BASENAME/"
    ssh "root@$EVE_SERVER" "mkdir -p $EVE_QEMU_PATH/$BASENAME"

    # Upload the image as virtioa.qcow2 (EVE-NG naming convention)
    echo "    Uploading to: $EVE_QEMU_PATH/$BASENAME/virtioa.qcow2"
    scp "$img" "root@$EVE_SERVER:$EVE_QEMU_PATH/$BASENAME/virtioa.qcow2"

    if [ $? -eq 0 ]; then
        echo "    ✓ Upload complete"
    else
        echo "    ✗ Upload failed!"
    fi
    echo ""
done

# Fix permissions
echo "========================================="
echo "Fixing permissions..."
ssh "root@$EVE_SERVER" "/opt/unetlab/wrappers/unl_wrapper -a fixpermissions"
echo "✓ Permissions fixed"

echo ""
echo "========================================="
echo "Upload complete. $COUNT image(s) uploaded."
echo ""
echo "Verify on EVE-NG:"
echo "  ssh root@$EVE_SERVER 'ls -la $EVE_QEMU_PATH/'"
echo "========================================="