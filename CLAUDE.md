# SOC Homelab

A security operations center on its own VLAN, monitoring a real home network. This repo is the public record: build log, scripts, detections and Splunk config. It is not deployed from here automatically.

## Layout
| Path | What it is |
|---|---|
| `00-START-HERE-Build-Log/` | Numbered summaries, matching `deep-dives/`, and `ROADMAP.md` |
| `scripts/deployment/` | Installers and config for `linux/`, `windows/` and `network/` (Catalyst `.ios`) |
| `scripts/maintenance/`, `scripts/troubleshooting/` | Upkeep, and `check-*` / `test-*` health scripts |
| `siem/splunk/` | `TA-soc-homelab` parsing app, deployment apps, server classes, saved searches, dashboard |
| `detections/` | Splunk alerts and Suricata rules |
| `screenshots/build-log/` | Redacted evidence per build step |

Folders holding only `.gitkeep` are for later phases. The pipeline is Splunk alert → Shuffle enrichment → TheHive case → Velociraptor.

## Run and test
- `scripts/README.md` lists each script, the host it runs on and the build order. Most Linux scripts need `sudo`.
- Scripts change live systems. Don't run them from this repo unless asked.
- Syntax check: `bash -n <script>`. After an install, run the matching `check-*.sh` on that host.
- Apply `.ios` files under `reload in 10`; check, then `reload cancel` and `write memory`.

## Conventions
- Scripts have no inline comments. Progress is shown with `echo "[1/6] ..."` lines.
- Installers use `set -euo pipefail`; most health checks use `set -uo pipefail` so one failure doesn't stop the rest. Settings are variables at the top with environment overrides.
- `.sh` uses LF line endings, `.ps1` uses CRLF.
- Secrets are prompted for or generated at run time, never stored in scripts.
- A build step gets a summary (result, what I built, issues table, decisions), a deep dive, a build-log README row and a roadmap update. A new script gets a row in `scripts/README.md`.
- Write-ups are first person, past tense, and use only real output.
- Detections carry a MITRE ATT&CK ID and thresholds based on history. Test each condition on its own.
- Before publishing, redact public IPs, MACs, external domains, credentials and household devices as `<REDACTED>`. `scripts/maintenance/redact-screenshots.py` helps with images; still check each one.
