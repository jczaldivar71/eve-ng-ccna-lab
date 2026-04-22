#!/bin/bash
# =============================================================================
# EVE-NG Lab Node Startup Script (SSH-based)
# =============================================================================
# Starts all nodes in a CCNA lab via SSH instead of the unreliable API.
# This approach gives real-time feedback and error messages.
#
# Usage: ./start-lab-nodes.sh [server-ip] [node-count]
# =============================================================================

EVE_SERVER="${1:-10.10.20.204}"
NODE_COUNT="${2:-7}"
LAB_NAME="ccna-lab"

echo "========================================="
echo "EVE-NG Lab Node Startup (SSH)"
echo "========================================="
echo "Server: $EVE_SERVER"
echo "Lab:    $LAB_NAME"
echo "Nodes:  $NODE_COUNT"
echo ""

# Node mapping for CCNA lab
declare -A NODE_NAMES
NODE_NAMES[1]="Router1"
NODE_NAMES[2]="Router2"
NODE_NAMES[3]="Router3"
NODE_NAMES[4]="Switch1"
NODE_NAMES[5]="Switch2"
NODE_NAMES[6]="VPC1"
NODE_NAMES[7]="VPC2"

# Start each node
echo "Starting nodes..."
for node_id in $(seq 1 $NODE_COUNT); do
    NODE_NAME="${NODE_NAMES[$node_id]:-Node$node_id}"
    echo -n "  [$node_id/$NODE_COUNT] Starting $NODE_NAME (ID: $node_id)... "

    RESULT=$(ssh -o ConnectTimeout=5 "root@$EVE_SERVER" \
        "/opt/unetlab/wrappers/unl_wrapper -a start -T 0 -D $node_id" 2>&1)

    if [ $? -eq 0 ]; then
        echo "✓ Started"
    else
        echo "✗ Failed"
        echo "         Error: $RESULT"
    fi
done

echo ""
echo "========================================="
echo "Checking node status..."
echo ""

# Check running QEMU processes
ssh "root@$EVE_SERVER" "ps aux | grep -E 'qemu|dynamips|vpcs' | grep -v grep" | while read line; do
    echo "  $line"
done

echo ""
echo "========================================="
echo "Node startup complete."
echo ""
echo "Access nodes via:"
echo "  Web: http://$EVE_SERVER"
echo "  SSH: ssh root@$EVE_SERVER"
echo "========================================="