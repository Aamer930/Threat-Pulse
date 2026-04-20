# Attack Log

Use this file as the master activity timeline for Phases 4 and 5.

## Phase 4 Verification

| Time | Test Traffic | Command | Zeek Evidence | Suricata Alert | Notes |
|---|---|---|---|---|---|
| 2026-04-20 01:12 UTC | ICMP ping | `ping -c 5 10.0.0.20` | Yes | Yes | Zeek saw `10.0.0.10 -> 10.0.0.20`; Suricata signature `GPL ICMP PING *NIX` |
| 2026-04-20 01:12 UTC | HTTP request | `curl http://10.0.0.20` | Yes | Yes | Zeek `http.log` captured `GET /`; Suricata signature `ET HUNTING curl User-Agent to Dotted Quad` |
| 2026-04-20 01:13 UTC | Service scan | `nmap -sV 10.0.0.20` | Yes | Yes | Zeek captured Nmap NSE probes; Suricata signatures included `ET SCAN Nmap Scripting Engine User-Agent Detected` |

## Phase 5 Attack Timeline

| # | Time | Attack | Command | Suricata Alert | Zeek Log | Screenshot |
|---|---|---|---|---|---|---|
| 1 | 2026-04-20 01:32 UTC | Port scan | `nmap -sS -sV -O 10.0.0.20 -oN /tmp/nmap-scan.txt` | Yes | Yes | |
| 2 | 2026-04-20 01:33 UTC | SSH brute force | `hydra -l victim -P /usr/share/wordlists/rockyou.txt 10.0.0.20 ssh -t 4 -V -f` | Yes | Yes | |
| 3 | 2026-04-20 01:34 UTC | FTP brute force | `hydra -l victim -P /usr/share/wordlists/rockyou.txt 10.0.0.20 ftp -t 4 -V -f` | Yes | Yes | |
| 4 | 2026-04-20 01:35 UTC | HTTP traversal and probing | `nikto -h http://10.0.0.20` and suspicious `curl` requests | Yes | Yes | |
| 5 | 2026-04-20 01:50 UTC | ICMP flood | `sudo hping3 -1 --flood 10.0.0.20` and controlled validation with `sudo hping3 -1 -c 200 10.0.0.20` | Partial | Yes | |
| 6 | 2026-04-20 01:57 UTC | Reverse shell simulation | `nc -lvnp 4444` on Ubuntu and `nc 10.0.0.20 4444` on Kali | No dedicated alert observed | Yes | |

## Notes

- Use local wall-clock timestamps so they line up with Security Onion search filters.
- If an alert does not appear, note that clearly instead of leaving the field blank.
- Add the screenshot filename right after capture to avoid losing correlation later.
- Attack 5 was conclusively validated in Zeek `conn.log`. Suricata did not provide a distinct high-value flood alert during the final verification window, so the result should be documented as network telemetry confirmed with limited signature coverage.
- Attack 6 produced a successful Zeek `conn.log` entry with `conn_state` `SF` for `10.0.0.10 -> 10.0.0.20:4444`, matching the successful Netcat session observed on Ubuntu.
