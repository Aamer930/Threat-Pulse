# Threat Pulse — Network-Based Mini SOC Lab

A home cybersecurity lab that simulates a Security Operations Center using **Security Onion 2.4**, **Zeek**, and **Suricata** on VMware Workstation. The lab generates real offensive traffic across an isolated virtual network and validates end-to-end detection coverage from attacker to analyst dashboard.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      VMware Host (Windows)                      │
│                                                                 │
│   VMnet3 — Management      192.168.100.0/24                     │
│   VMnet4 — Lab Traffic     10.0.0.0/24  (no DHCP, isolated)    │
│                                                                 │
│  ┌─────────────────┐   attack traffic   ┌───────────────────┐  │
│  │   Kali Linux    │◄──────────────────►│   Ubuntu 22.04    │  │
│  │   (Attacker)    │                    │   (Victim)        │  │
│  │   10.0.0.10     │                    │   10.0.0.20       │  │
│  └────────┬────────┘                    └─────────┬─────────┘  │
│           └──────────────────┬──────────────────-─┘            │
│                              │  all VMnet4 traffic              │
│                              ▼                                  │
│          ┌─────────────────────────────────────┐               │
│          │         Security Onion 2.4           │               │
│          │  ens160 → 192.168.100.50  (VMnet3)  │               │
│          │  ens192 → no IP           (VMnet4)  │               │
│          │  Zeek · Suricata · SOC Web UI        │               │
│          └─────────────────────────────────────┘               │
│                                                                 │
│   Host browser → https://192.168.100.50                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Environment

| Component | Details |
|---|---|
| Hypervisor | VMware Workstation — Windows host, 16 GB RAM |
| SOC Platform | Security Onion 2.4 (EVAL mode, air-gapped ISO install) |
| Detection Stack | Zeek (network metadata) + Suricata (signature IDS) |
| Attacker VM | Kali Linux — `10.0.0.10` on VMnet4 |
| Victim VM | Ubuntu 22.04 Server — `10.0.0.20` on VMnet4 |
| Management IP | Security Onion — `192.168.100.50` on VMnet3 |
| Monitor NIC | `ens192` on VMnet4 — no IP, passive promiscuous mode |

---

## Attack Scenarios

Six offensive scenarios were executed from Kali Linux against the Ubuntu victim. Each attack was verified in both Zeek logs and the Security Onion web interface.

| # | Scenario | Tool | Zeek | Suricata | Result |
|---|---|---|---|---|---|
| 1 | Port and service scan | `nmap` | ✅ | ✅ | Detected |
| 2 | SSH brute force | `hydra` | ✅ | ✅ | Detected |
| 3 | FTP brute force | `hydra` | ✅ | ✅ | Detected |
| 4 | HTTP directory traversal and web probing | `nikto` + `curl` | ✅ | ✅ | Detected |
| 5 | ICMP flood | `hping3` | ✅ | ⚠️ partial | Detected |
| 6 | Reverse shell simulation | `nc` | ✅ | ❌ | Detected via telemetry |

---

## Key Findings

- Zeek confirmed all six attack scenarios through connection metadata and protocol logs, making it the most reliable validation source in the lab.
- Suricata generated high-value alerts for reconnaissance, brute-force, and web exploit activity, with particularly strong coverage for Nmap, Hydra, and Nikto traffic.
- The successful Netcat session on `4444/tcp` was clearly visible in Zeek (`conn_state: SF`, `duration: 94.84s`) but did not trigger a dedicated Suricata signature — a realistic SOC gap that highlights the need for telemetry-driven hunting alongside alert-based triage.
- Separating management traffic (VMnet3) from monitored lab traffic (VMnet4) allowed Security Onion to passively observe attacker-to-victim sessions without any interference from administration activity.

---

## Project Phases

| Phase | Description | Status |
|---|---|---|
| 1 | Architecture and lab design | ✅ Complete |
| 2 | VM provisioning and network setup | ✅ Complete |
| 3 | Security Onion 2.4 deployment | ✅ Complete |
| 4 | Zeek and Suricata verification | ✅ Complete |
| 5 | Attack simulation | ✅ Complete |
| 6 | Detection analysis | ✅ Complete |
| 7 | Documentation and reporting | ✅ Complete |
| 8 | Final packaging | ✅ Complete |

---

## Repository Structure

```
Threat Pulse/
├── README.md
├── docs/
│   ├── architecture/
│   │   └── topology.md               # Network diagram and design decisions
│   ├── setup/
│   │   ├── security-onion-setup.md   # Security Onion deployment notes
│   │   ├── kali-setup.md             # Kali configuration and tooling
│   │   ├── ubuntu-setup.md           # Ubuntu victim configuration
│   │   └── log-paths.md              # Zeek and Suricata evidence paths
│   ├── attacks/
│   │   ├── attack-plan.md            # Attack scenario definitions
│   │   └── attack-log.md             # Timestamped execution record
│   ├── analysis/
│   │   ├── zeek-findings.md          # Zeek evidence per scenario
│   │   ├── suricata-alerts.md        # Suricata alert breakdown
│   │   └── detections-summary.md     # Consolidated detection matrix
│   └── report/
│       └── final-report.md           # Full written report
├── configs/
│   ├── suricata/
│   │   └── custom.rules
│   └── zeek/
│       └── local.zeek
├── screenshots/
│   ├── setup/
│   ├── alerts/
│   └── dashboards/
└── exports/
    ├── pcaps/
    └── logs/
```

---

## Documentation

- [Lab Topology](docs/architecture/topology.md)
- [Security Onion Setup](docs/setup/security-onion-setup.md)
- [Kali Linux Setup](docs/setup/kali-setup.md)
- [Ubuntu Victim Setup](docs/setup/ubuntu-setup.md)
- [Log Paths Reference](docs/setup/log-paths.md)
- [Attack Plan](docs/attacks/attack-plan.md)
- [Attack Log](docs/attacks/attack-log.md)
- [Zeek Findings](docs/analysis/zeek-findings.md)
- [Suricata Alerts](docs/analysis/suricata-alerts.md)
- [Detection Summary](docs/analysis/detections-summary.md)
- [Final Report](docs/report/final-report.md)
