---
sidebar_position: 99
---

# Validation & Troubleshooting

Verify every central container, health endpoint, and client-to-server log index, then diagnose firewall blocks or PMM credential issues.

## 1. Health Checks

Verify all five Docker containers on the central monitoring host:

Input:

```bash
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

Output:

```text
NAMES               STATUS                    PORTS
pmm-server          Up 40 seconds (healthy)   0.0.0.0:80->8080/tcp, [::]:80->8080/tcp, 0.0.0.0:443->8443/tcp, [::]:443->8443/tcp
alertmanager        Up 40 seconds             0.0.0.0:9093->9093/tcp, [::]:9093->9093/tcp
prometheus          Up 41 seconds             0.0.0.0:9090->9090/tcp, [::]:9090->9090/tcp
opensearch          Up 40 seconds             9300/tcp, 0.0.0.0:9200->9200/tcp, 9650/tcp, 127.0.0.1:9600->9600/tcp
blackbox-exporter   Up 41 seconds             0.0.0.0:9115->9115/tcp, [::]:9115->9115/tcp
```

Check PMM / Grafana API health (`200`):

Input:

```bash
curl -k -s -o /dev/null -w "%{http_code}\n" https://127.0.0.1:443/graph/api/health
```

Output:

```text
200
```

Check OpenSearch cluster health and ingested log indices:

Input:

```bash
curl -s http://127.0.0.1:9200/_cluster/health?pretty
```

Output:

```json
{
  "cluster_name" : "opensearch-cluster",
  "status" : "yellow",
  "timed_out" : false,
  "number_of_nodes" : 1,
  "number_of_data_nodes" : 1,
  "discovered_master" : true,
  "discovered_cluster_manager" : true,
  "active_primary_shards" : 2,
  "active_shards" : 2,
  "relocating_shards" : 0,
  "initializing_shards" : 0,
  "unassigned_shards" : 1,
  "delayed_unassigned_shards" : 0,
  "number_of_pending_tasks" : 0,
  "number_of_in_flight_fetch" : 0,
  "task_max_waiting_in_queue_millis" : 0,
  "active_shards_percent_as_number" : 66.66666666666666
}
```

Input:

```bash
curl -s http://127.0.0.1:9200/_cat/indices?v
```

Output:

```text
health status index                     uuid                   pri rep docs.count docs.deleted store.size pri.store.size
green  open   .opensearch-observability gb1VS_EVRjCthsTtna9afA   1   0          0            0       208b           208b
yellow open   audit-log-2026.12.20      rWiBrlSTQjWQwhUSJbIxIg   1   1         24            0     16.5kb         16.5kb
yellow open   logs-host-2026.12.20      wX3yzg5GQdOguVe4G5Mq8A   1   1          7            0      8.2kb          8.2kb
```

Check Prometheus and Alertmanager health endpoints:

Input:

```bash
curl -s http://127.0.0.1:9090/-/healthy
```

Output:

```text
Prometheus Server is Healthy.
```

Input:

```bash
curl -s http://127.0.0.1:9093/-/healthy
```

Output:

```text
OK
```

## 2. Troubleshooting

### 1. OpenSearch Connection Timeout from Client Nodes

#### Condition

`fluent-bit` on target hosts logs `connection timeout` on port `9200`, while `curl http://127.0.0.1:9200/_cluster/health` succeeds locally on the monitoring host.

#### Debug

Inspect the `DOCKER-USER` and `MONITORING-FW` chains on the monitoring host:

Input:

```bash
sudo iptables -L DOCKER-USER -n -v
```

Output:

```text
Chain DOCKER-USER (1 references)
 pkts bytes target     prot opt in     out     source               destination
   45  188K MONITORING-FW  6    --  *      *       0.0.0.0/0            0.0.0.0/0            multiport dports 9200,9600,9090,9093,9115
```

Input:

```bash
sudo iptables -L MONITORING-FW -n -v
```

Output:

```text
Chain MONITORING-FW (1 references)
 pkts bytes target     prot opt in     out     source               destination
    0     0 RETURN     0    --  lo     *       0.0.0.0/0            0.0.0.0/0
    0     0 RETURN     0    --  br-+   *       0.0.0.0/0            0.0.0.0/0
    0     0 RETURN     0    --  docker0 *       0.0.0.0/0            0.0.0.0/0
   39  187K RETURN     6    --  *      *       10.200.50.189        0.0.0.0/0            tcp dpt:9200
    6   360 DROP       6    --  *      *       0.0.0.0/0            0.0.0.0/0            multiport dports 9200,9600,9090,9093,9115
    0     0 RETURN     0    --  *      *       0.0.0.0/0            0.0.0.0/0
```

#### Solve

Insert an allow rule for the missing client IP above the `DROP` line in `MONITORING-FW`:

Input:

```bash
sudo iptables -I MONITORING-FW 1 -s <MISSING_NODE_IP> -p tcp --dport 9200 -j RETURN
```

### 2. Reset PMM / Grafana Admin Password

#### Condition

Admin login to PMM (`https://<MONSTACK_IP>:443`) fails after volume restore or password rotation.

#### Debug

Test API credentials against PMM:

Input:

```bash
curl -k -s -o /dev/null -w "%{http_code}\n" -u admin:<PASSWORD> https://127.0.0.1:443/graph/api/org
```

Output:

```text
200
```

#### Solve

Update the admin password inside `pmm-server` and restart Grafana:

Input:

```bash
docker exec pmm-server change-admin-password '<NEW_PASSWORD>'
```

Input:

```bash
docker exec pmm-server supervisorctl restart grafana
```

Output:

```text
grafana: stopped
grafana: started
```
