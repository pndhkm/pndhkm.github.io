# Central Stack Services

Deploy the five central monitoring and logging containers inside `/opt/monstack` using Docker Compose:

| Service | Default Port | Function |
| :--- | :--- | :--- |
| `opensearch` | `9200`, `9600` | Indexes host and audit logs shipped by `fluent-bit` |
| `pmm-server` | `443`, `80` | Runs VictoriaMetrics and Grafana dashboards for metrics pushed by `pmm-agent` |
| `prometheus` | `9090` | Scrapes `blackbox-exporter`, federates selected PMM series, and evaluates alert rules |
| `alertmanager` | `9093` | Groups, deduplicates, and sends firing or resolved alerts to Telegram |
| `blackbox-exporter` | `9115` | Executes ICMP and HTTP/HTTPS availability probes |

## Working Directories

Create `/opt/monstack` and configuration subdirectories:

Input:

```bash
sudo mkdir -p /opt/monstack/{opensearch-data,prometheus/rules,alertmanager}
```

Ensure OpenSearch data directory ownership matches UID `1000` (used inside the OpenSearch container):

Input:

```bash
sudo chown -R 1000:1000 /opt/monstack/opensearch-data
```

## OpenSearch

OpenSearch (`opensearchproject/opensearch:2.8.0`) runs in `single-node` mode (`DISABLE_SECURITY_PLUGIN=true`) to store host logs (`logs-host-*`) and Linux audit trails (`audit-log-*`) sent by `fluent-bit` over port `9200`. It locks JVM heap (`512m`) in memory via `bootstrap.memory_lock=true` and `memlock` ulimits (`-1`), while binding performance metrics (`9600`) to `127.0.0.1` only. Access control and 14-day retention are covered separately in the firewall and ISM retention pages.

## PMM Server

PMM Server (`percona/pmm-server:3.10.0`) bundles VictoriaMetrics time-series storage and Grafana dashboards on HTTPS port `443` (mapped from container `8443`) and HTTP port `80` (mapped from `8080`). Monitored nodes push `node_exporter` and optional PostgreSQL telemetry to `pmm-server` using `vmagent`, with metric retention set to `30` days via `DATA_RETENTION=30` and `GOMAXPROCS=2`.

## Prometheus

Prometheus (`prom/prometheus:v3.13.2`) polls external scrape targets (`blackbox-exporter` probes and optional Patroni `/metrics` or `/prometheus/federate`), evaluates alert rules inside `/opt/monstack/prometheus/rules/*.yml`, and forwards firing alerts to `alertmanager:9093` with `15d` TSDB retention (`--web.enable-lifecycle` enabled for zero-downtime reloads).

Create `/opt/monstack/prometheus/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

alerting:
  alertmanagers:
    - static_configs:
        - targets:
            - alertmanager:9093

rule_files:
  - /etc/prometheus/rules/*.yml

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'blackbox_http'
    metrics_path: /probe
    params:
      module: [http_2xx]
    static_configs:
      - targets:
          - https://example.com
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: blackbox-exporter:9115
```

## Alertmanager

Alertmanager (`prom/alertmanager:v0.27.0`) receives alerts from Prometheus on port `9093`, groups matching alerts (`alertname`, `instance`, `job`, `severity`) with a `30s` wait window, and dispatches firing/resolved HTML messages to Telegram every `2h` while still active.

Create `/opt/monstack/alertmanager/alertmanager.yml` using your Telegram Bot token and integer chat ID:

```yaml
global:
  resolve_timeout: 5m

route:
  group_by: ['alertname', 'instance', 'job', 'severity']
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 2h
  receiver: 'telegram_alerts'

receivers:
  - name: 'telegram_alerts'
    telegram_configs:
      - bot_token: '<TELEGRAM_BOT_TOKEN>'
        chat_id: <TELEGRAM_CHAT_ID>
        parse_mode: 'HTML'
```

:::note

Replace `<TELEGRAM_CHAT_ID>` with a numeric Telegram chat ID (for example `-1001234567890`) without quotes, otherwise Alertmanager fails YAML schema validation on startup.

:::

## Blackbox Exporter

