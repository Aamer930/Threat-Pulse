# Suricata Alerts

## Scope

Track Suricata signatures, categories, and alert timing for each verification step and attack.

## Alert Extraction Command

```bash
sudo python3 - <<'PY'
import json
from pathlib import Path

eve = Path("/nsm/suricata/eve.json")
for line in eve.open("r", encoding="utf-8", errors="ignore"):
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

## Phase 4 Verification Alerts

| Time | Trigger | Category | Signature | Source -> Destination | Notes |
|---|---|---|---|---|---|
| 2026-04-20 01:12 UTC | `ping -c 5 10.0.0.20` | Misc activity | `GPL ICMP PING *NIX` | `10.0.0.10 -> 10.0.0.20` | Confirmed ICMP visibility during initial validation |
| 2026-04-20 01:12 UTC | `curl http://10.0.0.20` | Potentially Bad Traffic | `ET HUNTING curl User-Agent to Dotted Quad` | `10.0.0.10 -> 10.0.0.20` | Triggered on dotted-quad host header and curl user agent |
| 2026-04-20 01:13 UTC | `nmap -sV 10.0.0.20` | Web Application Attack | `ET SCAN Nmap Scripting Engine User-Agent Detected (Nmap Scripting Engine)` | `10.0.0.10 -> 10.0.0.20` | Confirmed detection of NSE HTTP probes |

## Phase 5 Attack Alerts

| # | Time | Attack | Category | Signature | Source -> Destination | Detected |
|---|---|---|---|---|---|---|
| 1 | 2026-04-20 01:32 UTC | Port scan | Potentially Bad Traffic | `ET SCAN Suspicious inbound to mySQL port 3306`, `ET SCAN Suspicious inbound to Oracle SQL port 1521`, `ET SCAN Suspicious inbound to MSSQL port 1433`, `ET SCAN Potential VNC Scan 5800-5820` | `10.0.0.10 -> 10.0.0.20` | Yes |
| 2 | 2026-04-20 01:33 UTC | SSH brute force | Attempted Information Leak / Scan | `ET SCAN Potential SSH Scan`, `ET SCAN Potential SSH Scan OUTBOUND`, `ET SCAN LibSSH Based Frequent SSH Connections Likely BruteForce Attack` | `10.0.0.10 -> 10.0.0.20` | Yes |
| 3 | 2026-04-20 01:34 UTC | FTP brute force | Potentially Bad Traffic | `ET SCAN Potential FTP Brute-Force attempt response` | `10.0.0.20 -> 10.0.0.10` | Yes |
| 4 | 2026-04-20 01:35 UTC | HTTP traversal and probing | Web Application Attack | `GPL EXPLOIT .htr access`, `GPL EXPLOIT ISAPI .ida access`, `GPL WEB_SERVER .htaccess access`, `GPL EXPLOIT unicode directory traversal attempt` | `10.0.0.10 -> 10.0.0.20` | Yes |
| 5 | 2026-04-20 01:50 UTC | ICMP flood | Misc activity | No additional flood-specific signature confirmed during final validation | `10.0.0.10 -> 10.0.0.20` | Partial |
| 6 | 2026-04-20 01:57 UTC | Reverse shell simulation | None observed | No dedicated Suricata signature observed for the successful `4444/tcp` session | `10.0.0.10 -> 10.0.0.20` | No |

## Summary

- Highest-signal signature: the Nmap and Nikto activity produced the clearest alert story because multiple signatures fired across reconnaissance and web probing stages.
- Any missed attacks: Suricata did not provide a strong, standalone alert for the successful Netcat session, and the ICMP flood was more clearly confirmed in Zeek than through signature-based IDS coverage.
- Rule tuning ideas: add local rules for internal reverse-shell patterns, review ICMP flood thresholds, and create saved dashboards that isolate `10.0.0.10` as the simulated adversary host.
