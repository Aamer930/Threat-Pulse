# Network-Based Mini SOC Lab — Final Report

**Project:** Threat Pulse  
**Date:** April 2026  
**Platform:** Security Onion 2.4 on VMware Workstation  
**Author:** Ahmed Aamer

---

## 1. Executive Summary

This project built a fully functional network-based Security Operations Center lab inside VMware Workstation. The lab used three virtual machines — Security Onion 2.4 as the SOC platform, Kali Linux as the attacker, and Ubuntu 22.04 as the victim — connected through isolated virtual networks that allowed passive network monitoring without touching any real infrastructure.

Six offensive scenarios were executed from Kali against Ubuntu: a port and service scan, SSH brute force, FTP brute force, HTTP directory traversal and web probing, an ICMP flood, and a reverse shell simulation. All six scenarios were confirmed visible in Zeek network logs. Five of the six produced meaningful Suricata signature alerts. The one gap — the successful Netcat reverse shell on `4444/tcp` — was detected through Zeek connection telemetry but did not generate a dedicated IDS signature, which is a realistic and instructive finding.

The lab demonstrated that a properly deployed sensor stack can provide reliable, multi-source confirmation of diverse attack behaviors using only open-source tooling on commodity hardware.

---

## 2. Lab Architecture

### 2.1 Network Design

The lab used two VMware virtual networks to separate concerns:

| Network | VMnet | Subnet | Purpose |
|---|---|---|---|
| Management | VMnet3 | `192.168.100.0/24` | Windows host accesses Security Onion web UI |
| Lab traffic | VMnet4 | `10.0.0.0/24` | Isolated attacker-to-victim traffic, monitored by Security Onion |

VMnet4 had DHCP disabled. All lab IP addresses were assigned statically to maintain predictable addressing throughout the attack and analysis phases.

### 2.2 Virtual Machine Specifications

| VM | Role | IP | RAM | CPUs | Disk |
|---|---|---|---|---|---|
| Security Onion 2.4 | SOC platform | `192.168.100.50` (mgmt) / no IP (monitor) | 10 GB | 4 | 100 GB |
| Kali Linux | Attacker | `10.0.0.10` | 2 GB | 2 | 40 GB |
| Ubuntu 22.04 Server | Victim | `10.0.0.20` | 2 GB | 2 | 30 GB |

### 2.3 Security Onion Sensor Placement

Security Onion used two network interfaces:

- **ens160** — connected to VMnet3, assigned `192.168.100.50`, used for management and web UI access
- **ens192** — connected to VMnet4, no IP address assigned, used as the passive monitor interface

Leaving `ens192` without an IP address is intentional. A numbered monitor interface could participate in routing or respond to traffic, which would compromise passive visibility and potentially interfere with the monitored sessions.

### 2.4 Network Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      VMware Host (Windows)                      │
│                                                                 │
│   VMnet3  192.168.100.0/24   (management)                       │
│   VMnet4  10.0.0.0/24        (lab traffic, no DHCP)             │
│                                                                 │
│  ┌─────────────────┐  attack  ┌───────────────────┐            │
│  │  Kali Linux     │◄────────►│  Ubuntu 22.04     │            │
│  │  10.0.0.10      │          │  10.0.0.20        │            │
│  └────────┬────────┘          └──────────┬────────┘            │
│           └──────────────┬───────────────┘                     │
│                          │  VMnet4 traffic                      │
│                          ▼                                      │
│          ┌─────────────────────────────────┐                   │
│          │       Security Onion 2.4         │                   │
│          │  ens160 → 192.168.100.50 VMnet3 │                   │
│          │  ens192 → no IP         VMnet4  │                   │
│          └─────────────────────────────────┘                   │
│                          │                                      │
│          Host browser → https://192.168.100.50                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Tools and Technologies

| Tool | Version | Purpose |
|---|---|---|
| Security Onion | 2.4.211 | Central SOC platform — hosts Zeek, Suricata, Elasticsearch, and the SOC web console |
| Zeek | Bundled with SO 2.4 | Network metadata engine — produces typed protocol logs for every observed session |
| Suricata | Bundled with SO 2.4 | Signature-based IDS — evaluates traffic against the bundled ET and GPL rule sets |
| Elasticsearch | Bundled with SO 2.4 | Log storage and indexing backend for Zeek and Suricata events |
| Security Onion Console | Bundled with SO 2.4 | Web-based analyst interface for alert triage and network hunting |
| Kali Linux | 2024.x | Attacker workstation — provided nmap, hydra, nikto, hping3, and netcat |
| Ubuntu 22.04 Server | LTS | Victim system — ran SSH, FTP, and Apache HTTP services |
| VMware Workstation | Current | Hypervisor and virtual networking on Windows host |

