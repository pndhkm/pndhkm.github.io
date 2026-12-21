import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# Prometheus Federation (PMM -> Prometheus)

Federation lets standalone `prometheus` (`:9090`) pull a filtered subset of time-series metrics stored inside `pmm-server` over `/prometheus/federate` so alert rules can run in Prometheus without scraping `node_exporter` twice on every client host.

<ThemedImage
  alt="PMM vmagent push, /auth_request token gate, Prometheus match[] pull, honor_labels relabeling, and Alertmanager flow"
  sources={{
    light: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/federation-flow-light.svg'),
    dark: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/federation-flow-dark.svg'),
  }}
/>

## Why Use Federation Instead of Direct Prometheus Scraping

Prometheus (`:9090`) already connects directly to Alertmanager (`:9093`), so `pmm-federate` is not replacing Alertmanager. Federation solves three specific constraints of running `pmm-server` alongside standalone `prometheus`:

<ThemedImage
  alt="Comparison of blocked direct Prometheus scrape against 127.0.0.1 vs working PMM federation into Alertmanager"
  sources={{
    light: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/federation-why-light.svg'),
    dark: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/federation-why-dark.svg'),
  }}
/>

1. PMM exporters bind only to `127.0.0.1` (`push` mode): On client hosts, `pmm-agent` runs `node_exporter` (`127.0.0.1:42000`) and `postgres_exporter` strictly on loopback and ships samples outbound via `vmagent` over HTTPS `:443`. Standalone `prometheus` on the central server cannot scrape those ports across the network unless you install duplicate standalone `node_exporter` (`:9100`) / `postgres_exporter` (`:9187`) services and open inbound firewall ports on every host.

   Verify listening sockets on a client node (`127.0.0.1` only):

   Input:

   ```bash
   sudo ss -tlnp | grep -E "4200|pmm"
   ```

   Output:

   ```text
   LISTEN 0      4096       127.0.0.1:42001      0.0.0.0:*    users:(("vmagent",pid=4198,fd=8))
   LISTEN 0      4096       127.0.0.1:42000      0.0.0.0:*    users:(("node_exporter",pid=4184,fd=3))
   LISTEN 0      4096       127.0.0.1:7777       0.0.0.0:*    users:(("pmm-agent",pid=3571,fd=6))
   LISTEN 0      4096       127.0.0.1:46789      0.0.0.0:*    users:(("pmm-agent",pid=3571,fd=3))
   ```

2. One Alertmanager pipeline across all targets: Standalone `prometheus` scrapes targets that PMM does not collect (`blackbox-exporter` ICMP/HTTP/TCP `:2380` probes, `patroni` `:8008` HA status, or Kubernetes `/federate`). Pulling OS and database health metrics into `prometheus` lets every rule (`node`, `patroni`, `blackbox`, `k8s`) evaluate in `/opt/monstack/prometheus/rules/*.yml` and route through one `alertmanager` (`:9093`) to Telegram, instead of splitting alerts between Grafana UI rules (`pmm-server`) and Prometheus YAML rules.
3. Alert-only metric filtering (`match[]`) without duplicating PMM storage: `pmm-server` keeps `30d` of high-resolution `node_exporter` and PostgreSQL QAN data for Grafana dashboards. Using `match[]` inside `pmm-federate` fetches only the metrics evaluated by alert rules into Prometheus (`15d` retention) every `30s`, keeping VictoriaMetrics serialization overhead low.

:::warning

If the `pmm-federate` scrape fails (`401`/`403` token mismatch or `pmm-server` outage), OS and PostgreSQL alert rules inside Prometheus stop receiving fresh samples. Add an alert rule for `up{job="pmm-federate"} == 0` so federation failure alerts immediately.

:::

## How Federation Works Here

