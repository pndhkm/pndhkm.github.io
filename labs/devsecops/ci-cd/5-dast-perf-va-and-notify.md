---
sidebar_position: 5
---

# DAST, Performance, VA & Notifications

File-by-file breakdown of optional runtime validation and reporting templates (`dast/zap.yml`, `perf/k6-load.yml`, `va/openvas.yml`, `va/report.yml`, and `notify/*.yml`) controlled via `ENABLE_*` CI/CD Variables.

---

## 1. DAST Web & API Scan (`templates/dast/zap.yml`)

### Purpose

Runs manual `dast-scan` jobs on `master`/`main` and Git Tags after `push-image` (`needs: [push-image]`) using `harbor.lab.local/dockerhub/zaproxy/zap-stable:2.16.0`. Builds the target URL from `DAST_TARGET_URL` or `BASE_DOMAIN`, injects Bearer tokens when `DAST_AUTH_TOKEN` or `DAST_AUTH_USER`/`DAST_AUTH_PASS` are configured, and executes `zap-baseline.py -m 10`.

### Output

Produces `zap-report.html` and GitLab DAST JSON (`gl-dast-report.json`) retained for 7 days.

### Why It Runs

SAST inspects source files statically and cannot verify live HTTP security headers, cookie attributes (`HttpOnly`, `Secure`), TLS redirects, CSP policies, or live authorization responses on deployed staging/production endpoints.

---

## 2. Performance Load Testing (`templates/perf/k6-load.yml`)

### Purpose

Runs `perf-k6-load` in stage `performance` with Golden Base Image `harbor.lab.local/golden-images/k6:0.54.0` against `TARGET_URL` (`http://staging.demo.lab.local` by default). Fetches k6 scenarios from `ci-templates`, drives load, and queries Prometheus (`PROM_URL`) to capture pod CPU, memory, and HPA scaling metrics during load.

### Output

Generates `results/` and an HTML performance summary (`load-report.html`) correlating request latency with cluster resource consumption.

### Why It Runs

Security-clean releases can still regress latency or trigger `OOMKilled` under concurrent traffic. Automated post-push load testing validates container `resources.limits` and HPA thresholds before production promotion.

---

## 3. Vulnerability Assessment (`templates/va/openvas.yml` & `report.yml`)

### Purpose

- `templates/va/openvas.yml` (`va_openvas`): runs `harbor.lab.local/golden-images/python:3.11-paramiko`, opens SSH to the Greenbone OpenVAS host, and triggers task `OPENVAS_TASK_ID` over `/var/lib/docker/volumes/greenbone_gvmd_socket_vol/_data/gvmd.sock`.
- `templates/va/report.yml` (`va_openvas_report`): downloads the finished OpenVAS scan report as JSON, XML, PDF, and TXT.

### Output

Produces `openvas-report.json` alongside `openvas_scan_report.xml`, `.pdf`, and `.txt` artifacts.

### Why It Runs

Adds host and network-layer inspection (open ports, weak TLS ciphers, exposed services) alongside container-layer Trivy image scanning.

---

## 4. Reporting & Issue Sync (`templates/notify/*.yml`)

Notification jobs run in stage `notify` inside `harbor.lab.local/golden-images/ci-helper:3.22.8` (Alpine + `curl` + `jq`), reading raw JSON outputs (`trivy-image-raw.json`, `trivy-dependency-raw.json`, `sbom.cdx.json`, SonarQube, k6, OpenVAS, ZAP) to publish human-readable summaries and tickets:

| Template | Input Artifact | Target Output | Why It Exists |
| --- | --- | --- | --- |
| `wiki-critical.yml` | `trivy-image-raw.json`, `trivy-dependency-raw.json` | GitLab Wiki `Critical-Vulnerabilities` | Renders a Markdown table of CVEs per pipeline without downloading raw JSON |
| `wiki-sbom.yml` | `sbom.cdx.json` | GitLab Wiki `SBOM-<APP_NAME>` | Publishes full package, version, and `purl` inventory for supply-chain auditing |
| `wiki-sonar.yml`, `wiki-dast.yml`, `wiki-k6.yml`, `wiki-openvas.yml` | Scanner reports | Per-domain GitLab Wiki pages | Centralizes QA, DAST, load, and VA findings in the project Wiki |
| `wiki-issue-creation.yml` | Trivy, SonarQube, OpenVAS | GitLab Issues | Creates, deduplicates, and auto-closes issues once findings resolve |
| `jira-*-issue-creation.yml` | Trivy, SonarQube, k6 | Jira Cloud (Epic -> Task) | Create-once ticketing so manual workflow statuses in Jira stay intact |
| `planner-*-issue-creation.yml` | Trivy, SonarQube, k6 | Microsoft Planner (webhook) | Pushes remediation items into `Container Scan`, `SonarQube`, and `Performance` buckets |

Observed `wiki-critical-notify` log output on `demo-backend` (`dev`), showing `trivy-image-raw.json` (`74` findings across image packages) and `trivy-dependency-raw.json` (`0` findings):

```text
Checking for CRITICAL & HIGH vulnerabilities to publish to GitLab Wiki...
Found report: trivy-image-raw.json
Found report: trivy-dependency-raw.json
Processing trivy-image-raw.json (total vulnerabilities: 74)
Found 74 vulnerabilities (Critical/High/Medium/Low) in trivy-image-raw.json
Processing trivy-dependency-raw.json (total vulnerabilities: 0)
No vulnerabilities found in trivy-dependency-raw.json
Vulnerabilities detected! Publishing to GitLab Wiki...
GITLAB_WIKI_TOKEN variable is not set. Skipping Wiki API push.
Job succeeded
```

![GitLab wiki-critical-notify job summarizing 74 Trivy image vulnerabilities](/img/labs/devsecops/ci-job-wiki-critical-notify.jpg)