Blackbox Exporter (`prom/blackbox-exporter:v0.25.0`) listens on port `9115` and executes synthetic ICMP IPv4 pings (`icmp`), strict TLS HTTP checks (`http_2xx`), and self-signed endpoint checks (`http_2xx_insecure`) when queried by Prometheus.

Create `/opt/monstack/blackbox.yml`:

```yaml
modules:
  icmp:
    prober: icmp
    timeout: 5s
    icmp:
      preferred_ip_protocol: "ip4"

  http_2xx:
    prober: http
    timeout: 5s
    http:
      valid_http_versions: ["HTTP/1.1", "HTTP/2.0"]
      valid_status_codes: []
      method: GET

  http_2xx_insecure:
    prober: http
    timeout: 5s
    http:
      valid_http_versions: ["HTTP/1.1", "HTTP/2.0"]
      valid_status_codes: []
      method: GET
      tls_config:
        insecure_skip_verify: true
```

## Deploy `/opt/monstack/docker-compose.yml`

Combine all five services onto a shared Docker bridge network (`mon_net`) in `/opt/monstack/docker-compose.yml`:

```yaml
services:
  opensearch:
    image: opensearchproject/opensearch:2.8.0
    container_name: opensearch
    environment:
      - cluster.name=opensearch-cluster
      - node.name=opensearch-node1
      - discovery.type=single-node
      - bootstrap.memory_lock=true
      - "OPENSEARCH_JAVA_OPTS=-Xms512m -Xmx512m"
      - "DISABLE_SECURITY_PLUGIN=true"
      - TZ=Asia/Jakarta
    ulimits:
      memlock:
        soft: -1
        hard: -1
      nofile:
        soft: 65536
        hard: 65536
    cpus: 1.0
    mem_limit: 2560m
    volumes:
      - ./opensearch-data:/usr/share/opensearch/data
    ports:
      - "0.0.0.0:9200:9200"
      - "127.0.0.1:9600:9600"
    restart: unless-stopped
    networks:
      - mon_net

  pmm-server:
    image: percona/pmm-server:3.10.0
    container_name: pmm-server
    environment:
      - DISABLE_UPDATES=true
      - DATA_RETENTION=30
      - GF_SECURITY_ADMIN_PASSWORD=<PMM_ADMIN_PASSWORD>
      - TZ=Asia/Jakarta
      - GF_AUTH_BASIC_ENABLED=true
      - GF_LIVE_MAX_CONNECTIONS=0
      - GOMAXPROCS=2
    cpus: 2.5
    mem_limit: 3584m
    volumes:
      - pmm_data:/srv
    ports:
      - "80:8080"
      - "443:8443"
    restart: unless-stopped
    stop_grace_period: 60s
    networks:
      - mon_net

  prometheus:
    image: prom/prometheus:v3.13.2
    container_name: prometheus
    cpus: 0.5
    mem_limit: 768m
    volumes:
      - ./prometheus:/etc/prometheus
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--storage.tsdb.retention.time=15d'
      - '--web.enable-lifecycle'
    ports:
      - "9090:9090"
    restart: unless-stopped
    networks:
      - mon_net

  alertmanager:
    image: prom/alertmanager:v0.27.0
    container_name: alertmanager
    cpus: 0.25
    mem_limit: 128m
    volumes:
      - ./alertmanager:/etc/alertmanager
      - alertmanager_data:/alertmanager
    command:
      - '--config.file=/etc/alertmanager/alertmanager.yml'
      - '--storage.path=/alertmanager'
    ports:
      - "9093:9093"
    restart: unless-stopped
    networks:
      - mon_net

  blackbox-exporter:
    image: prom/blackbox-exporter:v0.25.0
    container_name: blackbox-exporter
    cpus: 0.25
    mem_limit: 128m
    volumes:
      - ./blackbox.yml:/etc/blackbox_exporter/config.yml:ro
    ports:
      - "9115:9115"
    restart: unless-stopped
    networks:
      - mon_net

networks:
  mon_net:
    driver: bridge

volumes:
  pmm_data:
  prometheus_data:
  alertmanager_data:
```

Start all five containers:

Input:

```bash
docker compose -f /opt/monstack/docker-compose.yml up -d
```