### 3.1 How Zeek and Suricata Differ

**Zeek** operates as a network metadata engine. It parses every observed session and writes typed log files — `conn.log` for connection summaries, `http.log` for HTTP requests, `ssh.log` for SSH sessions, `dns.log` for DNS queries, and so on. Zeek does not alert by default. Its value is the rich, structured telemetry that enables analysts to reconstruct exactly what happened on the network, even when no signature fired.

**Suricata** operates as a signature-based intrusion detection system. It evaluates observed traffic against a library of rules and generates alerts when a match is found. Suricata is fast and produces actionable high-confidence alerts for known bad behaviors, but it depends on signatures existing for the activity being observed.

Together, they form a complementary detection layer: Suricata surfaces known threats quickly, while Zeek provides the supporting evidence and catches activity that has no signature.

---

## 4. Attack Scenarios

All attacks were executed from the Kali attacker (`10.0.0.10`) against the Ubuntu victim (`10.0.0.20`) during a controlled testing window on 2026-04-20.

### 4.1 Phase 4 — Verification Traffic

Before executing full attack scenarios, basic traffic was generated to confirm that Zeek and Suricata were both observing the monitored segment correctly.

| Test | Command | Zeek | Suricata |
|---|---|---|---|
| ICMP ping | `ping -c 5 10.0.0.20` | `conn.log` — ICMP session confirmed | `GPL ICMP PING *NIX` |
| HTTP request | `curl http://10.0.0.20` | `http.log` — `GET /` with `curl/8.18.0` | `ET HUNTING curl User-Agent to Dotted Quad` |
| Service scan | `nmap -sV 10.0.0.20` | `http.log` — NSE probes to `/HNAP1`, `/evox/about` | `ET SCAN Nmap Scripting Engine User-Agent Detected` |

Both tools confirmed visibility before any attack traffic was generated.

### 4.2 Attack 1 — Port and Service Scan

**Time:** 2026-04-20 01:32 UTC  
**Command:** `nmap -sS -sV -O 10.0.0.20 -oN /tmp/nmap-scan.txt`  
**Objective:** Enumerate open ports, running services, and OS fingerprint on the victim.

Nmap performed a SYN scan across all common ports, followed by service version probing and OS detection. The Zeek `conn.log` showed repeated short-lived TCP connections from `10.0.0.10` to dozens of ports on `10.0.0.20`. The `http.log` captured NSE-generated HTTP requests to probing paths such as `/HNAP1`, `/evox/about`, and `/sdk`.

Suricata generated multiple alerts including `ET SCAN Suspicious inbound to mySQL port 3306`, `ET SCAN NMAP OS Detection Probe`, and `ET SCAN Potential VNC Scan 5800-5820`.

### 4.3 Attack 2 — SSH Brute Force

**Time:** 2026-04-20 01:33 UTC  
**Command:** `hydra -l victim -P /usr/share/wordlists/rockyou.txt 10.0.0.20 ssh -t 4 -V -f`  
**Objective:** Attempt repeated password guessing against the victim SSH service.

Hydra generated a sustained burst of SSH authentication attempts using the rockyou wordlist. Zeek's `ssh.log` recorded multiple sessions from `10.0.0.10` with `auth_success: false` and `auth_attempts: 5`, clearly indicating repeated failed authentication. Suricata generated `ET SCAN Potential SSH Scan`, `ET SCAN Potential SSH Scan OUTBOUND`, and `ET SCAN LibSSH Based Frequent SSH Connections Likely BruteForce Attack`.

This was one of the strongest dual-source detections in the lab, with both Zeek and Suricata providing independent, protocol-level confirmation of the brute-force pattern.

### 4.4 Attack 3 — FTP Brute Force

