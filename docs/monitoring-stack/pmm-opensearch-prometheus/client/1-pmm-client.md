import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# PMM Client (Host & DB Metrics)

Install `pmm-client` (`pmm-agent`) on each monitored Ubuntu/Debian server.

<ThemedImage
  alt="PMM Client exporters, vmagent push, PMM Server storage, Prometheus federation, and Alertmanager flow"
  sources={{
    light: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/pmm-client-flow-light.svg'),
    dark: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/pmm-client-flow-dark.svg'),
  }}
/>

- What it monitors: Linux CPU, memory, disk I/O, filesystem, and network metrics (`node_exporter`), plus optional PostgreSQL query statistics and Patroni cluster state.
- Function: Registers the client node with PMM Server and pushes time-series metrics over HTTPS (`443`) using `vmagent`, with optional Prometheus federation (`:9090`) for alert evaluation.

## 1. Install `pmm-client`

Remove legacy `pmm2-client` if present:

Input:

```bash
sudo apt remove -y pmm2-client || true
```

Download and install the Percona release repository package, then enable `pmm3-client`:

Input:

```bash
curl -fsSL -O https://repo.percona.com/apt/percona-release_latest.generic_all.deb
```

Input:

```bash
sudo apt install -y ./percona-release_latest.generic_all.deb
```

Input:

```bash
sudo percona-release enable pmm3-client release
```

Refresh APT metadata and install `pmm-client`:

Input:

```bash
sudo apt update
```

Input:

```bash
sudo apt install -y pmm-client
```

## 2. Register the Client Node with PMM Server

Configure `pmm-agent` to connect to the monitoring server IP on port `443` (`--server-insecure-tls` when using PMM's self-signed certificate):

Input:

```bash
sudo pmm-admin config --server-insecure-tls --server-url="https://admin:<PMM_ADMIN_PASSWORD>@<MONSTACK_IP>:443/" <NODE_IP> generic <NODE_HOSTNAME>
```

Output:

```text
Checking local pmm-agent status...
pmm-agent is running.
Registering pmm-agent on PMM Server...
Registered.
Configuration file /usr/local/percona/pmm/config/pmm-agent.yaml updated.
Reloading pmm-agent configuration...
Configuration reloaded.
Checking local pmm-agent status...
pmm-agent is running.
```

Ensure `pmm-agent` is enabled across reboots:

Input:

```bash
sudo systemctl enable --now pmm-agent
```

Check registered exporters and connection status:

Input:

```bash
sudo pmm-admin list
```

Output:

```text
Service type        Service name        Address and port        Service ID

Agent type           Status           Metrics Mode        Agent ID                                    Service ID        Port
pmm_agent            Connected                            e4d67eb8-e332-4ef8-bd9b-b234e050e167                          0
node_exporter        Running          push                3152dfbe-11f6-4d91-b5f2-9303fbb5f006                          42000
vmagent              Running          push                93a650f8-0b58-400b-baa3-7f76566e3bf7                          42001
```

## 3. Optional: PostgreSQL & Patroni Telemetry

On PostgreSQL nodes, install `percona-pg-stat-monitor16` for query analytics:

Input:

```bash
sudo apt install -y percona-pg-stat-monitor16
```

Register the local PostgreSQL instance with `pmm-admin`:

Input:

```bash
sudo pmm-admin add postgresql --username=pmm --password='<PMM_DB_PASSWORD>' --query-source=pgstatmonitor <NODE_HOSTNAME>-pg 127.0.0.1:5432
```

For Patroni HA clusters (`:8008`), add a scrape job in `/opt/monstack/prometheus/prometheus.yml` on the central server and reload Prometheus (`curl -X POST http://127.0.0.1:9090/-/reload`):

```yaml
  - job_name: 'patroni'
    static_configs:
      - targets:
          - '<DB_NODE_IP>:8008'
        labels:
          hostname: 'db-01'
```

## 4. Optional: Federate PMM Metrics to Prometheus

To evaluate alert rules in standalone Prometheus (`9090`) using `node_exporter` and PostgreSQL metrics stored in PMM Server, add a `pmm-federate` job to `/opt/monstack/prometheus/prometheus.yml` using a Grafana/PMM `Admin` service account token (see the server-side `Prometheus Federation` page for details):

```yaml
  - job_name: 'pmm-federate'
    scrape_interval: 30s
    scrape_timeout: 20s
    honor_labels: true
    metrics_path: '/prometheus/federate'
    scheme: https
    tls_config:
      insecure_skip_verify: true
    bearer_token: '<PMM_FEDERATION_TOKEN>'
    params:
      'match[]':
        - '{job=~"node_exporter.*",__name__=~"node_load1|node_filesystem_avail_bytes"}'
        - '{__name__=~"pg_up|pg_stat_.*"}'
    metric_relabel_configs:
      - source_labels: [node_name]
        target_label: instance
    static_configs:
      - targets:
          - 'pmm-server:8443'
```
