---
sidebar_position: 0
---

import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# Overview

Deploy a Linux monitoring and log stack (`pmm-server`, `opensearch`, `prometheus`, `alertmanager`, `blackbox-exporter`) paired with host collectors (`pmm-agent`, `auditd`, `fluent-bit`, `logrotate`) using standard Ubuntu/Debian packages and Docker Compose.

## Architecture

<ThemedImage
  alt="PMM, OpenSearch & Prometheus architecture and telemetry flow"
  sources={{
    light: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/architecture-light.svg'),
    dark: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/architecture-dark.svg'),
  }}
/>

## Server Components

Run these five containers together in `/opt/monstack/docker-compose.yml` on the central monitoring host:

| Component | Default Port | What It Monitors / Stores | Function |
| :--- | :--- | :--- | :--- |
| `pmm-server` | `443`, `80` | Time-series host and PostgreSQL metrics | Runs VictoriaMetrics storage and Grafana dashboards, receiving metrics pushed by `pmm-agent` |
| `opensearch` | `9200`, `9600` | Audit and system log indices (`audit-log-*`, `logs-host-*`) | Indexes structured logs shipped by `fluent-bit` and enforces 14-day ISM auto-deletion |
| `prometheus` | `9090` | Active probe endpoints and federated PMM metrics | Scrapes `blackbox-exporter`, federates selected PMM time series, and evaluates alert rules |
| `alertmanager` | `9093` | Alert state fired by Prometheus | Groups, deduplicates, and dispatches firing/resolved alerts to Telegram |
| `blackbox-exporter` | `9115` | External ICMP and HTTP/HTTPS targets | Executes synthetic ping and HTTPS availability probes on behalf of Prometheus |

## Client Components

Install these four agents inside the `client/` section on each monitored Ubuntu/Debian server:

| Component | Destination / Local Path | What It Monitors | Function |
| :--- | :--- | :--- | :--- |
| `pmm-client` (`pmm-agent`) | Outbound `443` | Linux CPU, memory, disk, network (`node_exporter`) and optional PostgreSQL | Pushes host and database metrics to PMM Server over TLS (`vmagent`) |
| `auditd` | `/var/log/audit/audit.log` | Kernel `execve` and `execveat` syscalls (`b64`, `b32`) | Records local CLI command execution with `ENRICHED` user and process metadata |
| `fluent-bit` | Outbound `9200` | `/var/log/audit/audit.log`, `/var/log/auth.log`, `/var/log/syslog` | Parses ISO-8601 fields and ships structured JSON log batches to OpenSearch |
| `logrotate` & `systemd-journald` | `/var/log/*`, `/var/log/journal` | Local system logs, Fluent Bit logs, and systemd journal size | Rotates logs daily (`7` rotations / `100M`) and caps journal usage at `200M` |
