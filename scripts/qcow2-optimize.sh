#!/bin/bash
# =============================================================================
# qcow2 Image Optimization Script
# =============================================================================
# Analyzes and optionally converts qcow2 images to thin-provisioned format.
# Performs SHA256 deduplication check across all images.
#
# Usage: ./qcow2-optimize.sh [image-directory] [--convert]
# =============================================================================

IMAGE_DIR="${1:-.}"
DO_CONVERT=false
QEMU_IMG="qemu-img"

# Check for --convert flag
if [ "$2" = "--convert" ]; then
    DO_CONVERT=true
fi

# Try to find the best qemu-img available
if [ -x "/usr/bin/qemu-img" ]; then
    QEMU_IMG="/usr/bin/qemu-img"
elif [ -x "C:/Program Files/qemu/qemu-img.exe" ]; then
    QEMU_IMG="C:/Program Files/qemu/qemu-img.exe"
fi

echo "========================================="
echo "qcow2 Image Optimization Tool"
echo "========================================="
echo "Directory: $IMAGE_DIR"
echo "qemu-img:  $("$QEMU_IMG" --version 2>/dev/null | head -1)"
echo "Mode:      $([ "$DO_CONVERT" = true ] && echo 'ANALYZE + CONVERT' || echo 'ANALYZE ONLY')"
echo ""

# Find all qcow2 files
IMAGES=$(find "$IMAGE_DIR" -maxdepth 2 -name "*.qcow2" -type f 2>/dev/null)

if [ -z "$IMAGES" ]; then
    echo "No .qcow2 files found in $IMAGE_DIR"
    exit 1
fi

echo "========================================="
echo "Image Analysis"
echo "========================================="
echo ""

TOTAL_DISK=0
TOTAL_VIRTUAL=0

while IFS= read -r img; do
    BASENAME=$(basename "$img")
    echo "--- $BASENAME ---"

    # Get image info
    INFO=$("$QEMU_IMG" info "$img" 2>&1)

    FORMAT=$(echo "$INFO" | grep "^file format:" | awk '{print $3}')
    VIRTUAL=$(echo "$INFO" | grep "^virtual size:" | grep -oP '[\d.]+ GiB')
    DISK=$(echo "$INFO" | grep "^disk size:" | grep -oP '[\d.]+ [GMK]iB')
    COMPAT=$(echo "$INFO" | grep "compat:" | awk '{print $2}')
    COMPRESS=$(echo "$INFO" | grep "compression" | awk '{print $3}')
    FILE_SIZE=$(du -h "$img" | cut -f1)

    echo "  Format:      $FORMAT"
    echo "  Virtual:     $VIRTUAL"
    echo "  Disk:        $DISK"
    echo "  File size:   $FILE_SIZE"
    echo "  Compat:      ${COMPAT:-N/A}"
    echo "  Compression: ${COMPRESS:-none}"

    # Assess optimization potential
    if [ "$COMPAT" = "1.1" ] && [ "$COMPRESS" = "zlib" ]; then
        echo "  Status:      ✓ Already optimal (compat 1.1 + zlib)"
    elif [ "$COMPAT" = "1.1" ]; then
        echo "  Status:      ⚠ Could benefit from compression"
    else
        echo "  Status:      ⚠ Consider upgrading to compat 1.1"
    fi

    # Convert if requested
    if [ "$DO_CONVERT" = true ]; then
        if [ "$COMPAT" != "1.1" ] || [ -z "$COMPRESS" ] || [ "$COMPRESS" = "none" ]; then
            THIN_IMG="${img%.qcow2}-optimized.qcow2"
            echo "  Converting..."
            "$QEMU_IMG" convert -f qcow2 -O qcow2 \
                -o compat=1.1,preallocation=off \
                "$img" "$THIN_IMG" 2>&1

            if [ $? -eq 0 ]; then
                OLD_SIZE=$(du -b "$img" | cut -f1)
                NEW_SIZE=$(du -b "$THIN_IMG" | cut -f1)
                if [ "$NEW_SIZE" -lt "$OLD_SIZE" ]; then
                    SAVED=$(( (OLD_SIZE - NEW_SIZE) / 1048576 ))
                    echo "  ✓ Converted: saved ${SAVED} MiB"
                    echo "  New file: $THIN_IMG"
                else
                    echo "  ✗ Converted file is larger — keeping original"
                    rm -f "$THIN_IMG"
                fi
            else
                echo "  ✗ Conversion failed"
            fi
        else
            echo "  Skipping (already optimal)"
        fi
    fi

    echo ""
done <<< "$IMAGES"

# SHA256 Deduplication Check
echo "========================================="
echo "SHA256 Deduplication Check"
echo "========================================="
echo ""

declare -A HASH_MAP
DUPES_FOUND=0

while IFS= read -r img; do
    BASENAME=$(basename "$img")
    echo -n "  Hashing $BASENAME... "
    HASH=$(sha256sum "$img" 2>/dev/null | awk '{print $1}')

    if [ -z "$HASH" ]; then
        # Windows fallback
        HASH=$(certutil -hashfile "$img" SHA256 2>/dev/null | head -2 | tail -1)
    fi

    SHORT_HASH="${HASH:0:16}"
    echo "$SHORT_HASH"

    if [ -n "${HASH_MAP[$HASH]}" ]; then
        echo "    ✗ DUPLICATE of: ${HASH_MAP[$HASH]}"
        DUPES_FOUND=$((DUPES_FOUND + 1))
    else
        HASH_MAP[$HASH]="$BASENAME"
    fi
done <<< "$IMAGES"

echo ""
if [ $DUPES_FOUND -gt 0 ]; then
    echo "  ⚠ Found $DUPES_FOUND duplicate(s)!"
else
    echo "  ✓ No duplicates found — all images are unique"
fi

echo ""
echo "========================================="
echo "Analysis complete."
echo "========================================="