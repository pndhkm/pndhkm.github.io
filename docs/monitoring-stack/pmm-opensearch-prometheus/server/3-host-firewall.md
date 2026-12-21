# Host Firewall (UFW & DOCKER-USER)

Docker publishes container ports directly in `iptables` (`PREROUTING` / `DOCKER` chains), bypassing host `UFW` rules. Protect both host services (`22/tcp`) with `UFW` and all published Docker ports (`9200`, `9600`, `9090`, `9093`, `9115`, and optional `80`/`443`) in the `DOCKER-USER` chain.

## Port Access Policy

| Port | Service | Built-in Auth | Allowed Sources |
| :--- | :--- | :--- | :--- |
| `22` | `sshd` | Key / PAM | Operator / admin CIDR (`UFW`) |
| `443`, `80` | `pmm-server` | Yes (Grafana / PMM) | Client nodes (`pmm-agent`) + operator browsers |
| `9200` | `opensearch` | No (`DISABLE_SECURITY_PLUGIN=true`) | Loopback, Docker bridges (`mon_net`), and client nodes (`fluent-bit`) |
| `9600` | `opensearch` perf | No | Loopback and container bridges only |
| `9090` | `prometheus` | No (`--web.enable-lifecycle`) | Loopback, Docker bridges, and admin IP only |
| `9093` | `alertmanager` | No | Loopback, Docker bridges (`prometheus`), and admin IP only |
| `9115` | `blackbox-exporter` | No | Loopback and Docker bridges (`prometheus`) only |

## 1. Host Baseline (`UFW`)

Allow SSH before enabling `UFW`, then set default inbound deny:

Input:

```bash
sudo ufw allow 22/tcp
```

Input:

```bash
sudo ufw default deny incoming
```

Input:

```bash
sudo ufw default allow outgoing
```

Input:

```bash
sudo ufw --force enable
```

## 2. Container Port Filter (`DOCKER-USER` -> `MONITORING-FW`)

Create a dedicated `MONITORING-FW` chain so Docker container updates never mix with your custom filter rules:

Input:

```bash
sudo iptables -N MONITORING-FW || true
```

Flush any previous rules in `MONITORING-FW`:

Input:

```bash
sudo iptables -F MONITORING-FW
```

Permit loopback and internal Docker bridges (`br-+`, `docker0`) so Grafana, Prometheus, Blackbox Exporter, and Alertmanager communicate inside `mon_net`:

Input:

```bash
sudo iptables -A MONITORING-FW -i lo -j RETURN
```

Input:

```bash
sudo iptables -A MONITORING-FW -i br-+ -j RETURN
```

Input:

```bash
sudo iptables -A MONITORING-FW -i docker0 -j RETURN
```

Permit OpenSearch (`9200`) for each monitored client IP (`<TARGET_NODE_IP>`):

Input:

```bash
sudo iptables -A MONITORING-FW -s <TARGET_NODE_IP> -p tcp --dport 9200 -j RETURN
```

Optionally permit an operator/admin IP (`<ADMIN_IP>`) to query Prometheus (`9090`), Alertmanager (`9093`), and Blackbox Exporter (`9115`) remotely:

Input:

```bash
sudo iptables -A MONITORING-FW -s <ADMIN_IP> -p tcp -m multiport --dports 9090,9093,9115 -j RETURN
```

Drop remaining external traffic targeting unauthenticated monitoring ports (`9200`, `9600`, `9090`, `9093`, `9115`), then return unmatched packets:

Input:

```bash
sudo iptables -A MONITORING-FW -p tcp -m multiport --dports 9200,9600,9090,9093,9115 -j DROP
```

Input:

```bash
sudo iptables -A MONITORING-FW -j RETURN
```

Attach `MONITORING-FW` at the top of `DOCKER-USER`:

Input:

```bash
sudo iptables -I DOCKER-USER 1 -p tcp -m multiport --dports 9200,9600,9090,9093,9115 -j MONITORING-FW
```

## 3. Verify Rules

Inspect the jump rule in `DOCKER-USER`:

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

Inspect active allow and drop counters inside `MONITORING-FW`:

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

:::note

If IPv6 is enabled on your host, apply matching rules in `ip6tables` (`DOCKER-USER`) or bind internal UIs (`9090`, `9093`, `9115`) to `127.0.0.1:` inside `docker-compose.yml` instead of `0.0.0.0`.

:::
