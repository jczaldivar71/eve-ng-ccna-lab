# CCNA Lab Topology — Detailed Documentation

## Network Diagram


                         ┌──────────────────┐
                         │     Router1      │
                         │  (Core/Gateway)  │
                         │                  │
                         │  Gi0/0: WAN      │
                         │  Gi0/1: → R2     │
                         │  Gi0/2: → R3     │
                         └────┬────────┬────┘
                              │        │
                     ┌─────────┘        └─────────┐
                     │                             │
              ┌──────┴──────┐              ┌──────┴──────┐
              │   Router2   │              │   Router3   │
              │ (Dist Left) │              │ (Dist Right)│
              │             │              │             │
              │ Gi0/0: → R1 │              │ Gi0/0: → R1 │
              │ Gi0/1: → S1 │              │ Gi0/1: → S2 │
              └──────┬──────┘              └──────┬──────┘
                     │                             │
              ┌──────┴──────┐              ┌──────┴──────┐
              │   Switch1   │              │   Switch2   │
              │ (Acc Left)  │              │ (Acc Right) │
              │             │              │             │
              │ Gi0/0: → R2 │              │ Gi0/0: → R3 │
              │ Gi0/1: → V1 │              │ Gi0/1: → V2 │
              └──────┬──────┘              └──────┴──────┘
                     │                             │
              ┌──────┴──────┐              ┌──────┴──────┐
              │    VPC1     │              │    VPC2     │
              │ (End Host)  │              │ (End Host)  │
              │             │              │             │
              │  e0: → S1   │              │  e0: → S2   │
              └─────────────┘              └─────────────┘


## Node Specifications

### Routers (Router1, Router2, Router3)

| Parameter | Value |
|-----------|-------|
| Platform | Cisco vIOS / IOL |
| Image | ios-adventerprisek9-m.spa.159-3.m2.qcow2 |
| RAM | 512 MB |
| vCPU | 1 |
| Disk | 2 GiB virtual (112 MiB actual) |
| Console | Telnet |
| IOS Version | 15.9(3)M2 |

### Switches (Switch1, Switch2)

| Parameter | Value |
|-----------|-------|
| Platform | Cisco vIOS L2 / IOL L2 |
| Image | ios-adventerprisek9-m.spa.159-3.m2.qcow2 |
| RAM | 512 MB |
| vCPU | 1 |
| Disk | 2 GiB virtual (112 MiB actual) |
| Console | Telnet |
| IOS Version | 15.9(3)M2 |

### Virtual PCs (VPC1, VPC2)

| Parameter | Value |
|-----------|-------|
| Platform | VPCS (built-in) |
| RAM | 64 MB |
| vCPU | 1 |
| Console | Telnet |

## Connection Matrix

| Source | Interface | Destination | Interface | Link Type |
|--------|-----------|-------------|-----------|-----------|
| Router1 | Gi0/0 | WAN/Management | - | Management |
| Router1 | Gi0/1 | Router2 | Gi0/0 | Point-to-Point |
| Router1 | Gi0/2 | Router3 | Gi0/0 | Point-to-Point |
| Router2 | Gi0/1 | Switch1 | Gi0/0 | Trunk |
| Router3 | Gi0/1 | Switch2 | Gi0/0 | Trunk |
| Switch1 | Gi0/1 | VPC1 | e0 | Access |
| Switch2 | Gi0/1 | VPC2 | e0 | Access |

## IP Addressing Scheme (Suggested)

| Network | Subnet | Purpose |
|---------|--------|---------|
| 10.10.10.0/30 | R1 ↔ R2 Link | Point-to-Point |
| 10.10.20.0/30 | R1 ↔ R3 Link | Point-to-Point |
| 192.168.10.0/24 | VLAN 10 (Left) | VPC1 Subnet |
| 192.168.20.0/24 | VLAN 20 (Right) | VPC2 Subnet |
| 10.10.20.204/24 | Management | EVE-NG Server |

## CCNA Topics Covered

This topology supports practicing the following CCNA exam topics:

- **Routing**: Static routes, OSPF, EIGRP, inter-VLAN routing
- **Switching**: VLANs, trunking, STP, EtherChannel
- **IP Addressing**: Subnetting, DHCP, NAT/PAT
- **Security**: ACLs, port security, SSH configuration
- **Network Services**: DNS, NTP, SNMP, Syslog
- **Troubleshooting**: Connectivity issues, routing problems, VLAN misconfigurations

## EVE-NG Server Details

| Parameter | Value |
|-----------|-------|
| Server IP | 10.10.20.204 |
| Web UI | http://10.10.20.204 or http://eve-ng |
| SSH | ssh root@10.10.20.204 |
| API | http://10.10.20.204/api/ |
| Lab File | /opt/unetlab/labs/ccna-lab.unl |
| Images Path | /opt/unetlab/addons/qemu/ |