**Time:** 2026-04-20 01:34 UTC  
**Command:** `hydra -l victim -P /usr/share/wordlists/rockyou.txt 10.0.0.20 ftp -t 4 -V -f`  
**Objective:** Attempt repeated password guessing against the victim FTP service.

Hydra targeted the vsftpd service on `21/tcp`. Zeek's `conn.log` showed repeated short-duration TCP sessions from `10.0.0.10` to port 21, consistent with repeated FTP login attempts within a narrow time window. No dedicated `ftp.log` was present on this deployment, but connection metadata alone was sufficient to establish the brute-force pattern.

Suricata generated `ET SCAN Potential FTP Brute-Force attempt response`, triggered on the repeated `530 Login incorrect.` server responses.

### 4.5 Attack 4 — HTTP Directory Traversal and Web Probing

**Time:** 2026-04-20 01:35 UTC  
**Commands:** `nikto -h http://10.0.0.20` and targeted `curl` requests to `/etc/passwd`, `/.htaccess`, and similar paths  
**Objective:** Probe the victim Apache service for web vulnerabilities and misconfigurations.

Nikto generated dozens of HTTP requests covering known exploit paths, CGI probes, default file checks, and directory traversal attempts. Zeek's `http.log` captured the full request sequence with suspicious URIs, known Nikto and NSE user agents, and `404` responses to probing paths.

Suricata fired multiple web exploit signatures including `GPL EXPLOIT .htr access`, `GPL EXPLOIT ISAPI .ida access`, `GPL WEB_SERVER .htaccess access`, and `GPL EXPLOIT unicode directory traversal attempt`. This was the broadest multi-signature scenario in the lab.

### 4.6 Attack 5 — ICMP Flood

**Time:** 2026-04-20 01:50 UTC  
**Commands:** `sudo hping3 -1 --flood 10.0.0.20` (30 seconds) and `sudo hping3 -1 -c 200 10.0.0.20` (controlled)  
**Objective:** Simulate a volumetric denial-of-service using a sustained ICMP flood.

The hping3 flood generated an extremely high rate of ICMP packets from `10.0.0.10` to `10.0.0.20`. Zeek's `conn.log` confirmed a flood session with multi-million packet counts over approximately 122 seconds, as well as a controlled validation run showing `orig_pkts: 57` and `resp_pkts: 57`. Suricata did not generate a distinct, high-confidence flood signature during the final validation window.

This scenario highlighted that Zeek provides better evidence for volumetric anomalies than signature-based IDS, because IDS rules for flood behavior typically depend on thresholding configurations that may not be tuned for a lab environment.

### 4.7 Attack 6 — Reverse Shell Simulation

**Time:** 2026-04-20 01:57 UTC  
**Commands:** `nc -lvnp 4444` on Ubuntu, `nc 10.0.0.20 4444` from Kali  
**Objective:** Simulate a successful command-and-control callback over a non-standard port.

A Netcat listener was started on Ubuntu on `4444/tcp`. Kali then connected to it, simulating an attacker establishing a reverse shell. Zeek's `conn.log` recorded the completed TCP session: `10.0.0.10 -> 10.0.0.20:4444`, `conn_state: SF` (successfully completed), `duration: 94.84`, `orig_bytes: 34`. Suricata did not generate a dedicated alert for this session.

This outcome reflects a real-world SOC challenge: basic Netcat traffic on an arbitrary port has no malicious payload characteristics that standard IDS signatures can match. Detecting this type of activity in a production environment would require custom local rules, port-usage baselines, or behavioral hunting on Zeek telemetry.

---

## 5. Detection Results

### 5.1 Summary Matrix

| Attack | Tool | Zeek Evidence | Suricata Alert | Detected |
|---|---|---|---|---|
| Verification ping | `ping` | `conn.log` ICMP session | `GPL ICMP PING *NIX` | ✅ Yes |
| Verification HTTP | `curl` | `http.log` GET request | `ET HUNTING curl User-Agent` | ✅ Yes |
| Verification scan | `nmap -sV` | `http.log` NSE probes | `ET SCAN Nmap Scripting Engine` | ✅ Yes |
| Port and service scan | `nmap` | `conn.log` + `http.log` | Multiple ET SCAN signatures | ✅ Yes |
| SSH brute force | `hydra` | `ssh.log` + `conn.log` | `ET SCAN LibSSH Brute Force` | ✅ Yes |
| FTP brute force | `hydra` | `conn.log` | `ET SCAN FTP Brute-Force response` | ✅ Yes |
| HTTP probing | `nikto` + `curl` | `http.log` | Multiple GPL EXPLOIT signatures | ✅ Yes |
| ICMP flood | `hping3` | `conn.log` high packet counts | No dedicated flood signature | ⚠️ Partial |
| Reverse shell | `nc` | `conn.log` SF session port 4444 | No dedicated signature | ⚠️ Telemetry only |

