# Lab Network Topology

## Overview

This lab simulates a mini Security Operations Center using three virtual machines on VMware Workstation. Security Onion passively monitors all traffic between the Kali attacker and Ubuntu victim by listening on the isolated lab network in promiscuous mode, while the Windows host reaches the web interface over a separate management network.

## Network Diagram

```text
+------------------------------------------------------------------+
|                     VMware Host (Windows)                        |
|                                                                  |
|   VMnet3 = Management network   192.168.100.0/24                 |
|   VMnet4 = Lab traffic network  10.0.0.0/24                      |
|                                                                  |
|   Kali Linux                             Ubuntu 22.04            |
|   Attacker                               Victim                  |
|   10.0.0.10                              10.0.0.20               |
|      \                                      /                    |
|       \__________ attack traffic __________/                     |
|                         |                                        |
|                         v                                        |
|                 Security Onion 2.4                               |
|                 ens160 -> 192.168.100.50 on VMnet3               |
|                 ens192 -> no IP on VMnet4                        |
|                 Zeek + Suricata + SOC Web UI                     |
|                                                                  |
|   Host browser -> https://192.168.100.50                         |
+------------------------------------------------------------------+
```

## Virtual Machine Specifications

| VM | OS | RAM | CPUs | Disk | Networks |
|---|---|---|---|---|---|
| Security Onion | Security Onion 2.4 | 10 GB | 4 cores | 100 GB | VMnet3 management + VMnet4 monitor |
| Kali Linux | Kali Linux | 2 GB | 2 cores | 40 GB | VMnet4 only |
| Ubuntu Victim | Ubuntu 22.04 Server | 2 GB | 2 cores | 30 GB | VMnet4 only |

## VMware Virtual Network Configuration

| VMnet | Type | DHCP | Subnet | Purpose |
|---|---|---|---|---|
| VMnet3 | Host-only | Enabled or host-managed | `192.168.100.0/24` | Host access to the Security Onion web UI |
| VMnet4 | Host-only | Disabled | `10.0.0.0/24` | Isolated lab traffic between Kali and Ubuntu |

## IP Address Summary

| Role | Hostname | IP Address | Network |
|---|---|---|---|
| Attacker | Kali | `10.0.0.10` | VMnet4 |
| Victim | Ubuntu | `10.0.0.20` | VMnet4 |
| SOC management | Security Onion | `192.168.100.50` | VMnet3 |
| SOC monitor | Security Onion | no IP | VMnet4 |

## Design Decisions

### Why isolate VMnet4?

The attack traffic stays fully inside VMware, so scans, brute force attempts, flooding, and reverse-shell simulations do not touch the real LAN.

### Why no IP on `ens192`?

The monitor NIC should only sniff traffic. Leaving it without an IP keeps it passive and avoids accidental routing or direct communication on the monitored segment.

### Why separate management and lab networks?

The host needs stable browser access to Security Onion without interfering with the traffic being inspected. Splitting management from monitored traffic matches how many real SOC sensor deployments are designed.

### Why Security Onion on the same lab segment as the attack traffic?

This makes Zeek and Suricata observe the exact attacker-to-victim packets that matter, while the management interface stays separate for administration and investigation.

---

## Related Documents

- [Security Onion Setup](../setup/security-onion-setup.md)
- [Kali Setup](../setup/kali-setup.md)
- [Ubuntu Setup](../setup/ubuntu-setup.md)
- [Final Report](../report/final-report.md)
