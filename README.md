<div align="center">

# 🛡️ SOC Homelab

**A Security Operations Center on its own VLAN, detecting and responding to real activity on my live home network.**

![Status: Phase 4, use cases](https://img.shields.io/badge/Status-Phase_4:_Use_cases-F2A900?style=for-the-badge)
![SIEM: Splunk](https://img.shields.io/badge/SIEM-Splunk-000000?style=for-the-badge&logo=splunk&logoColor=white)
![Focus: Detection and response](https://img.shields.io/badge/Focus-Detection_%26_Response-C8202F?style=for-the-badge)

</div>

---

> ### 📖 Start here: [**Build Log →**](00-START-HERE-Build-Log/README.md)
> Every completed step in order: a 2-minute summary and a deep dive with the decisions, issues and fixes.
> For one detection worked from raw log to closed case, read [**4.1 Failed Proxmox logins**](00-START-HERE-Build-Log/19-proxmox-failed-logins.md).

## 🎯 What it does

This isn't an attack lab with staged victims. It watches real endpoints, DNS, firewall and network traffic, with the noise and judgment calls that come with them.

- **Collects** a median of 454k events a day in Splunk, from the firewall, switch, hypervisor, DNS, a Windows endpoint, and a Zeek and Suricata sensor on a SPAN feed
- **Detects** with thresholds taken from recorded history. Each condition is tested alone, with positive and negative cases, and mapped to MITRE ATT&CK
- **Enriches** Suricata detections through Shuffle with MISP, VirusTotal and AbuseIPDB before they reach TheHive
- **Investigates** in TheHive with a scope, source and verdict for each case, and Velociraptor for endpoint evidence
- **Watches itself:** an hourly alert flags any expected log source that goes quiet
- **Contains itself:** the SOC can see the home network but can't open connections into it

## 📸 Screenshots

**Shuffle enriches a Splunk alert with MISP, VirusTotal and AbuseIPDB, then creates the TheHive alert.**

![Shuffle workflow running from a Splunk alert through MISP, VirusTotal and AbuseIPDB to TheHive](screenshots/build-log/16-shuffle/22-enrichment-chain-canvas.png)

**The result in TheHive, from a test alert: the verdict and its reasons are visible when the alert opens.**

![TheHive alert showing the detection details and the VirusTotal, AbuseIPDB and MISP results for 1.1.1.1](screenshots/build-log/16-shuffle/29-enriched-alert.png)

**Case #2: six failed Proxmox logins from my own planned test, investigated and closed as a true positive.**

![TheHive case list showing case 2 closed as True Positive, tagged T1110.001, with three tasks and two observables](screenshots/build-log/19-proxmox-failed-logins/23-case-closed.png)

## 🏗️ Architecture

```
                    Internet
                       │
              ┌────────┴────────┐
              │  Ubiquiti UDR   │  Firewall · IDS/IPS · VLANs · Wi-Fi
              └────────┬────────┘
                       │ trunk
              ┌────────┴────────┐
              │ Cisco Catalyst  │  L2 only · SPAN ──────────┐
              │     3750-X      │                           │
              └───┬─────────┬───┘                           │
                  │         │ trunk                         │
          Wired endpoint   Proxmox VE ◄── mirrored traffic ─┘
                            │
                  ┌─────────┴─────────┐
                  │  SOC VLAN 30      │  10.30.0.0/24
                  │  8 systems        │
                  └───────────────────┘
```

**Firewall policy:** SOC → internet allowed · SOC → home networks blocked · SOC → router DNS and NTP only · Main → SOC allowed · IoT → SOC DNS only

### SOC segment

| System | Role |
|---|---|
| **splunk01** | Splunk: SIEM, syslog collector and deployment server |
| **dns01** | Pi-hole: DNS filtering and query logs for the Main and IoT networks |
| **wazuh01** | Wazuh manager: endpoint agents, file integrity, vulnerabilities, CIS benchmarks |
| **misp01** | MISP: threat intel feeds for enrichment and matching |
| **sensor01** | Zeek and Suricata on the switch SPAN feed |
| **thehive01** | TheHive: alerts and cases |
| **shuffle01** | Shuffle: alert enrichment and routing |
| **velo01** | Velociraptor: endpoint forensics |

### Alert pipeline

```mermaid
flowchart LR
    A[Splunk alert] --> B[Shuffle]
    B --> C[MISP · VirusTotal<br/>AbuseIPDB]
    C --> D[TheHive alert]
    D -->|if real| E[TheHive case]
    E -.->|endpoint evidence,<br/>collected by hand| F[Velociraptor]
```

Suricata detections take this path automatically today. Other alerts, including the Proxmox one, are worked into cases by hand until the Shuffle workflow is generalized.

## 🧭 Roadmap

| Phase | Steps | Status |
|---|---|---|
| **1 · Foundation** | Proxmox patching · VM templates · SOC VLAN and firewall · Switch recovery and trunks · 8 systems | ✅ Done |
| **2 · Telemetry + intel** | Splunk · Pi-hole · Syslog · Sysmon · Wazuh · MISP · Zeek + Suricata | ✅ Done |
| **3 · Response + baseline** | TheHive · Shuffle · Velociraptor · 11-day baseline | ✅ Done |
| **4 · Use-case loop** | Failed Proxmox logins ✅ → New device → Vulnerable software → IoC match | 🚧 In progress |
| **5 · Reporting** | Weekly SOC report · Monthly threat brief | 🔜 Planned |

The [full roadmap](00-START-HERE-Build-Log/ROADMAP.md) has the detail and the improvement backlog.

### Use-case library

The first is built; the rest are planned or candidates.

| Category | Use cases |
|---|---|
| 🔐 Authentication | **Failed logins to the hypervisor (built)**, VPN logins, logins from new IPs |
| 🌐 Network | New devices joining, WAN scanning, outbound traffic spikes, IDS alerts |
| 🔎 DNS & intel | IoC matches from MISP, IoT devices calling new domains, newly registered domains |
| 💻 Endpoint | New services or scheduled tasks, new local admins, encoded PowerShell, Run-key persistence |
| 🩹 Vulnerability | Vulnerable software detected by Wazuh |
| ⚙️ Infrastructure | Switch configuration changes |

## 🚀 Quick start

This repo is the record of a live system, not a one-click deployment. To read or reuse parts of it:

```bash
git clone https://github.com/caleb57912/SOC-Homelab.git
cd SOC-Homelab
bash -n scripts/deployment/linux/install-zeek.sh
```

`bash -n` checks a script's syntax without running it. The installers change the system they run on and default to my addressing, so read one and set its variables first. The [script index](scripts/README.md) lists what each one does, the host it runs on and the build order.

## 🔒 Security notes

- **Household privacy:** this SOC monitors a real home. Public IPs, credentials, and other people's devices, activity and DNS queries are redacted before publishing; private addresses and SOC hostnames stay for context
- **Secrets:** scripts prompt for or generate them at run time and never store them
- **Least privilege:** Splunk, its forwarders and Velociraptor run under non-root accounts, and MISP API keys are read-only and locked to one IP
- **Known limits:** Wi-Fi traffic never crosses the SPAN feed, encrypted DNS can bypass Pi-hole, and several internal connections still use self-signed certificates or no TLS. Fixes are on the [roadmap](00-START-HERE-Build-Log/ROADMAP.md)
- **Authorized use:** I own and administer everything monitored here. Only use these tools on networks you're allowed to monitor

## 🧰 Tech stack

| Tool | Purpose |
|---|---|
| Splunk Enterprise | SIEM: search, alerts, dashboards |
| Sysmon + Universal Forwarder | Windows endpoint telemetry |
| Wazuh | File integrity, vulnerability detection, CIS benchmarks |
| Zeek + Suricata | Network metadata and signature-based IDS |
| Pi-hole | DNS filtering and logging |
| MISP | Threat intelligence |
| TheHive | Alert and case management |
| Shuffle | SOAR |
| Velociraptor | DFIR |
| Proxmox VE | Hypervisor for all 8 systems |
| UniFi UDR + Catalyst 3750-X | Zone firewall, VLANs, SPAN |
| Bash, PowerShell, Python | Deployment, health checks, evidence redaction |

Planned: Atomic Red Team, for benign detection validation on my own endpoint.

## 📁 Repository map

| Folder | What's inside |
|---|---|
| [`00-START-HERE-Build-Log/`](00-START-HERE-Build-Log/README.md) | Step summaries, deep dives and the roadmap |
| [`detections/`](detections) | Splunk alert and Suricata rule definitions |
| [`siem/splunk/`](siem/splunk) | Parsing add-on, deployment apps, saved searches, dashboard |
| [`scripts/`](scripts/README.md) | Deployment, maintenance and troubleshooting scripts |
| [`screenshots/build-log/`](screenshots/build-log) | Evidence for each build step |

The other folders (`automation/`, `cases/`, `configs/`, `detection-validation/`, `infrastructure/`, `ir/`, `reports/`, `threat-intel/`) are placeholders for later phases. The first worked case is written up in the build log.

## 🔗 Related work

| Repository | Focus |
|---|---|
| [Threat-Triages](https://github.com/caleb57912/Threat-Triages) | Real EDR, email and sign-in alert triages, sanitized, with runbooks |
| [AWS-Migration-Design](https://github.com/caleb57912/AWS-Migration-Design) | Cloud security architecture: a HIPAA-aligned migration in Terraform |
| [AI-Tools](https://github.com/caleb57912/AI-Tools) | Free, offline Windows tools for password hygiene and medical scans |
| [Coding-Projects](https://github.com/caleb57912/Coding-Projects) | Python security tooling, built from real tasks |

---

<div align="center">

**Caleb Santora** · Security+ · CySA+ · SecurityX · Associate of ISC2

[GitHub Profile](https://github.com/caleb57912)

</div>