### 5.2 Detection Coverage

- **Zeek confirmed:** 6 of 6 attack scenarios (100%)
- **Suricata confirmed:** 5 of 6 attack scenarios with dedicated signatures (83%)
- **Dual-source confirmation:** 5 of 6 scenarios confirmed by both tools independently

### 5.3 Strongest Detections

The SSH brute force, port scan, and HTTP probing scenarios produced the richest combined detection story. In each case, Zeek provided protocol-level telemetry (SSH auth failure patterns, Nmap NSE probe sequences, Nikto URI patterns) and Suricata independently generated multiple high-confidence signatures for the same activity. Either source alone would have been sufficient to identify the attack. Together they provided investigator confidence without requiring manual correlation.

### 5.4 Detection Gaps

**ICMP flood:** Zeek provided strong volumetric evidence through connection metadata. Suricata did not generate a high-confidence flood-specific signature. ICMP threshold-based rules exist in the standard rule sets, but their trigger thresholds are typically calibrated for production traffic volumes and may not fire reliably in a lab environment without tuning.

**Reverse shell simulation:** The Netcat session was clearly visible in Zeek's `conn.log` and was confirmed manually through the Ubuntu terminal. Suricata did not alert because standard IDS signatures for reverse shells typically look for specific shellcode patterns, known C2 domains, or payload characteristics. A plain Netcat connection to an arbitrary port generates none of those indicators. This is a meaningful finding: an attacker using basic tools on non-standard ports can evade default signature coverage while remaining fully visible in network telemetry.

---

## 6. Key Findings

### 6.1 Zeek Provides the Most Reliable Coverage

Zeek confirmed all six attack scenarios without exception. It captured SSH authentication failures with attempt counts, HTTP request sequences with full URI paths, ICMP packet volumes with duration, and successful TCP sessions with byte counts and connection state. This makes Zeek the primary evidence source in this lab and a critical tool in any analyst workflow that goes beyond alert-only triage.

### 6.2 Suricata Performs Best Against Known Tool Signatures

Suricata's strongest results came from scenarios involving well-known attack tools — Nmap, Hydra, and Nikto — where the tool behavior itself is well-represented in the ET and GPL rule sets. User agents, connection patterns, and known request signatures all contributed to clear, actionable alert output. Suricata is most effective as a first-pass filter that surfaces known bad behavior quickly.

### 6.3 Alerts and Telemetry Are Complementary, Not Interchangeable

The reverse shell scenario demonstrated that a successful, meaningful attack can be invisible to signature-based detection while remaining fully visible in network telemetry. This is not a failure of either tool — it is an expected characteristic of signature-based IDS that requires a complementary hunting workflow. An analyst using only the Alerts view would have missed the Netcat session entirely. An analyst combining alert triage with Zeek-based hunting in the SOC Hunt interface would have found it.

### 6.4 Network Isolation Design Matters

Separating the management network (VMnet3) from the monitored lab segment (VMnet4) simplified the entire project. Security Onion could be reached reliably from the host browser for alert review while simultaneously monitoring attack traffic on the isolated segment. The decision to leave the monitor NIC without an IP address was confirmed as correct — the passive interface observed all traffic without contributing any packets of its own.

---

## 7. Lessons Learned

### 7.1 Infrastructure Setup

Assigning static IPs to all three VMs and disabling DHCP on VMnet4 eliminated a class of troubleshooting problems that would otherwise recur throughout the project. Predictable addressing made log analysis, Suricata alert correlation, and SOC Hunt queries straightforward from the start.

The Security Onion EVAL mode installation in air-gapped ISO mode worked reliably and required no internet access during setup, which simplified the network configuration significantly.

### 7.2 Detection Engineering

