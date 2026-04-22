#!/usr/bin/env python3
"""
generate_readme.py - README.md Generator for eve-ng-ccna-lab
=============================================================
Scans the project directory structure, inventories all files,
and generates a comprehensive README.md for the repository.

Usage:
    python generate_readme.py              # Run from scripts/ directory
    python generate_readme.py /path/to/repo  # Specify repo root
"""

import os
import sys
import hashlib
from datetime import datetime
from pathlib import Path


def get_project_root():
    """Determine the project root directory."""
    if len(sys.argv) > 1:
        root = Path(sys.argv[1])
    else:
        # Assume running from scripts/ directory
        root = Path(__file__).resolve().parent.parent
    if not root.exists():
        print(f"Error: Directory not found: {root}")
        sys.exit(1)
    return root


def scan_directory(root):
    """Scan the project directory and return a structured inventory."""
    inventory = {}
    for dirpath, dirnames, filenames in os.walk(root):
        # Skip hidden directories like .git
        dirnames[:] = [d for d in dirnames if not d.startswith('.')]
        rel_dir = os.path.relpath(dirpath, root)
        if rel_dir == '.':
            rel_dir = ''
        files = []
        for f in sorted(filenames):
            if f.startswith('.') and f != '.gitignore':
                continue
            filepath = os.path.join(dirpath, f)
            size = os.path.getsize(filepath)
            files.append({'name': f, 'size': size, 'path': filepath})
        if files or rel_dir:
            inventory[rel_dir] = files
    return inventory


