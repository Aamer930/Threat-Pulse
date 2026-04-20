# Kali Linux Setup Notes

## Role

Kali Linux acts as the attacker workstation in the lab.

## Final Configuration

- IP address: `10.0.0.10/24`
- Network: VMnet4 only
- Default gateway: none required
- Primary role: generate attack traffic while remaining isolated from the real LAN

## Validation

```bash
ip a
ping -c 3 10.0.0.20
ssh victim@10.0.0.20
curl http://10.0.0.20
```

## Tooling

The following tools were installed or verified for the attack phase:

```bash
sudo apt update
sudo apt install -y nmap hydra nikto hping3 netcat-openbsd curl
```

Optional packages for extended testing:

```bash
sudo apt install -y metasploit-framework
```

If `rockyou.txt` is needed for Hydra tests:

```bash
sudo gunzip -k /usr/share/wordlists/rockyou.txt.gz
```

## Phase 4 Test Commands

These commands were used to confirm basic network and application visibility before the full attack sequence:

```bash
ping -c 5 10.0.0.20
curl http://10.0.0.20
nmap -sV 10.0.0.20
```

Do not begin the full attack set until Zeek and Suricata both show evidence of this traffic.

## Attack Activity Performed

The Kali system was used to execute the following scenarios against `10.0.0.20`:

1. `nmap -sS -sV -O 10.0.0.20 -oN /tmp/nmap-scan.txt`
2. `hydra -l victim -P /usr/share/wordlists/rockyou.txt 10.0.0.20 ssh -t 4 -V -f`
3. `hydra -l victim -P /usr/share/wordlists/rockyou.txt 10.0.0.20 ftp -t 4 -V -f`
4. `nikto -h http://10.0.0.20` plus targeted suspicious `curl` requests
5. `sudo hping3 -1 --flood 10.0.0.20` and a controlled validation run with `sudo hping3 -1 -c 200 10.0.0.20`
6. `nc 10.0.0.20 4444` while Ubuntu was listening with Netcat

## Outcome

Kali successfully generated all planned traffic types for the lab. The resulting network activity was visible in Zeek across all scenarios and triggered multiple meaningful Suricata alerts during reconnaissance, brute-force, and web probing stages.
