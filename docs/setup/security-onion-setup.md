# Security Onion 2.4 Setup Notes

## Purpose

This document captures the final known-good Security Onion deployment state for the mini SOC lab.

## Lab State

- Install mode: standalone evaluation
- Management network: VMnet3 / `192.168.100.0/24`
- Management IP: `192.168.100.50`
- Monitor network: VMnet4 / `10.0.0.0/24`
- Management interface: `ens160`
- Monitor interface: `ens192`
- Monitor interface IP: none
- Web UI URL: `https://192.168.100.50`

## Completed Setup Summary

1. Security Onion 2.4 was installed in standalone mode.
2. The management NIC was assigned `192.168.100.50`.
3. The monitor NIC was attached to the lab traffic network and left without an IP address.
4. Core services were verified with `sudo so-status`.
5. Zeek, Suricata, Elasticsearch, Kibana, and SOC were reported as running.
6. Web access from the Windows host was validated at `https://192.168.100.50`.
7. Live traffic from Kali to Ubuntu was confirmed in both Zeek and Suricata outputs.

## Validation Commands

Run these on the Security Onion console when needed:

```bash
sudo so-status
ip a
sudo cat /opt/so/conf/zeek/node.cfg
sudo grep -A5 "af-packet" /opt/so/conf/suricata/suricata.yaml
```

Expected validation points:

- `ens160` has `192.168.100.50`
- `ens192` has no IPv4 address
- Zeek uses the monitor interface
- Suricata listens on the monitor interface
- Security Onion services remain healthy during attack simulation

## Web UI Access Notes

From the Windows host:

1. Open a browser.
2. Go to `https://192.168.100.50`.
3. Accept the self-signed certificate warning.
4. Log in with the credentials created during `so-setup`.

If the UI is unreachable, check:

```bash
sudo so-allow
sudo so-status
```

## Operational Notes

- The Alerts and Hunt views are highly sensitive to the selected time range. During testing, widening the window was necessary to surface completed attack activity reliably.
- Suricata events were stored in timestamped `eve-*.json` files under `/nsm/suricata/`, not in a single static `/nsm/suricata/eve.json` file as some generic examples assume.
- The most reliable workflow for validation was to use the Security Onion web interface for alert review and Zeek/Suricata log files for direct evidence collection.

## Related Documents

- [Log Paths Reference](log-paths.md)
- [Attack Plan](../attacks/attack-plan.md)
- [Final Report](../report/final-report.md)