def format_size(size_bytes):
    """Format file size in human-readable form."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"


def build_tree(root):
    """Build a text-based directory tree."""
    lines = []
    lines.append(f"{root.name}/")
    _build_tree_recursive(root, "", lines, is_last=True, is_root=True)
    return "\n".join(lines)


def _build_tree_recursive(path, prefix, lines, is_last=True, is_root=False):
    entries = sorted(path.iterdir(), key=lambda e: (not e.is_dir(), e.name.lower()))
    # Filter out hidden dirs/files except .gitignore
    entries = [e for e in entries if not e.name.startswith('.')
               or e.name == '.gitignore']
    for i, entry in enumerate(entries):
        is_last_entry = (i == len(entries) - 1)
        connector = '└── ' if is_last_entry else '├── '
        if is_root:
            current_prefix = ''
            next_prefix = ''
        else:
            current_prefix = prefix
            next_prefix = prefix + ('    ' if is_last_entry else '│   ')

        if entry.is_dir() and entry.name != '.git':
            lines.append(f'{current_prefix}{connector}{entry.name}/')
            _build_tree_recursive(entry, next_prefix, lines, is_last_entry)
        elif entry.is_file():
            size = format_size(entry.stat().st_size)
            lines.append(f'{current_prefix}{connector}{entry.name} ({size})')



def read_file_safe(filepath, max_lines=None):
    """Read a file safely with encoding fallback."""
    for encoding in ['utf-8', 'latin-1', 'cp1252']:
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                if max_lines:
                    return ''.join(f.readlines()[:max_lines])
                return f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
    return None


def extract_script_info(filepath):
    """Extract description and usage from a shell script header."""
    content = read_file_safe(filepath, max_lines=20)
    if not content:
        return None, None
    lines_c = content.split('\n')
    description = []
    usage = None
    in_header = False
    for line in lines_c:
        stripped = line.strip().lstrip('#').strip()
        if stripped.startswith('==='):
            in_header = True
            continue
        if in_header and stripped:
            if stripped.lower().startswith('usage:'):
                usage = stripped
            elif not stripped.startswith('==='):
                description.append(stripped)
    desc_text = ' '.join(description[:3]) if description else 'No description available.'
    return desc_text, usage


def generate_readme(root):
    """Generate the full README.md content."""
    inventory = scan_directory(root)
    tree = build_tree(root)
    now = datetime.now().strftime("%Y-%m-%d")

    # Collect script info
    scripts_dir = root / "scripts"
    scripts_info = []
    if scripts_dir.exists():
        for f in sorted(scripts_dir.iterdir()):
            if f.suffix in ('.sh', '.py') and f.name != 'generate_readme.py':
                desc, usage = extract_script_info(f)
                scripts_info.append({
                    'name': f.name,
                    'desc': desc,
                    'usage': usage,
                    'size': format_size(f.stat().st_size)
                })

    # ── Build README ───────────────────────────────────────────────────────
    readme = []

    # Title & Badges
    readme.append("# EVE-NG CCNA Lab")
    readme.append("")
    readme.append("> Complete CCNA lab deployment on EVE-NG with API troubleshooting, "
                  "Proxmox migration via Terraform/Ansible, and qcow2 image management.")
    readme.append("")

    # Table of Contents
    readme.append("## Table of Contents")
    readme.append("")
    readme.append("- [Overview](#overview)")
    readme.append("- [Project Structure](#project-structure)")
    readme.append("- [Prerequisites](#prerequisites)")
    readme.append("- [Quick Start](#quick-start)")
    readme.append("- [Lab Topology](#lab-topology)")
    readme.append("- [Scripts Reference](#scripts-reference)")
    readme.append("- [qcow2 Image Management](#qcow2-image-management)")
    readme.append("- [EVE-NG API Usage](#eve-ng-api-usage)")
    readme.append("- [Proxmox Deployment](#proxmox-deployment)")
    readme.append("- [Configuration Files](#configuration-files)")
    readme.append("- [Troubleshooting](#troubleshooting)")
    readme.append("- [Known Limitations](#known-limitations)")
    readme.append("- [License](#license)")
    readme.append("")

    # Overview
    readme.append("## Overview")
    readme.append("")
    readme.append("This repository contains everything needed to deploy and manage a CCNA study lab "
                  "on EVE-NG, including:")
    readme.append("")
    readme.append("- **Shell scripts** for automating EVE-NG server administration")
    readme.append("- **qcow2 image optimization** tools for thin-provisioned storage")
    readme.append("- **Terraform/Ansible playbooks** for Proxmox VM deployment")
    readme.append("- **Lab topology** definitions and node configurations")
    readme.append("- **API authentication** and troubleshooting utilities")
    readme.append("- **IOL license management** diagnostics and fixes")
    readme.append("")

    # Project Structure
    readme.append("## Project Structure")
    readme.append("")
    readme.append("```")
    readme.append(tree)
    readme.append("```")
    readme.append("")
    # Directory descriptions
    readme.append("| Directory | Description |")
    readme.append("|-----------|-------------|")
    readme.append("| `scripts/` | Automation shell scripts for EVE-NG management |")
    readme.append("| `configs/` | EVE-NG API examples and DNS configuration |")
    readme.append("| `images/` | Documentation for qcow2 image sourcing and setup |")
    readme.append("| `topology/` | CCNA lab topology definition and node layout |")
    readme.append("| `terraform-ansible/` | Infrastructure-as-Code for Proxmox deployment |")
    readme.append("")

    # Prerequisites
    readme.append("## Prerequisites")
    readme.append("")
    readme.append("- **EVE-NG** Community or Professional (installed on bare metal or VM)")
    readme.append("- **SSH access** to the EVE-NG server (default: `root@10.10.20.204`)")
    readme.append("- **qcow2 images** for Cisco routers/switches (IOL, vIOS, or CSR1000v)")
    readme.append("- **Python 3** (for IOL license generation and this README generator)")
    readme.append("- **Proxmox VE** (optional, for Terraform/Ansible deployment)")
    readme.append("- **Terraform + Ansible** (optional, for automated VM provisioning)")
    readme.append("")

    # Quick Start
    readme.append("## Quick Start")
    readme.append("")
    readme.append("### 1. Clone the Repository")
    readme.append("")
    readme.append("```bash")
    readme.append("git clone https://github.com/jczaldvar71/eve-ng-ccna-lab.git")
    readme.append("cd eve-ng-ccna-lab")
    readme.append("```")
    readme.append("")
    readme.append("### 2. Upload qcow2 Images to EVE-NG")
    readme.append("")
    readme.append("```bash")
    readme.append("cd scripts")
    readme.append("./scp-upload-images.sh 10.10.20.204 /path/to/your/images/")
    readme.append("```")
    readme.append("")
    readme.append("### 3. Fix Permissions")
    readme.append("")
    readme.append("```bash")
    readme.append("ssh root@10.10.20.204 'bash -s' < fix-permissions.sh")
    readme.append("```")
    readme.append("")
    readme.append("### 4. Authenticate with EVE-NG API")
    readme.append("")
    readme.append("```bash")
    readme.append("source eve-ng-api-auth.sh")
    readme.append("```")
    readme.append("")
    readme.append("### 5. Start Lab Nodes")
    readme.append("")
    readme.append("```bash")
    readme.append("./start-lab-nodes.sh 10.10.20.204 7")
    readme.append("```")
    readme.append("")

    # Lab Topology
    readme.append("## Lab Topology")
    readme.append("")
    readme.append("The CCNA lab consists of **7 nodes** configured for comprehensive study:")
    readme.append("")
    readme.append("| Node ID | Name    | Type    | Purpose |")
    readme.append("|---------|---------|---------|---------|")
    readme.append("| 1       | Router1 | Router  | Core routing, OSPF, EIGRP |")
    readme.append("| 2       | Router2 | Router  | Inter-VLAN routing, NAT |")
    readme.append("| 3       | Router3 | Router  | WAN simulation, ACLs |")
    readme.append("| 4       | Switch1 | Switch  | Layer 2 switching, VLANs, STP |")
    readme.append("| 5       | Switch2 | Switch  | Layer 2 switching, EtherChannel |")
    readme.append("| 6       | VPC1    | VPC     | End-host simulation |")
    readme.append("| 7       | VPC2    | VPC     | End-host simulation |")
    readme.append("")
    readme.append("See [`topology/ccna-lab-topology.md`](topology/ccna-lab-topology.md) "
                  "for the full topology diagram and connection details.")
    readme.append("")

    # Scripts Reference
    readme.append("## Scripts Reference")
    readme.append("")
    readme.append("All scripts are located in the `scripts/` directory.")
    readme.append("")

    script_details = {
        'eve-ng-api-auth.sh': {
            'title': 'EVE-NG API Authentication',
            'desc': ('Authenticates with the EVE-NG REST API using cookie-based sessions. '
                     'Exports `EVE_COOKIE` and `EVE_SERVER` environment variables for use '
                     'by other scripts and curl commands.'),
            'usage': [
                'source eve-ng-api-auth.sh',
                '# Then use the exported variables:',
                'curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs'
            ]
        },
        'fix-permissions.sh': {
            'title': 'EVE-NG Permission Fix',
            'desc': ('Fixes file ownership and permissions after SCP uploads or manual changes. '
                     'Uses both the built-in EVE-NG wrapper and manual chmod/chown as fallback.'),
            'usage': [
                './fix-permissions.sh                    # Run on EVE-NG server',
                "ssh root@10.10.20.204 'bash -s' < fix-permissions.sh  # Run remotely"
            ]
        },
        'iol-license-fix.sh': {
            'title': 'IOL License Diagnostic & Fix',
            'desc': ('Diagnoses and fixes the common "AF_UNIX socket failure" error caused by '
                     'incorrect iourc license file configuration. Checks hostname matching, '
                     'file permissions, line endings, and offers key regeneration.'),
            'usage': [
                "ssh root@10.10.20.204 'bash -s' < iol-license-fix.sh"
            ]
        },
        'qcow2-optimize.sh': {
            'title': 'qcow2 Image Optimization',
            'desc': ('Analyzes qcow2 images for optimization opportunities including thin '
                     'provisioning, compression, and deduplication. Optionally converts images '
                     'to compat 1.1 format with preallocation=off.'),
            'usage': [
                './qcow2-optimize.sh /path/to/images          # Analyze only',
                './qcow2-optimize.sh /path/to/images --convert # Analyze + convert'
            ]
        },
        'scp-upload-images.sh': {
            'title': 'SCP Image Upload',
            'desc': ('Uploads qcow2 images to the correct EVE-NG directory structure via SCP. '
                     'Automatically creates the required directory layout and renames images '
                     'to `virtioa.qcow2` per EVE-NG conventions.'),
            'usage': [
                './scp-upload-images.sh 10.10.20.204 /path/to/images/'
            ]
        },
        'start-lab-nodes.sh': {
            'title': 'Lab Node Startup (SSH)',
            'desc': ('Starts all nodes in the CCNA lab via SSH using the EVE-NG unl_wrapper. '
                     'Provides real-time feedback and error messages for each node.'),
            'usage': [
                './start-lab-nodes.sh 10.10.20.204 7'
            ]
        }
    }

    for script_name, info in script_details.items():
        readme.append(f"### `{script_name}` — {info['title']}")
        readme.append("")
        readme.append(info['desc'])
        readme.append("")
        readme.append("```bash")
        for line in info['usage']:
            readme.append(line)
        readme.append("```")
        readme.append("")

    # qcow2 Image Management
    readme.append("## qcow2 Image Management")
    readme.append("")
    readme.append("### Image Directory Structure on EVE-NG")
    readme.append("")
    readme.append("EVE-NG expects qcow2 images in a specific layout:")
    readme.append("")
    readme.append("```")
    readme.append("/opt/unetlab/addons/qemu/")
    readme.append("├── vios-adventerprisek9-m.spa.159-3.m6/")
    readme.append("│   └── virtioa.qcow2")
    readme.append("├── viosl2-adventerprisek9-m.ssa.high_iron_20200929/")
    readme.append("│   └── virtioa.qcow2")
    readme.append("└── csr1000v-universalk9.17.03.06/")
    readme.append("    └── virtioa.qcow2")
    readme.append("```")
    readme.append("")
    readme.append("### Optimization for Proxmox / Thin Provisioning")
    readme.append("")
    readme.append("When migrating to Proxmox, optimize images for space efficiency:")
    readme.append("")
    readme.append("```bash")
    readme.append("# Analyze current images")
    readme.append("./scripts/qcow2-optimize.sh /path/to/images")
    readme.append("")
    readme.append("# Convert to thin-provisioned format (compat 1.1, preallocation=off)")
    readme.append("./scripts/qcow2-optimize.sh /path/to/images --convert")
    readme.append("```")
    readme.append("")
    readme.append("The optimization script will:")
    readme.append("- Report virtual vs actual disk size for each image")
    readme.append("- Identify images that can benefit from compression")
    readme.append("- Detect duplicate images via SHA256 hashing")
    readme.append("- Convert to thin-provisioned format when `--convert` is specified")
    readme.append("")

    # EVE-NG API Usage
    readme.append("## EVE-NG API Usage")
    readme.append("")
    readme.append("After authenticating with `eve-ng-api-auth.sh`, you can interact with "
                  "the EVE-NG REST API:")
    readme.append("")
    readme.append("```bash")
    readme.append("# Authenticate first")
    readme.append("source scripts/eve-ng-api-auth.sh")
    readme.append("")
    readme.append("# List all labs")
    readme.append("curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs")
    readme.append("")
    readme.append("# Get lab details")
    readme.append("curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs/ccna-lab.unl")
    readme.append("")
    readme.append("# List nodes in a lab")
    readme.append("curl -s -b $COOKIE_FILE http://$EVE_SERVER/api/labs/ccna-lab.unl/nodes")
    readme.append("")
    readme.append("# Start all nodes")
    readme.append("curl -s -b $COOKIE_FILE -X GET http://$EVE_SERVER/api/labs/ccna-lab.unl/nodes/start")
    readme.append("")
    readme.append("# Logout")
    readme.append("curl -s -b $COOKIE_FILE -X DELETE http://$EVE_SERVER/api/auth/login")
    readme.append("```")
    readme.append("")
    readme.append("See [`configs/eve-ng-api-examples.md`](configs/eve-ng-api-examples.md) "
                  "for more API usage examples.")
    readme.append("")

    # Proxmox Deployment
    readme.append("## Proxmox Deployment")
    readme.append("")
    readme.append("This project includes Terraform and Ansible configurations for deploying "
                  "EVE-NG as a VM on Proxmox VE.")
    readme.append("")
    readme.append("### Infrastructure Files")
    readme.append("")
    readme.append("| File | Description |")
    readme.append("|------|-------------|")
    readme.append("| `terraform-ansible/deploy-vm.yml` | Main Ansible playbook for VM deployment |")
    readme.append("| `terraform-ansible/init-proxmox.yml` | Proxmox initialization playbook |")
    readme.append("| `terraform-ansible/remove-gateway.yml` | Gateway removal helper |")
    readme.append("| `terraform-ansible/hosts` | Ansible inventory file |")
    readme.append("| `terraform-ansible/ansible.cfg` | Ansible configuration |")
    readme.append("| `terraform-ansible/group_vars/` | Group variables for Ansible |")
    readme.append("")
    readme.append("### Deployment Steps")
    readme.append("")
    readme.append("```bash")
    readme.append("cd terraform-ansible")
    readme.append("")
    readme.append("# 1. Update inventory with your Proxmox host")
    readme.append("vim hosts")
    readme.append("")
    readme.append("# 2. Configure group variables")
    readme.append("vim group_vars/all.yml")
    readme.append("")
    readme.append("# 3. Initialize Proxmox environment")
    readme.append("ansible-playbook -i hosts init-proxmox.yml")
    readme.append("")
    readme.append("# 4. Deploy the EVE-NG VM")
    readme.append("ansible-playbook -i hosts deploy-vm.yml")
    readme.append("```")
    readme.append("")
    readme.append("See [`terraform-ansible/Readme.md`](terraform-ansible/Readme.md) "
                  "for detailed deployment instructions.")
    readme.append("")

    # Configuration Files
    readme.append("## Configuration Files")
    readme.append("")
    readme.append("| File | Description |")
    readme.append("|------|-------------|")
    readme.append("| `configs/eve-ng-api-examples.md` | Comprehensive EVE-NG API usage examples |")
    readme.append("| `configs/pihole-dns.conf` | Pi-hole DNS configuration for lab name resolution |")
    readme.append("")

    # Troubleshooting
    readme.append("## Troubleshooting")
    readme.append("")
    readme.append("### IOL \"AF_UNIX socket failure\" Error")
    readme.append("")
    readme.append("This is the most common IOL issue, caused by license file problems:")
    readme.append("")
    readme.append("```bash")
    readme.append("# Run the diagnostic script")
    readme.append("ssh root@10.10.20.204 'bash -s' < scripts/iol-license-fix.sh")
    readme.append("```")
    readme.append("")
    readme.append("Common causes:")
    readme.append("- Hostname mismatch between server and license file")
    readme.append("- Windows line endings (CRLF) in the iourc file")
    readme.append("- Wrong filename (`.iourc` instead of `iourc`)")
    readme.append("- Incorrect file permissions")
    readme.append("")
    readme.append("### Permission Errors After Upload")
    readme.append("")
    readme.append("```bash")
    readme.append("# Fix all permissions at once")
    readme.append("ssh root@10.10.20.204 'bash -s' < scripts/fix-permissions.sh")
    readme.append("```")
    readme.append("")
    readme.append("### Nodes Won't Start via API")
    readme.append("")
    readme.append("If the EVE-NG API fails to start nodes, use the SSH-based approach:")
    readme.append("")
    readme.append("```bash")
    readme.append("# Start nodes via SSH (more reliable than API)")
    readme.append("./scripts/start-lab-nodes.sh 10.10.20.204 7")
    readme.append("```")
    readme.append("")

    # Known Limitations
    readme.append("## Known Limitations")
    readme.append("")
    readme.append("- **Vendor images not included**: Due to licensing restrictions, Cisco IOS/IOL "
                  "images are not distributed with this repository. You must supply your own "
                  "properly licensed images.")
    readme.append("- **EVE-NG API reliability**: The REST API can be unreliable for node "
                  "startup operations. The SSH-based `start-lab-nodes.sh` script is recommended "
                  "as a more reliable alternative.")
    readme.append("- **Proxmox-specific**: The Terraform/Ansible deployment targets Proxmox VE. "
                  "Other hypervisors (ESXi, KVM bare-metal) require manual adaptation.")
    readme.append("- **Storage optimization**: qcow2 conversion results may vary depending on "
                  "the source image format and content. Always verify converted images before "
                  "deleting originals.")
    readme.append("")

    # License
    readme.append("## License")
    readme.append("")
    license_file = root / "LICENSE"
    if license_file.exists():
        content = read_file_safe(str(license_file), max_lines=3)
        if content and 'MIT' in content.upper():
            readme.append("This project is licensed under the MIT License — see the "
                          "[LICENSE](LICENSE) file for details.")
        elif content and 'APACHE' in content.upper():
            readme.append("This project is licensed under the Apache License 2.0 — see the "
                          "[LICENSE](LICENSE) file for details.")
        else:
            readme.append("See the [LICENSE](LICENSE) file for details.")
    else:
        readme.append("See the [LICENSE](LICENSE) file for details.")
    readme.append("")

    # Footer
    readme.append("---")
    readme.append("")
    readme.append(f"*Generated by `scripts/generate_readme.py` on {now}*")
    readme.append("")

    return "\n".join(readme)


def main():
    root = get_project_root()
    print(f"Scanning project: {root}")
    print(f"Generating README.md...")

    readme_content = generate_readme(root)

    output_path = root / "README.md"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)

    print(f"README.md written to: {output_path}")
    print(f"Total size: {len(readme_content):,} characters, "
          f"{readme_content.count(chr(10))} lines")


if __name__ == "__main__":
    main()

