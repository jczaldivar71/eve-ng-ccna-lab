# Terraform & Ansible — EVE-NG to Proxmox Migration

Infrastructure-as-Code configuration for migrating the CCNA lab from EVE-NG to Proxmox VE.

## Overview

- **Terraform**: Provisions VMs on Proxmox (CPU, memory, disk, network)
- **Ansible**: Configures the VMs post-creation (OS setup, image deployment, networking)

## Quick Start

```bash
# 1. Copy and edit variables
cp group_vars/all.yml.sample group_vars/all.yml
# Edit group_vars/all.yml with your Proxmox credentials and settings

# 2. Initialize Proxmox host
ansible-playbook -i hosts init-proxmox.yml

# 3. Deploy VMs
ansible-playbook -i hosts deploy-vm.yml

# 4. (Optional) Remove default gateway if using custom routing
ansible-playbook -i hosts remove-gateway.yml
```

## Files

| File | Purpose |
|------|---------|
| `deploy-vm.yml` | Main playbook — creates and configures lab VMs |
| `init-proxmox.yml` | Proxmox host preparation (storage, networking) |
| `remove-gateway.yml` | Removes default gateway for custom routing setups |
| `hosts` | Ansible inventory with Proxmox host details |
| `ansible.cfg` | Ansible configuration (timeout, SSH settings) |
| `group_vars/all.yml.sample` | Template for environment-specific variables |

## Prerequisites

- Proxmox VE 7.x or 8.x installed and accessible
- Ansible 2.12+ on the control machine
- `proxmoxer` Python package: `pip install proxmoxer`
- SSH key authentication to Proxmox host
- qcow2 images available (see `images/README.md`)