| Mechanism / Directive | Purpose | Verified Behavior in PMM v3.10.0 |
| :--- | :--- | :--- |
| `metrics_path: '/prometheus/federate'` | Targets PMM's VictoriaMetrics federation proxy instead of raw `/metrics` | Requires `Admin` role; Grafana `Viewer` service account tokens return `HTTP 403` |
| `params: match[]` | Limits which series PMM exports per scrape | Prevents VictoriaMetrics from serializing all `node_exporter` metrics every cycle |
| `scrape_interval: 30s` | Poll frequency from Prometheus to PMM Server | Halves query load on PMM compared to `15s` while satisfying `1m` to `10m` alert `for:` windows |
| `honor_labels: true` | Keeps upstream labels (`job`, `node_name`, `agent_id`) as exported by PMM | Prevents Prometheus from overwriting `job` with `pmm-federate` |
| `metric_relabel_configs` | Copies `node_name` into `instance` | Replaces PMM agent UUID (`3152dfbe-...`) with hostnames (`monstack-client`) in alerts |

## 1. Create an Admin Service Account Token in PMM

Create a Grafana/PMM Service Account with the `Admin` role (verified against `/auth_request`; `Viewer` tokens receive `{"code":7,"error":"Access denied","message":"Access denied"}`):

Input:

```bash
curl -k -s -u admin:<PMM_ADMIN_PASSWORD> -X POST https://127.0.0.1:443/graph/api/serviceaccounts \
  -H 'Content-Type: application/json' \
  -d '{"name":"prom-federate","role":"Admin"}'
```

Create a bearer token for that service account ID (`<SA_ID>`):

Input:

```bash
curl -k -s -u admin:<PMM_ADMIN_PASSWORD> -X POST https://127.0.0.1:443/graph/api/serviceaccounts/<SA_ID>/tokens \
  -H 'Content-Type: application/json' \
  -d '{"name":"prom-federate-token"}'
```

Test the token directly against `/prometheus/federate`:

Input:

```bash
curl -k -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer <PMM_FEDERATION_TOKEN>" "https://127.0.0.1:443/prometheus/federate?match%5B%5D=%7Bjob%3D~%22node_exporter.*%22%2C__name__%3D~%22node_load1%22%7D"
```

Output:

```text
200
```

## 2. Configure the `pmm-federate` Scrape Job

Add `pmm-federate` inside `scrape_configs` in `/opt/monstack/prometheus/prometheus.yml` (targeting `pmm-server:8443` inside Docker network `mon_net`, or `<MONSTACK_IP>:443` from an external Prometheus):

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

Reload Prometheus without restarting the container:

Input:

```bash
curl -s -X POST http://127.0.0.1:9090/-/reload
```

## 3. Verify Federated Targets and Relabeled Series

Confirm `pmm-federate` is `up` in Prometheus targets:

Input:

```bash
curl -s "http://127.0.0.1:9090/api/v1/targets" | python3 -c "import sys,json; [print(t['labels'].get('job'), t['health']) for t in json.load(sys.stdin)['data']['activeTargets']]"
```

Output:

```text
pmm-federate up
prometheus up
```

Query `node_load1` inside Prometheus and verify `instance` holds the relabeled node name (`monstack-client`, `pmm-server`) rather than the raw agent UUID:

Input:

```bash
curl -s "http://127.0.0.1:9090/api/v1/query?query=node_load1"
```

Output:

```json
{"status":"success","data":{"resultType":"vector","result":[{"metric":{"__name__":"node_load1","agent_id":"3152dfbe-11f6-4d91-b5f2-9303fbb5f006","agent_type":"node_exporter","instance":"monstack-client","job":"node_exporter_3152dfbe-11f6-4d91-b5f2-9303fbb5f006_hr","machine_id":"6d0d35843430384bb4c589c03bf23bca","node_id":"6869b2be-2925-481f-976d-47a2eca27fe1","node_name":"monstack-client","node_type":"generic"},"value":[1797821202.500,"0.05"]},{"metric":{"__name__":"node_load1","agent_id":"8e1d5e98-b69c-4c03-8f5f-3f44724adcc6","agent_type":"node_exporter","instance":"pmm-server","job":"node_exporter_8e1d5e98-b69c-4c03-8f5f-3f44724adcc6_hr","node_id":"pmm-server","node_name":"pmm-server","node_type":"container"},"value":[1797821202.500,"0.37"]}]}}
```