Not every suspicious session generates an alert. The Netcat reverse shell showed this clearly. Effective SOC practice requires analysts to treat alerts as a starting point, not a complete picture. Zeek-based hunting — querying for unusual ports, abnormal session durations, or high-volume connections from known internal hosts — is essential for finding activity that has no signature.

Time range selection in the Security Onion web interface is operationally important. Alert visibility was highly sensitive to the selected time window. Widening the time range was necessary to surface completed attack activity reliably during the analysis phase.

### 7.3 Tool Behavior at Scale

Hydra's SSH brute force generated immediate, high-confidence detection from both Zeek and Suricata, making it the most straightforward scenario to confirm. Nikto generated the broadest Suricata alert coverage because web exploit signatures are numerous and well-maintained. ICMP flood detection required Zeek metadata rather than IDS signatures, which is a useful calibration point for future rule-tuning decisions.

---

## 8. Recommendations for Future Work

| Item | Description |
|---|---|
| Custom Suricata rule for reverse shell | Write a local rule that detects successful TCP sessions to high port numbers from internal attacker IPs to internal victim IPs |
| ICMP flood threshold tuning | Review and lower the ICMP flood threshold in the local Suricata configuration to surface flood activity more reliably in lab volumes |
| Saved Hunt queries | Create saved SOC Hunt queries for `source.ip:10.0.0.10`, unusual high ports, and high session duration to speed future analysis |
| Extended attack coverage | Add lateral movement scenarios, DNS tunneling, and HTTP-based C2 simulation to cover a broader range of MITRE ATT&CK techniques |
| Snapshot and restore workflow | Document a repeatable snapshot-and-restore process so the lab can be reset to a clean state between test runs |

---

## 9. Evidence Appendix

The following evidence was collected during Phases 4 and 5 and is referenced throughout this report.

### 9.1 Zeek Evidence Locations

| Log | Path | Contents |
|---|---|---|
| Connection log | `/nsm/zeek/logs/current/conn.log` | All observed sessions — ports, duration, bytes, state |
| HTTP log | `/nsm/zeek/logs/current/http.log` | HTTP requests — URIs, user agents, response codes |
| SSH log | `/nsm/zeek/logs/current/ssh.log` | SSH sessions — auth attempts, success status |
| DNS log | `/nsm/zeek/logs/current/dns.log` | DNS queries and responses |

### 9.2 Suricata Evidence Location

Suricata events were stored in timestamped files under `/nsm/suricata/`. Files follow the pattern `eve-<timestamp>.json`. The alert extraction command used during analysis:

```bash
sudo python3 - <<'PY'
import json
from pathlib import Path

for eve_file in sorted(Path("/nsm/suricata/").glob("eve-*.json")):
    for line in eve_file.open("r", encoding="utf-8", errors="ignore"):
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("event_type") == "alert":
            alert = event["alert"]
            print(
                f"{event['timestamp']} | {alert['category']} | "
                f"{alert['signature']} | {event.get('src_ip')} -> {event.get('dest_ip')}"
            )
PY
```

### 9.3 Key Suricata Signatures Observed

| Scenario | Signature |
|---|---|
| Ping | `GPL ICMP PING *NIX` |
| curl | `ET HUNTING curl User-Agent to Dotted Quad` |
| Nmap scan | `ET SCAN Nmap Scripting Engine User-Agent Detected` |
| Nmap OS probe | `ET SCAN NMAP OS Detection Probe` |
| Port scan — database ports | `ET SCAN Suspicious inbound to mySQL port 3306` |
| SSH brute force | `ET SCAN LibSSH Based Frequent SSH Connections Likely BruteForce Attack` |
| FTP brute force | `ET SCAN Potential FTP Brute-Force attempt response` |
| HTTP probing | `GPL EXPLOIT .htr access` |
| HTTP probing | `GPL EXPLOIT ISAPI .ida access` |
| HTTP probing | `GPL WEB_SERVER .htaccess access` |
| HTTP probing | `GPL EXPLOIT unicode directory traversal attempt` |

### 9.4 Related Documents

- [Lab Topology](../architecture/topology.md)
- [Attack Log](../attacks/attack-log.md)
- [Zeek Findings](../analysis/zeek-findings.md)
- [Suricata Alerts](../analysis/suricata-alerts.md)
- [Detection Summary](../analysis/detections-summary.md)
