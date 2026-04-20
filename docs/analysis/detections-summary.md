# Detection Summary

## Matrix

| Attack | Tool Used | Zeek Evidence | Suricata Evidence | Detected? | Notes |
|---|---|---|---|---|---|
| Phase 4 ping | `ping` | `conn.log` showed `10.0.0.10 -> 10.0.0.20` ICMP | `GPL ICMP PING *NIX` | Yes | Basic proof that both Zeek and Suricata are seeing the lab segment |
| Phase 4 HTTP | `curl` | `http.log` showed `GET /` with `curl/8.18.0` | `ET HUNTING curl User-Agent to Dotted Quad` | Yes | Confirms HTTP logging and alerting on the victim web service |
| Phase 4 service scan | `nmap -sV` | `http.log` showed NSE requests like `/HNAP1` and `/evox/about` | `ET SCAN Nmap Scripting Engine User-Agent Detected`, `ET SCAN Possible Nmap User-Agent Observed` | Yes | Confirms scan activity is visible in both telemetry sources |
| Port scan | `nmap -sS -sV -O` | `conn.log` showed repeated connections from `10.0.0.10` to scanned ports and HTTP probe traffic | `ET SCAN Suspicious inbound to mySQL port 3306`, `ET SCAN Suspicious inbound to Oracle SQL port 1521`, `ET SCAN Suspicious inbound to MSSQL port 1433`, `ET SCAN Potential VNC Scan 5800-5820`, `ET SCAN NMAP OS Detection Probe` | Yes | Full service and OS scan successfully detected by both tools |
| SSH brute force | `hydra` | `ssh.log` showed multiple libssh sessions from `10.0.0.10` with `auth_success:false` and `auth_attempts:5`; `conn.log` showed repeated SSH sessions to port 22 | `ET SCAN Potential SSH Scan`, `ET SCAN Potential SSH Scan OUTBOUND`, `ET SCAN LibSSH Based Frequent SSH Connections Likely BruteForce Attack` | Yes | Strong evidence of repeated failed SSH login activity from Kali |
| FTP brute force | `hydra` | `conn.log` showed repeated FTP sessions to port 21; no dedicated `ftp.log` was present on this sensor during capture | `ET SCAN Potential FTP Brute-Force attempt response` with repeated `530 Login incorrect.` responses | Yes | Detected through connection metadata and Suricata server-response signatures |
| HTTP traversal and probing | `nikto` and `curl` | `http.log` captured dozens of suspicious URIs from `10.0.0.10`, including RFI-style parameters and web probing paths | `GPL EXPLOIT .htr access`, `GPL EXPLOIT ISAPI .ida access`, `ET INFO Executable Download from dotted-quad Host`, `ET INFO Dotted Quad Host DLL Request` | Yes | Nikto generated broad web probing coverage and Suricata flagged multiple web exploit signatures |
| ICMP flood | `hping3` | `conn.log` recorded ICMP from `10.0.0.10` to `10.0.0.20` including a controlled run with `orig_pkts:57` and a larger flood session with multi-million packet counts | No dedicated high-confidence flood signature confirmed during final validation | Yes | Zeek provided strong confirmation of volume and duration even where Suricata alerting was limited |
| Reverse shell simulation | `nc` | `conn.log` recorded a successful TCP session to `10.0.0.20:4444` with `conn_state:"SF"`, `duration:94.84`, and `orig_bytes:34` | No dedicated Suricata alert observed | Yes | The successful Netcat session was validated through Zeek network telemetry and the Ubuntu listener output |

## Conclusions

- Strongest detection path: reconnaissance and web probing activity produced the richest combined visibility, with Zeek protocol logs and multiple Suricata signatures aligning cleanly across ping, `curl`, `nmap`, and Nikto traffic.
- Weakest detection path: low-complexity Netcat traffic and raw ICMP flood traffic were best observed in Zeek metadata rather than through distinct Suricata alerts.
- Attacks requiring manual correlation: the FTP brute-force, ICMP flood, and reverse-shell simulation required analyst correlation across connection metadata, protocol behavior, and endpoint observations rather than relying on a single alert.
- Recommended follow-up tuning: add custom Suricata detections for internal Netcat-style reverse-shell traffic, review ICMP thresholding for flood scenarios, and build saved Hunt queries focused on `source.ip:10.0.0.10` to speed investigation.
