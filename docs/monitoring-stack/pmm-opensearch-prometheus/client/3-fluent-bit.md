import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# Fluent Bit (Log Shipping)

Install `fluent-bit` on each client host to collect and forward audit, authentication, and system logs to the monitoring server.

<ThemedImage
  alt="Fluent Bit log tail, ISO-8601 parsing, host iptables firewall, and OpenSearch shipping flow"
  sources={{
    light: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/fluent-bit-flow-light.svg'),
    dark: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/fluent-bit-flow-dark.svg'),
  }}
/>

- What it monitors: Tails `/var/log/audit/audit.log`, `/var/log/auth.log`, and `/var/log/syslog` with SQLite offset tracking (`/var/lib/fluent-bit/*.db`).
- Function: Parses Ubuntu 24.04 ISO-8601 syslog fields (`hostname`, `process`, `pid`, `message`) and ships structured batches over TCP port `9200` to OpenSearch indices `audit-log-*` and `logs-host-*`.

## 1. Install `fluent-bit`

Add the official Fluent Bit APT repository keyring on Ubuntu 24.04 (`noble`):

Input:

```bash
curl -fsSL https://packages.fluentbit.io/fluentbit.key | sudo gpg --dearmor -o /usr/share/keyrings/fluentbit-keyring.gpg
```

Add the APT source list, refresh metadata, and install `fluent-bit`:

Input:

```bash
echo "deb [signed-by=/usr/share/keyrings/fluentbit-keyring.gpg] https://packages.fluentbit.io/ubuntu/noble noble main" | sudo tee /etc/apt/sources.list.d/fluent-bit.list
```

Input:

```bash
sudo apt update
```

Input:

```bash
sudo apt install -y fluent-bit
```

## 2. Configure Parsers & OpenSearch Forwarding

Create `/etc/fluent-bit/parsers.conf` (Ubuntu 24.04 writes ISO-8601 timestamps into `/var/log/syslog` and `/var/log/auth.log`):

```ini
[PARSER]
    Name        syslog
    Format      regex
    Regex       ^(?<time>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})) (?<hostname>\S+) (?<process>[^\[:\s]+)(?:\[(?<pid>\d+)\])?: (?<message>.*)$
    Time_Key    time
    Time_Format %Y-%m-%dT%H:%M:%S.%L%z
    Time_Keep   On

[PARSER]
    Name        json
    Format      json
    Time_Key    time
    Time_Format %Y-%m-%dT%H:%M:%S.%L%z
    Time_Keep   On
```

Create `/etc/fluent-bit/fluent-bit.conf` to ship `/var/log/audit/audit.log`, `/var/log/auth.log`, and `/var/log/syslog` to OpenSearch on `<MONSTACK_IP>:9200`:

```ini
[SERVICE]
    Flush         5
    Log_Level     info
    Daemon        off
    Parsers_File  /etc/fluent-bit/parsers.conf
    HTTP_Server   On
    HTTP_Listen   127.0.0.1
    HTTP_Port     2020

[INPUT]
    Name              tail
    Tag               host.audit
    Path              /var/log/audit/audit.log
    DB                /var/lib/fluent-bit/audit.db
    Mem_Buf_Limit     5MB
    Skip_Long_Lines   On
    Refresh_Interval  5

[INPUT]
    Name              tail
    Tag               host.auth
    Path              /var/log/auth.log
    Parser            syslog
    DB                /var/lib/fluent-bit/auth.db
    Mem_Buf_Limit     5MB
    Skip_Long_Lines   On

[INPUT]
    Name              tail
    Tag               host.syslog
    Path              /var/log/syslog
    Parser            syslog
    DB                /var/lib/fluent-bit/syslog.db
    Mem_Buf_Limit     5MB
    Skip_Long_Lines   On

[OUTPUT]
    Name              opensearch
    Match             host.audit
    Host              <MONSTACK_IP>
    Port              9200
    Logstash_Format   On
    Logstash_Prefix   audit-log
    Suppress_Type_Name On
    Retry_Limit       3

[OUTPUT]
    Name              opensearch
    Match             host.auth
    Host              <MONSTACK_IP>
    Port              9200
    Logstash_Format   On
    Logstash_Prefix   logs-host
    Suppress_Type_Name On
    Retry_Limit       3

[OUTPUT]
    Name              opensearch
    Match             host.syslog
    Host              <MONSTACK_IP>
    Port              9200
    Logstash_Format   On
    Logstash_Prefix   logs-host
    Suppress_Type_Name On
    Retry_Limit       3
```

## 3. Start & Verify Ingestion

Create the Fluent Bit state directory and start the daemon:

Input:

```bash
sudo mkdir -p /var/lib/fluent-bit
```

Input:

```bash
sudo systemctl enable --now fluent-bit
```

Output:

```text
Created symlink /etc/systemd/system/multi-user.target.wants/fluent-bit.service → /usr/lib/systemd/system/fluent-bit.service.
```

Verify active Fluent Bit status:

Input:

```bash
sudo systemctl status fluent-bit --no-pager
```

Output:

```text
● fluent-bit.service - Fluent Bit
     Loaded: loaded (/usr/lib/systemd/system/fluent-bit.service; enabled; preset: enabled)
     Active: active (running) since Sun 2026-12-20 19:37:51 WIB; 10s ago
       Docs: https://docs.fluentbit.io/manual/
   Main PID: 4314 (fluent-bit)
      Tasks: 4 (limit: 1050)
     Memory: 12.9M (peak: 13.1M)
        CPU: 37ms
     CGroup: /system.slice/fluent-bit.service
             └─4314 /opt/fluent-bit/bin/fluent-bit -c //etc/fluent-bit/fluent-bit.conf

Dec 20 19:37:51 monstack-client fluent-bit[4314]: [2026/12/20 19:37:51.808] [ info] [input:tail:tail.1] db: delete unmonitored stale inodes from the database: count=0
```

Verify on the central monitoring host that OpenSearch stores parsed fields (`hostname`, `process`, `message`) from the client:

Input:

```bash
curl -s "http://127.0.0.1:9200/logs-host-*/_search?q=hostname:monstack-client&size=1&pretty"
```

Output:

```json
{
  "took" : 14,
  "timed_out" : false,
  "_shards" : {
    "total" : 1,
    "successful" : 1,
    "skipped" : 0,
    "failed" : 0
  },
  "hits" : {
    "total" : {
      "value" : 55,
      "relation" : "eq"
    },
    "max_score" : 0.01793734,
    "hits" : [
      {
        "_index" : "logs-host-2026.12.20",
        "_id" : "FSt2k6IBvsEyr5nWCDw2",
        "_score" : 0.01793734,
        "_source" : {
          "@timestamp" : "2026-12-20T12:38:31.022Z",
          "time" : "2026-12-20T12:38:31.022417+00:00",
          "hostname" : "monstack-client",
          "process" : "sudo",
          "message" : "pam_unix(sudo:session): session closed for user root"
        }
      }
    ]
  }
}
```
