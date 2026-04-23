# EVE-NG CCNA Lab

> Complete CCNA lab deployment on EVE-NG with API troubleshooting, Proxmox migration via Terraform/Ansible, and qcow2 image management.

## Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Lab Topology](#lab-topology)
- [Scripts Reference](#scripts-reference)
- [qcow2 Image Management](#qcow2-image-management)
- [EVE-NG API Usage](#eve-ng-api-usage)
- [Proxmox Deployment](#proxmox-deployment)
- [Configuration Files](#configuration-files)
- [Troubleshooting](#troubleshooting)
- [Known Limitations](#known-limitations)
- [License](#license)

## Overview

This repository contains everything needed to deploy and manage a CCNA study lab on EVE-NG, including:

- **Shell scripts** for automating EVE-NG server administration
- **qcow2 image optimization** tools for thin-provisioned storage
- **Terraform/Ansible playbooks** for Proxmox VM deployment
- **Lab topology** definitions and node configurations
- **API authentication** and troubleshooting utilities
- **IOL license management** diagnostics and fixes

## Project Structure

```
eve-ng-ccna-lab/
├── configs/
├── eve-ng-api-examples.md (2.6 KB)
└── pihole-dns.conf (1.5 KB)
├── images/
└── README.md (2.6 KB)
├── scripts/
├── __pycache__/
│   └── generate_readme.cpython-310.pyc (18.1 KB)
├── eve-ng-api-auth.sh (2.6 KB)
├── fix-permissions.sh (2.2 KB)
├── generate_readme.py (23.7 KB)
├── iol-license-fix.sh (3.7 KB)
├── qcow2-optimize.sh (4.7 KB)
├── scp-upload-images.sh (2.2 KB)
└── start-lab-nodes.sh (1.9 KB)
├── terraform-ansible/
├── group_vars/
│   ├── .gitignore (94 B)
│   └── all.yml.sample (745 B)
├── .gitignore (181 B)
├── ansible.cfg (255 B)
├── deploy-vm.yml (5.0 KB)
├── hosts (673 B)
├── init-proxmox.yml (2.8 KB)
├── Readme.md (1.4 KB)
└── remove-gateway.yml (872 B)
├── topology/
└── ccna-lab-topology.md (4.8 KB)
├── .gitignore (383 B)
├── LICENSE (1.0 KB)
└── README.md (77 B)
```

| Directory | Description |
|-----------|-------------|
| `scripts/` | Automation shell scripts for EVE-NG management |
| `configs/` | EVE-NG API examples and DNS configuration |
| `images/` | Documentation for qcow2 image sourcing and setup |
| `topology/` | CCNA lab topology definition and node layout |
| `terraform-ansible/` | Infrastructure-as-Code for Proxmox deployment |

## Prerequisites

- **EVE-NG** Community or Professional (installed on bare metal or VM)
- **SSH access** to the EVE-NG server (default: `root@10.10.20.204`)
- **qcow2 images** for Cisco routers/switches (IOL, vIOS, or CSR1000v)
- **Python 3** (for IOL license generation and this README generator)
- **Proxmox VE** (optional, for Terraform/Ansible deployment)
- **Terraform + Ansible** (optional, for automated VM provisioning)

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/jczaldvar71/eve-ng-ccna-lab.git
cd eve-ng-ccna-lab
```

### 2. Upload qcow2 Images to EVE-NG

```bash
cd scripts
./scp-upload-images.sh 10.10.20.204 /path/to/your/images/
```

### 3. Fix Permissions

```bash
ssh root@10.10.20.204 'bash -s' < fix-permissions.sh
```

### 4. Authenticate with EVE-NG API

```bash
source eve-ng-api-auth.sh
```

### 5. Start Lab Nodes

```bash
./start-lab-nodes.sh 10.10.20.204 7
```

## Lab Topology

The CCNA lab consists of **7 nodes** configured for comprehensive study:

| Node ID | Name    | Type    | Purpose |
|---------|---------|---------|---------|
| 1       | Router1 | Router  | Core routing, OSPF, EIGRP |
| 2       | Router2 | Router  | Inter-VLAN routing, NAT |
| 3       | Router3 | Router  | WAN simulation, ACLs |
| 4       | Switch1 | Switch  | Layer 2 switching, VLANs, STP |
| 5       | Switch2 | Switch  | Layer 2 switching, EtherChannel |
| 6       | VPC1    | VPC     | End-host simulation |
| 7       | VPC2    | VPC     | End-host simulation |

See [`topology/ccna-lab-topology.md`](topology/ccna-lab-topology.md) for the full topology diagram and connection details.

## Scripts Reference

All scripts are located in the `scripts/` directory.

### `eve-ng-api-auth.sh` — EVE-NG API Authentication

Authenticates with the EVE-NG REST API using cookie-based sessions. Exports `EVE_COOKIE` and `EVE_SERVER` environment variables for use by other scripts and curl commands.

```bash
source eve-ng-api-auth.sh
# Then use the exported variables:
curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs
```

### `fix-permissions.sh` — EVE-NG Permission Fix

Fixes file ownership and permissions after SCP uploads or manual changes. Uses both the built-in EVE-NG wrapper and manual chmod/chown as fallback.

```bash
./fix-permissions.sh                    # Run on EVE-NG server
ssh root@10.10.20.204 'bash -s' < fix-permissions.sh  # Run remotely
```

### `iol-license-fix.sh` — IOL License Diagnostic & Fix

Diagnoses and fixes the common "AF_UNIX socket failure" error caused by incorrect iourc license file configuration. Checks hostname matching, file permissions, line endings, and offers key regeneration.

```bash
ssh root@10.10.20.204 'bash -s' < iol-license-fix.sh
```

### `qcow2-optimize.sh` — qcow2 Image Optimization

Analyzes qcow2 images for optimization opportunities including thin provisioning, compression, and deduplication. Optionally converts images to compat 1.1 format with preallocation=off.

```bash
./qcow2-optimize.sh /path/to/images          # Analyze only
./qcow2-optimize.sh /path/to/images --convert # Analyze + convert
```

### `scp-upload-images.sh` — SCP Image Upload

Uploads qcow2 images to the correct EVE-NG directory structure via SCP. Automatically creates the required directory layout and renames images to `virtioa.qcow2` per EVE-NG conventions.

```bash
./scp-upload-images.sh 10.10.20.204 /path/to/images/
```

### `start-lab-nodes.sh` — Lab Node Startup (SSH)

Starts all nodes in the CCNA lab via SSH using the EVE-NG unl_wrapper. Provides real-time feedback and error messages for each node.

```bash
./start-lab-nodes.sh 10.10.20.204 7
```

## qcow2 Image Management

### Image Directory Structure on EVE-NG

EVE-NG expects qcow2 images in a specific layout:

```
/opt/unetlab/addons/qemu/
├── vios-adventerprisek9-m.spa.159-3.m6/
│   └── virtioa.qcow2
├── viosl2-adventerprisek9-m.ssa.high_iron_20200929/
│   └── virtioa.qcow2
└── csr1000v-universalk9.17.03.06/
    └── virtioa.qcow2
```

### Optimization for Proxmox / Thin Provisioning

When migrating to Proxmox, optimize images for space efficiency:

```bash
# Analyze current images
./scripts/qcow2-optimize.sh /path/to/images

# Convert to thin-provisioned format (compat 1.1, preallocation=off)
./scripts/qcow2-optimize.sh /path/to/images --convert
```

The optimization script will:
- Report virtual vs actual disk size for each image
- Identify images that can benefit from compression
- Detect duplicate images via SHA256 hashing
- Convert to thin-provisioned format when `--convert` is specified

## EVE-NG API Usage

After authenticating with `eve-ng-api-auth.sh`, you can interact with the EVE-NG REST API:

```bash
# Authenticate first
source scripts/eve-ng-api-auth.sh

# List all labs
curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs

# Get lab details
curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs/ccna-lab.unl

# List nodes in a lab
curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs/ccna-lab.unl/nodes

# Start all nodes
curl -s -b $COOKIE_FILE -X GET http://$EVE_SERVER/api/labs/ccna-lab.unl/nodes/start

# Logout
curl -s -b $COOKIE_FILE -X DELETE http://$EVE_SERVER/api/auth/login
```

See [`configs/eve-ng-api-examples.md`](configs/eve-ng-api-examples.md) for more API usage examples.

## Proxmox Deployment

This project includes Terraform and Ansible configurations for deploying EVE-NG as a VM on Proxmox VE.

### AI Homelab Network Diagram

![Jonathan's AI Homelab Network Diagram](images/ChatGPT%20Image%20Apr%2023,%202026,%2008_56_37%20AM%20(1).png)

*Jonathan's AI Homelab - Network Diagram showing Proxmox host with Ubuntu Ollama GPU VM, NVIDIA RTX 3060, NAS shared storage, and LAN network connectivity.*

### Infrastructure Files

| File | Description |
|------|-------------|
| `terraform-ansible/deploy-vm.yml` | Main Ansible playbook for VM deployment |
| `terraform-ansible/init-proxmox.yml` | Proxmox initialization playbook |
| `terraform-ansible/remove-gateway.yml` | Gateway removal helper |
| `terraform-ansible/hosts` | Ansible inventory file |
| `terraform-ansible/ansible.cfg` | Ansible configuration |
| `terraform-ansible/group_vars/` | Group variables for Ansible |

### Deployment Steps

```bash
cd terraform-ansible

# 1. Update inventory with your Proxmox host
vim hosts

# 2. Configure group variables
vim group_vars/all.yml

# 3. Initialize Proxmox environment
ansible-playbook -i hosts init-proxmox.yml

# 4. Deploy the EVE-NG VM
ansible-playbook -i hosts deploy-vm.yml
```

See [`terraform-ansible/Readme.md`](terraform-ansible/Readme.md) for detailed deployment instructions.

## Configuration Files

| File | Description |
|------|-------------|
| `configs/eve-ng-api-examples.md` | Comprehensive EVE-NG API usage examples |
| `configs/pihole-dns.conf` | Pi-hole DNS configuration for lab name resolution |

## Troubleshooting

### IOL "AF_UNIX socket failure" Error

This is the most common IOL issue, caused by license file problems:

```bash
# Run the diagnostic script
ssh root@10.10.20.204 'bash -s' < scripts/iol-license-fix.sh
```

Common causes:
- Hostname mismatch between server and license file
- Windows line endings (CRLF) in the iourc file
- Wrong filename (`.iourc` instead of `iourc`)
- Incorrect file permissions

### Permission Errors After Upload

```bash
# Fix all permissions at once
ssh root@10.10.20.204 'bash -s' < scripts/fix-permissions.sh
```

### Nodes Won't Start via API

If the EVE-NG API fails to start nodes, use the SSH-based approach:

```bash
# Start nodes via SSH (more reliable than API)
./scripts/start-lab-nodes.sh 10.10.20.204 7
```

## Known Limitations

- **Vendor images not included**: Due to licensing restrictions, Cisco IOS/IOL images are not distributed with this repository. You must supply your own properly licensed images.
- **EVE-NG API reliability**: The REST API can be unreliable for node startup operations. The SSH-based `start-lab-nodes.sh` script is recommended as a more reliable alternative.
- **Proxmox-specific**: The Terraform/Ansible deployment targets Proxmox VE. Other hypervisors (ESXi, KVM bare-metal) require manual adaptation.
- **Storage optimization**: qcow2 conversion results may vary depending on the source image format and content. Always verify converted images before deleting originals.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

*Generated by `scripts/generate_readme.py` on 2026-04-22*
