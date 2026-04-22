# qcow2 Image Inventory & Management

## Image Registry

> **Note:** Actual qcow2 image files are NOT stored in this repository due to their size.
> This document serves as the inventory and management guide.

| # | Image | Disk Size | Virtual Size | Format | SHA256 (first 16) |
|---|-------|-----------|--------------|--------|-------------------|
| 1 | `nexus9300v.9.3.5.qcow2` | 1.86 GiB | 9.77 GiB | qcow2 compat 1.1, zlib | `233286C58887A6A2` |
| 2 | `nexus9300v.9.3.6.qcow2` | 1.87 GiB | 9.77 GiB | qcow2 compat 1.1, zlib | `63115C3D96895146` |
| 3 | `vios-adventerprisek9-m-15.4-1.3.0-181.qcow2` | 116 MiB | 2 GiB | qcow2 compat 1.1, zlib | `5840AFEA50418506` |
| 4 | `vios-adventerprisek9-m-15.5.3M.qcow2` | 122 MiB | 2 GiB | qcow2 compat 1.1, zlib | `72AD8F8330C38093` |
| 5 | `vios-adventerprisek9-m.spa.159-3.m2.qcow2` | 112 MiB | 2 GiB | qcow2 compat 1.1, zlib | `75A04E59C07F7B7A` |
| 6 | `virtio.qcow2` | 14.2 GiB | 200 GiB | qcow2 compat 1.1, zlib | `304972F382986AEE` |

**Total Disk Usage:** ~18.4 GiB (down from ~30 GiB source — 39% reduction)

## Deduplication Status

All 6 images verified unique via SHA256 — **zero duplicates**.

## Image Descriptions

### Nexus 9300v (NX-OS)
- **nexus9300v.9.3.5.qcow2** — Cisco Nexus 9300v, NX-OS 9.3(5)
- **nexus9300v.9.3.6.qcow2** — Cisco Nexus 9300v, NX-OS 9.3(6)
- Used for data center switching labs (beyond CCNA scope, included for CCNP/DC studies)

### Cisco vIOS (IOS)
- **vios-15.4-1.3.0-181.qcow2** — Cisco vIOS 15.4(1.3.0-181)
- **vios-15.5.3M.qcow2** — Cisco vIOS 15.5(3)M
- **vios-spa.159-3.m2.qcow2** — Cisco vIOS 15.9(3)M2 ← **Primary CCNA image**
- Used for routing and switching labs (CCNA core)

### VirtIO
- **virtio.qcow2** — Generic VirtIO disk image (200 GiB virtual)
- Used for Linux-based VMs, custom endpoints

## EVE-NG Image Deployment

```bash
# EVE-NG expects images in: /opt/unetlab/addons/qemu/<name>/virtioa.qcow2

# Upload image
scp vios-adventerprisek9-m.spa.159-3.m2.qcow2 \
    root@10.10.20.204:/opt/unetlab/addons/qemu/vios-adventerprisek9-m.spa.159-3.m2/virtioa.qcow2

# Fix permissions after upload
ssh root@10.10.20.204 "/opt/unetlab/wrappers/unl_wrapper -a fixpermissions"
```

## Proxmox Image Import

```bash
# Import to Proxmox storage
qm importdisk <vmid> <image>.qcow2 local-lvm

# Example
qm importdisk 100 vios-adventerprisek9-m.spa.159-3.m2.qcow2 local-lvm
```

## Verification Commands

```bash
# Check image format and size (requires QEMU 10.2.0+)
qemu-img info <image>.qcow2

# Verify SHA256 hash
sha256sum <image>.qcow2

# Check thin provisioning ratio
qemu-img info <image>.qcow2 | grep -E "virtual|disk"
```
