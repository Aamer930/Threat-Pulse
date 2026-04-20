# Ubuntu 22.04 Victim Setup Notes

## Role

Ubuntu acts as the victim server in the lab.

## Final Configuration

- IP address: `10.0.0.20/24`
- Network: VMnet4 only
- Default gateway: none required
- Primary role: expose services that can be scanned, probed, and targeted from Kali

## Required Services

```bash
sudo systemctl enable --now ssh
sudo systemctl enable --now vsftpd
sudo systemctl enable --now apache2
```

## Validation

Run on Ubuntu:

```bash
ip a
sudo systemctl status ssh --no-pager
sudo systemctl status vsftpd --no-pager
sudo systemctl status apache2 --no-pager
ss -tulpn
```

Expected listening services:

- SSH on `22/tcp`
- FTP on `21/tcp`
- HTTP on `80/tcp`

## Connectivity Checks

The following connectivity tests were confirmed from Kali:

```bash
ping -c 3 10.0.0.20
curl http://10.0.0.20
ssh victim@10.0.0.20
```

## Reverse Shell Simulation Prep

Install netcat if needed:

```bash
sudo apt install -y netcat-traditional
```

## Services Used During the Lab

The Ubuntu VM hosted the following exposed services during testing:

- SSH on `22/tcp`
- FTP on `21/tcp`
- Apache HTTP on `80/tcp`
- Temporary Netcat listener on `4444/tcp` for the reverse-shell simulation

## Outcome

Ubuntu remained reachable throughout the lab and served as the target for all six scenarios. Apache, SSH, and FTP provided stable services for scan and brute-force activity, and the Netcat listener on `4444/tcp` successfully received traffic from Kali during the final reverse-shell simulation.
