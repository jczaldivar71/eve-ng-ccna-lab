# EVE-NG API Usage Examples & Troubleshooting

## Authentication

```bash
# Login and save cookie
curl -s -c /tmp/eve-cookie -X POST \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"eve"}' \
  "http://10.10.20.204/api/auth/login"

# Verify session
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/auth"

# Logout
curl -s -b /tmp/eve-cookie -X DELETE "http://10.10.20.204/api/auth/login"
```

## Lab Operations

```bash
# List all labs
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/labs"

# Get lab details
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/labs/ccna-lab.unl"

# List nodes in lab
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/labs/ccna-lab.unl/nodes"

# Get specific node
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/labs/ccna-lab.unl/nodes/1"

# Start all nodes
curl -s -b /tmp/eve-cookie -X GET \
  "http://10.10.20.204/api/labs/ccna-lab.unl/nodes/start"

# Stop all nodes
curl -s -b /tmp/eve-cookie -X GET \
  "http://10.10.20.204/api/labs/ccna-lab.unl/nodes/stop"

# Get node interfaces
curl -s -b /tmp/eve-cookie \
  "http://10.10.20.204/api/labs/ccna-lab.unl/nodes/1/interfaces"

# List networks
curl -s -b /tmp/eve-cookie \
  "http://10.10.20.204/api/labs/ccna-lab.unl/networks"
```

## System Information

```bash
# Get system status
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/status"

# List available node templates
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/list/templates/"

# List available images for a template
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/list/templates/vios"
```

## Common Errors & Solutions

### 404 Not Found on Lab Path
```
{"code":404,"message":"Lab not found"}
```
**Cause:** Spaces or special characters in the lab filename.
**Fix:** Rename the lab file to use hyphens, no spaces: `ccna-lab.unl`

### 401 Unauthorized
```
{"code":401,"message":"Unauthorized"}
```
**Cause:** Session cookie expired or not sent.
**Fix:** Re-authenticate and ensure `-b /tmp/eve-cookie` is in your curl command.

### 412 Precondition Failed
```
{"code":412,"message":"Lab is not opened"}
```
**Cause:** The lab must be "opened" by the user before node operations.
**Fix:** Open the lab first via the web UI or API.

### Connection Refused
**Cause:** Apache or EVE-NG services are down.
**Fix:**
```bash
ssh root@10.10.20.204 "systemctl restart apache2"
ssh root@10.10.20.204 "systemctl restart eve-ng"
```

## Pretty-Print JSON Output

```bash
# Pipe through python for formatting
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/labs/ccna-lab.unl/nodes" | python3 -m json.tool

# Or use jq
curl -s -b /tmp/eve-cookie "http://10.10.20.204/api/labs/ccna-lab.unl/nodes" | jq .
```