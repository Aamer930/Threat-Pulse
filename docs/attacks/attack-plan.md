# Attack Plan

## Goal

Generate realistic network activity from Kali to Ubuntu and confirm detection in Security Onion through Zeek and Suricata.

## Preconditions

The following conditions were validated before the main attack phase began:

- Security Onion web UI login works from the host
- `sudo so-status` shows healthy services
- Zeek `conn.log` contains traffic from `10.0.0.10`
- Suricata alerts appear for basic test traffic

## Phase 4 Proof-of-Life

The following proof-of-life traffic was executed from Kali before the main attack set:

```bash
ping -c 5 10.0.0.20
curl http://10.0.0.20
nmap -sV 10.0.0.20
```

Validation on Security Onion:

```bash
sudo tail -20 /nsm/zeek/logs/current/conn.log
sudo tail -20 /nsm/zeek/logs/current/http.log
sudo grep '"event_type":"alert"' /nsm/suricata/eve.json | tail -20
```

## Executed Attack Scenarios

| # | Attack | Command | Expected Evidence |
|---|---|---|---|
| 1 | Port scan | `nmap -sS -sV -O 10.0.0.20 -oN /tmp/nmap-scan.txt` | Suricata scan alert, Zeek `conn.log` |
| 2 | SSH brute force | `hydra -l victim -P /usr/share/wordlists/rockyou.txt 10.0.0.20 ssh -t 4 -V -f` | Suricata brute-force alert, Zeek `ssh.log` |
| 3 | FTP brute force | `hydra -l victim -P /usr/share/wordlists/rockyou.txt 10.0.0.20 ftp -t 4 -V -f` | Suricata brute-force alert, Zeek `conn.log` or `ftp.log` |
| 4 | HTTP traversal and web probing | `nikto -h http://10.0.0.20` and suspicious `curl` requests | Suricata web alerts, Zeek `http.log` |
| 5 | ICMP flood | `sudo hping3 -1 --flood 10.0.0.20` for 30 seconds max | Zeek `conn.log`, possible Suricata threshold alert |
| 6 | Reverse shell simulation | `nc -lvp 4444` on Ubuntu, `nc 10.0.0.20 4444` from Kali | Zeek `conn.log` on port `4444` |

## Safety Notes

- Keep all activity inside the isolated VMware lab.
- Limit the ICMP flood to about 30 seconds.
- Stop immediately if the host or any VM becomes unstable.
- Do not store passwords in this repo.

## Logging Rule

After each attack, immediately update [attack-log.md](attack-log.md) with:

- local timestamp
- exact command used
- whether Zeek evidence was found
- whether a Suricata alert was observed
- screenshot filename if captured

See [attack-log.md](attack-log.md) for the completed execution record.

## Execution Outcome

All six planned attack scenarios were executed successfully in the isolated lab environment.

Observed results:

- Zeek confirmed all six attack scenarios.
- Suricata produced strong alerts for reconnaissance, brute-force activity, and web probing.
- The ICMP flood and successful reverse-shell simulation required stronger analyst correlation in Zeek than in Suricata.

This outcome reflects a realistic SOC workflow in which packet-level and protocol-level telemetry must be reviewed alongside traditional IDS alerts.
