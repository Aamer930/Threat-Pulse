# Security Onion Log Paths

## Important Paths

| Component | Path | Purpose |
|---|---|---|
| Zeek current logs | `/nsm/zeek/logs/current/` | Live protocol and connection logs |
| Zeek connections | `/nsm/zeek/logs/current/conn.log` | Connection metadata for all observed traffic |
| Zeek HTTP | `/nsm/zeek/logs/current/http.log` | Web requests captured by Zeek |
| Zeek SSH | `/nsm/zeek/logs/current/ssh.log` | SSH authentication and session details |
| Zeek FTP | `/nsm/zeek/logs/current/ftp.log` | FTP commands and activity |
| Zeek weird | `/nsm/zeek/logs/current/weird.log` | Protocol anomalies and odd behavior |
| Suricata event stream | `/nsm/suricata/eve-*.json` | Timestamped JSON event files including alerts |
| Suricata directory | `/nsm/suricata/` | Sensor output, rotating event files, and related IDS data |
| Security Onion web UI | `https://192.168.100.50` | Alerts, Hunt, and dashboards |

## Phase 4 Verification Commands

Run on Security Onion:

```bash
sudo tail -20 /nsm/zeek/logs/current/conn.log
sudo tail -20 /nsm/zeek/logs/current/http.log
sudo ls -lah /nsm/suricata
sudo grep '"event_type":"alert"' /nsm/suricata/eve-*.json | tail -20
```

Helpful filters:

```bash
sudo tail -50 /nsm/zeek/logs/current/conn.log | grep "10.0.0.10"
sudo tail -50 /nsm/zeek/logs/current/http.log | grep "10.0.0.10"
sudo grep '"event_type":"alert"' /nsm/suricata/eve-*.json | tail -20
sudo grep '10.0.0.10' /nsm/zeek/logs/current/http.log | tail -20
sudo grep '10.0.0.10' /nsm/zeek/logs/current/ssh.log | tail -20
```

## Evidence Checklist

- `10.0.0.10` appears in Zeek `conn.log`
- HTTP requests from Kali appear in `http.log`
- one or more `eve-*.json` files show alert events after `nmap` or suspicious web requests
- Alerts page in the web UI shows corresponding Suricata alerts

## Practical Notes From This Lab

- Zeek was the most dependable source for confirming whether traffic truly crossed the monitored segment.
- Suricata alert review was easiest in the Security Onion web interface, but direct `grep` searches in `eve-*.json` were essential during troubleshooting.
- Some expected logs, such as `ftp.log`, may not always be present depending on the traffic observed and the sensor configuration. In those cases, `conn.log` and Suricata evidence were used for confirmation.
