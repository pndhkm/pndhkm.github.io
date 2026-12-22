#!/usr/bin/env python3
"""Monitoring stack (PMM, OpenSearch, Prometheus, Auditd, Fluent Bit, Logrotate) diagrams."""
from svg_engine import Canvas


def render_monitoring_arch(theme):
    c = Canvas(
        1480, 840,
        "PMM, OpenSearch & Prometheus Architecture",
        "Target Linux Nodes (auditd + Fluent Bit + PMM Agent + Logrotate)  ->  Central Monitoring Stack  ->  Telegram",
        "prometheus", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["teal"], "server",
            "1. Target Linux Nodes", "Ubuntu / Debian Host Agents")

    c.container(64, 144, 410, 144, th["teal"], "shield-check", "Auditd & Fluent Bit", "Kernel Audit + Log Tail")
    c.boxgrid(78, 198, 382, 76, th["teal"], 2, [
        "auditd CLI Rules", "audit.log",
        "syslog + auth.log", "Fluent Bit Shipper",
    ], gap=6)

    c.container(534, 144, 410, 144, th["green"], "prometheus", "PMM 3 Client (pmm-agent)", "Host & DB Telemetry")
    c.boxgrid(548, 198, 382, 76, th["green"], 2, [
        "pmm-agent Daemon", "node_exporter",
        "postgres_exporter", "vmagent Push",
    ], gap=6)

    c.container(1004, 144, 410, 144, th["slate"], "archive", "Logrotate & Journald Caps", "Local Disk Protection")
    c.boxgrid(1018, 198, 382, 76, th["slate"], 2, [
        "base-logs Policy", "Daily / Size Cap",
        "Journald 200M Cap", "Root FS Free Guard",
    ], gap=6)

    c.panel(36, 376, 1408, 392, th["panel_green"], th["green"], "layers",
            "2. Central Monitoring Server", "Docker Compose + Host Firewall", tx=295)

    c.container(64, 434, 410, 134, th["teal"], "database", "OpenSearch", "Centralized Audit & Syslog")
    c.boxgrid(78, 488, 382, 66, th["teal"], 3, [
        "audit-log-*", "logs-host-*", "14d ISM Policy",
    ], gap=6)

    c.container(534, 434, 410, 134, th["green"], "prometheus", "PMM Server v3", "VictoriaMetrics + Grafana UI")
    c.boxgrid(548, 488, 382, 66, th["green"], 3, [
        "Ingests vmagent", "VictoriaMetrics", "Grafana UI",
    ], gap=6)

    c.container(1004, 434, 410, 134, th["amber"], "radar", "Blackbox Exporter", "Synthetic Probes")
    c.boxgrid(1018, 488, 382, 66, th["amber"], 3, [
        "ICMP Ping", "HTTP / HTTPS", "Target Health",
    ], gap=6)

    c.container(64, 626, 410, 126, th["orange"], "prometheus", "Prometheus v3", "Federation & Alert Rules")
    c.boxgrid(78, 680, 382, 58, th["orange"], 3, [
        "Federates PMM", "Patroni Scrape", "Rule Eval",
    ], gap=6)

    c.container(534, 626, 410, 126, th["rose"], "bell", "Alertmanager", "Alert Routing & Dedup")
    c.boxgrid(548, 680, 382, 58, th["rose"], 3, [
        "Deduplicates", "Groups Alerts", "Routing Rules",
    ], gap=6)

    c.container(1004, 626, 410, 126, th["rose"], "rocket", "Telegram Bot Alerts", "On-Call ChatOps")
    c.boxgrid(1018, 680, 382, 58, th["rose"], 2, [
        "Firing Alerts", "Resolved Status",
    ], gap=6)

    # Disjoint corridors between Row 1 (568) and Row 2 (620)
    c.edge("M269,288 V428", th["teal"], "ship logs", 277, 344, anchor="start")
    c.edge("M739,288 V428", th["green"], "remote write push", 747, 344, anchor="start")
    c.edge("M534,501 H480", th["teal"], "query", 507, 489)
    c.edge("M739,568 V588 H360 V620", th["green"], "federate", 550, 582)
    c.edge("M1209,568 V606 H430 V620", th["amber"], "probe", 825, 600)
    c.edge("M474,689 H528", th["orange"], "alerts", 501, 677)
    c.edge("M944,689 H998", th["rose"], "notify", 971, 677)

    c.legend(810, [
        (th["green"], "Metrics, PMM Federation & Blackbox Probes"),
        (th["teal"], "Fluent Bit Log Shipping & Grafana Queries"),
        (th["rose"], "Prometheus Alert Evaluation & Telegram Delivery"),
    ])
    return c.build()


def render_pmm_client_flow(theme):
    c = Canvas(
        1480, 660,
        "PMM Client Metrics & Federation Flow",
        "pmm-agent -> Local Exporters -> vmagent -> PMM Server -> Prometheus -> Alertmanager",
        "prometheus", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["teal"], "server",
            "1. Client Host: PMM 3 Agents", "Local Supervision, Collection & Push Mode")

    c.container(58, 144, 410, 144, th["teal"], "activity", "1. pmm-agent Daemon", "Agent Supervisor")
    c.boxgrid(72, 198, 382, 76, th["teal"], 2, [
        "Registers Node", "Supervises Exporters",
        "pmm-agent.yaml", "TLS Auth",
    ], gap=6)

    c.container(535, 144, 410, 144, th["teal"], "database", "2. Host / DB Exporters", "Loopback Collectors")
    c.boxgrid(549, 198, 382, 76, th["teal"], 2, [
        "node_exporter", "postgres_exporter",
        "pg_stat_monitor", "Loopback Bind",
    ], gap=6)

    c.container(1012, 144, 410, 144, th["green"], "rocket", "3. vmagent", "Push-Mode Collector")
    c.boxgrid(1026, 198, 382, 76, th["green"], 2, [
        "Scrapes Local", "Batches Samples",
        "Remote Write", "HTTPS Push",
    ], gap=6)

    c.panel(36, 376, 1408, 224, th["panel_green"], th["green"], "layers",
            "2. Central Server: Storage, Federation & Alerts", "VictoriaMetrics, Prometheus & Alertmanager", tx=260)

    c.container(58, 434, 410, 144, th["green"], "prometheus", "4. PMM Server", "Time-Series & Dashboards")
    c.boxgrid(72, 488, 382, 76, th["green"], 2, [
        "VictoriaMetrics", "30d Retention",
        "Grafana UI", "/prometheus/federate",
    ], gap=6)

    c.container(535, 434, 410, 144, th["orange"], "radar", "5. Prometheus", "Federation & Rule Engine")
    c.boxgrid(549, 488, 382, 76, th["orange"], 2, [
        "Federates PMM", "Scrapes Patroni",
        "15s Rule Eval", "15d Local TSDB",
    ], gap=6)

    c.container(1012, 434, 410, 144, th["rose"], "bell", "6. Alertmanager", "Deduplication & Routing")
    c.boxgrid(1026, 488, 382, 76, th["rose"], 2, [
        "Deduplicates", "Groups Firing",
        "Routing Rules", "Telegram Bot",
    ], gap=6)

    c.edge("M468,216 H529", th["teal"], "supervise", 501, 204)
    c.edge("M945,216 H1006", th["green"], "scrape", 978, 204)
    c.edge("M1217,288 V342 H263 V428", th["green"], "remote write push", 740, 334)
    c.edge("M468,506 H529", th["orange"], "/federate", 501, 494)
    c.edge("M945,506 H1006", th["rose"], "alerts", 978, 494)

    c.legend(632, [
        (th["teal"], "Client Exporter Supervision & Local Scrape"),
        (th["green"], "vmagent Push to PMM VictoriaMetrics"),
        (th["rose"], "Prometheus PMM Federation & Alertmanager Routing"),
    ])
    return c.build()


def render_auditd_flow(theme):
    c = Canvas(
        1480, 660,
        "Auditd CLI Trace Pipeline (Per-Service Flow)",
        "Shell Session -> Kernel Audit -> auditd -> Fluent Bit -> Host Firewall -> OpenSearch",
        "shield-check", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["teal"], "user",
            "1. Target Host: Local Capture", "Shell Commands Trapped in Kernel")

    c.container(58, 144, 410, 144, th["slate"], "user", "1. Linux Shell Session", "Command Execution")
    c.boxgrid(72, 198, 382, 76, th["slate"], 2, [
        "User / Sudo CLI", "Spawns Binary",
        "execve()", "execveat()",
    ], gap=6)

    c.container(535, 144, 410, 144, th["teal"], "shield-check", "2. Kernel Audit Hook", "Syscall Interception")
    c.boxgrid(549, 198, 382, 76, th["teal"], 2, [
        "cli-activity.rules", "b64 / b32 Exit",
        "SYSCALL + EXECVE", "PROCTITLE Event",
    ], gap=6)

    c.container(1012, 144, 410, 144, th["teal"], "scroll", "3. auditd Daemon", "Enriched Disk Log")
    c.boxgrid(1026, 198, 382, 76, th["teal"], 2, [
        "AUid, UID, PID", "EXE Full Path",
        "audit.log", "Local Rotation",
    ], gap=6)

    c.panel(36, 376, 1408, 224, th["panel_green"], th["green"], "database",
            "2. Shipping, Firewall Gate & Storage", "Fluent Bit -> Host Firewall -> OpenSearch", tx=260)

    c.container(58, 434, 410, 144, th["green"], "activity", "4. Fluent Bit Agent", "Log Tail & Batch")
    c.boxgrid(72, 488, 382, 76, th["green"], 2, [
        "Tails audit.log", "SQLite Offset DB",
        "host.audit Tag", "5s JSON Flush",
    ], gap=6)

    c.container(535, 434, 410, 144, th["amber"], "shield-check", "5. Host Firewall (iptables)", "Ingress Gate")
    c.boxgrid(549, 488, 382, 76, th["amber"], 2, [
        "DOCKER-USER", "MONITORING-FW",
        "Allow Client", "Drop Unknown",
    ], gap=6)

    c.container(1012, 434, 410, 144, th["blue"], "database", "6. OpenSearch", "Central Audit Index")
    c.boxgrid(1026, 488, 382, 76, th["blue"], 2, [
        "audit-log-*", "Daily Shards",
        "REST Search API", "Dashboards",
    ], gap=6)

    c.edge("M468,216 H529", th["teal"], "execve()", 501, 204)
    c.edge("M945,216 H1006", th["teal"], "netlink", 978, 204)
    c.edge("M1217,288 V342 H263 V428", th["green"], "tail log", 740, 334)
    c.edge("M468,506 H529", th["amber"], "flush", 501, 494)
    c.edge("M945,506 H1006", th["blue"], "index", 978, 494)

    c.legend(632, [
        (th["teal"], "Kernel Syscall Hook & Netlink Audit Record"),
        (th["green"], "Fluent Bit Tailing Audit Log"),
        (th["blue"], "Firewall Gate & OpenSearch Indexing"),
    ])
    return c.build()


def render_fluent_bit_flow(theme):
    c = Canvas(
        1480, 660,
        "Fluent Bit Log Parsing & OpenSearch Shipping Flow",
        "Host Logs -> tail Input -> ISO-8601 Parser -> OpenSearch Output -> Host Firewall -> OpenSearch",
        "scroll", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["teal"], "scroll",
            "1. Client Host: Tail & Parse", "Reads Local Files, Tracks SQLite Offsets & Parses Fields")

    c.container(58, 144, 410, 144, th["slate"], "scroll", "1. Host Log Files", "System & Auth Sources")
    c.boxgrid(72, 198, 382, 76, th["slate"], 2, [
        "audit.log", "auth.log",
        "syslog", "auditd / PAM / rsyslog",
    ], gap=6)

    c.container(535, 144, 410, 144, th["teal"], "activity", "2. Fluent Bit tail Input", "Offset Tracking")
    c.boxgrid(549, 198, 382, 76, th["teal"], 2, [
        "host.audit", "host.auth",
        "host.syslog", "SQLite Offset DB",
    ], gap=6)

    c.container(1012, 144, 410, 144, th["teal"], "scan", "3. ISO-8601 Syslog Parser", "Structured Extraction")
    c.boxgrid(1026, 198, 382, 76, th["teal"], 2, [
        "parsers.conf", "Time & Host",
        "Process Field", "Message Extract",
    ], gap=6)

    c.panel(36, 376, 1408, 224, th["panel_green"], th["green"], "database",
            "2. Batch Shipping, Firewall & Storage", "Ships Structured Batches Through Host Firewall", tx=260)

    c.container(58, 434, 410, 144, th["green"], "rocket", "4. OpenSearch Output", "Batch & Retry")
    c.boxgrid(72, 488, 382, 76, th["green"], 2, [
        "5s Flush Interval", "Retry Limit",
        "Mem Buffer", "Index Split",
    ], gap=6)

    c.container(535, 434, 410, 144, th["amber"], "shield-check", "5. Host Firewall (iptables)", "Client Allowlist")
    c.boxgrid(549, 488, 382, 76, th["amber"], 2, [
        "MONITORING-FW", "Ingress Filter",
        "Allow Client", "Drop Unknown",
    ], gap=6)

    c.container(1012, 434, 410, 144, th["blue"], "database", "6. OpenSearch", "Index & Retention")
    c.boxgrid(1026, 488, 382, 76, th["blue"], 2, [
        "audit-log-*", "logs-host-*",
        "14d ISM Policy", "Auto-Delete",
    ], gap=6)

    c.edge("M468,216 H529", th["teal"], "inotify", 501, 204)
    c.edge("M945,216 H1006", th["teal"], "parse", 978, 204)
    c.edge("M1217,288 V342 H263 V428", th["green"], "flush 5s", 740, 334)
    c.edge("M468,506 H529", th["amber"], "ship", 501, 494)
    c.edge("M945,506 H1006", th["blue"], "index", 978, 494)

    c.legend(632, [
        (th["teal"], "Tail Files via SQLite DB & Extract Fields"),
        (th["green"], "Flush Structured Record Batches"),
        (th["blue"], "Firewall Filter & OpenSearch Indexing"),
    ])
    return c.build()


def render_logrotate_flow(theme):
    c = Canvas(
        1480, 660,
        "Local Log Rotation & Journald Disk Cap Flow",
        "Two Independent Disk Guards: Text Logs Rotated via logrotate + Binary Journals Capped by systemd-journald",
        "archive", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["teal"], "archive",
            "1. Text Log Rotation (logrotate)", "Daily / Size Policy in base-logs")

    c.container(58, 144, 410, 144, th["teal"], "refresh-cw", "1. logrotate.timer", "Scheduled Execution")
    c.boxgrid(72, 198, 382, 76, th["teal"], 2, [
        "Daily Trigger", "Reads base-logs",
        "Status State", "Timer Unit",
    ], gap=6)

    c.container(535, 144, 410, 144, th["teal"], "shield-check", "2. logrotate (su root syslog)", "Age & Size Check")
    c.boxgrid(549, 198, 382, 76, th["teal"], 2, [
        "Daily Age Check", "Maxsize Cap",
        "Safe Ownership", "Log Dir Policy",
    ], gap=6)

    c.container(1012, 144, 410, 144, th["green"], "archive", "3. Archive & Signal Reload", "Compress & Rotate")
    c.boxgrid(1026, 198, 382, 76, th["green"], 2, [
        "Gzip (.gz)", "Rotate 7 (dateext)",
        "Fresh Log File", "Reload rsyslog",
    ], gap=6)

    c.panel(36, 376, 1408, 224, th["panel_amber"], th["amber"], "database",
            "2. Binary Journal Cap (systemd-journald)", "Storage Cap Enforced in journald size.conf")

    c.container(58, 434, 410, 144, th["slate"], "server", "4. Kernel & Unit Producers", "Binary Event Stream")
    c.boxgrid(72, 488, 382, 76, th["slate"], 2, [
        "systemd Services", "Kernel kmsg",
        "Unit stdout", "Journal Socket",
    ], gap=6)

    c.container(535, 434, 410, 144, th["amber"], "layers", "5. systemd-journald", "Policy Enforcement")
    c.boxgrid(549, 488, 382, 76, th["amber"], 2, [
        "size.conf Drop-In", "SystemMaxUse Cap",
        "7d MaxRetention", "Rate Guard",
    ], gap=6)

    c.container(1012, 434, 410, 144, th["green"], "shield-check", "6. Vacuum & Free-Space Guard", "Root FS Protection")
    c.boxgrid(1026, 488, 382, 76, th["green"], 2, [
        "Purge Oldest", "Enforce 200M Cap",
        "Reserve 500M Free", "Prevent Full Disk",
    ], gap=6)

    c.edge("M468,216 H529", th["teal"], "daily", 501, 204)
    c.edge("M945,216 H1006", th["green"], "rotate", 978, 204)
    c.edge("M468,506 H529", th["amber"], "socket", 501, 494)
    c.edge("M945,506 H1006", th["green"], "vacuum", 978, 494)

    c.legend(632, [
        (th["teal"], "Daily Text Log Rotation, Compression & rsyslog Signal"),
        (th["amber"], "Continuous Binary Journal Cap & Root FS Free Guard"),
    ])
    return c.build()


def render_federation_flow(theme):
    c = Canvas(
        1480, 660,
        "PMM to Prometheus Federation Mechanics",
        "vmagent Push -> PMM Storage -> Auth Proxy -> Prometheus match[] Pull -> Relabel -> Alertmanager",
        "prometheus", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_green"], th["green"], "prometheus",
            "1. PMM Server: Push Storage & Auth Proxy", "Stores Raw vmagent Metrics & Serves Filtered Series")

    c.container(58, 144, 410, 144, th["green"], "rocket", "1. Client vmagent Push", "Outbound Telemetry")
    c.boxgrid(72, 198, 382, 76, th["green"], 2, [
        "node_exporter", "postgres_exporter",
        "HTTPS Push", "Remote Write",
    ], gap=6)

    c.container(535, 144, 410, 144, th["green"], "database", "2. PMM Time-Series Store", "VictoriaMetrics")
    c.boxgrid(549, 198, 382, 76, th["green"], 2, [
        "UUID agent_id", "node_name Label",
        "agent_type", "device Label",
    ], gap=6)

    c.container(1012, 144, 410, 144, th["amber"], "shield-check", "3. PMM Nginx Auth Proxy", "Authenticated Federate")
    c.boxgrid(1026, 198, 382, 76, th["amber"], 2, [
        "/auth_request", "Bearer Token",
        "Admin Role Req", "Viewer -> Denied",
    ], gap=6)

    c.panel(36, 376, 1408, 224, th["panel_blue"], th["orange"], "radar",
            "2. Standalone Prometheus: Pull, Relabel & Alerting", "Pulls Alert Metrics Only, Swaps UUID -> Hostname", tx=260)

    c.container(58, 434, 410, 144, th["orange"], "radar", "4. Prometheus match[] Scrape", "Filtered Pull")
    c.boxgrid(72, 488, 382, 76, th["orange"], 2, [
        "Polls /federate", "30s Scrape",
        "match[] Filter", "Alert Series Only",
    ], gap=6)

    c.container(535, 434, 410, 144, th["teal"], "tag", "5. honor_labels & Relabel", "Identity Normalization")
    c.boxgrid(549, 488, 382, 76, th["teal"], 2, [
        "Keep Job Label", "node_name -> inst",
        "Swap UUID", "Readable Host",
    ], gap=6)

    c.container(1012, 434, 410, 144, th["rose"], "bell", "6. Alert Rule & Alertmanager", "Evaluation & Dispatch")
    c.boxgrid(1026, 488, 382, 76, th["rose"], 2, [
        "Rule Evaluation", "Named Instances",
        "Alertmanager", "Telegram Bot",
    ], gap=6)

    c.edge("M468,216 H529", th["green"], "push", 501, 204)
    c.edge("M945,216 H1006", th["amber"], "export", 978, 204)
    c.edge("M1217,288 V342 H263 V428", th["orange"], "200 /federate match[]", 740, 334)
    c.edge("M468,506 H529", th["teal"], "series", 501, 494)
    c.edge("M945,506 H1006", th["rose"], "alerts", 978, 494)

    c.legend(632, [
        (th["green"], "Client vmagent Push to PMM Storage"),
        (th["amber"], "PMM /auth_request Admin Bearer Validation"),
        (th["orange"], "Prometheus match[] Pull, Relabel & Alerting"),
    ])
    return c.build()


def render_federation_why(theme):
    c = Canvas(
        1480, 660,
        "Why Direct Prometheus Scrape Fails vs PMM Federation",
        "Loopback-Only PMM Exporters Block Direct Pulls; Federation Supplies Alert Series Without Duplicate Agents",
        "shield-check", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_rose"], th["rose"], "shield-check",
            "1. Without Federation: Direct Scrape Fails", "Exporters Bound to Loopback Only")

    c.container(58, 144, 410, 144, th["orange"], "radar", "Prometheus Direct Pull", "Remote Scrape Attempt")
    c.boxgrid(72, 198, 382, 76, th["orange"], 2, [
        "Tries HTTP Pull", "Target Host",
        "No Direct Exporter", "No Inbound Rule",
    ], gap=6)

    c.container(535, 144, 410, 144, th["slate"], "shield-check", "Client Loopback Bind", "Security Isolation")
    c.boxgrid(549, 198, 382, 76, th["slate"], 2, [
        "Loopback Only", "No Public Bind",
        "SYN Rejected", "Conn Refused",
    ], gap=6)

    c.container(1012, 144, 410, 144, th["rose"], "bell", "Result: Zero Data & Blind Alerts", "Silent Rules")
    c.boxgrid(1026, 198, 382, 76, th["rose"], 2, [
        "Zero OS Samples", "Zero DB Samples",
        "Rules Stay Silent", "Missed Outages",
    ], gap=6)

    c.panel(36, 376, 1408, 224, th["panel_green"], th["green"], "prometheus",
            "2. With Federation: Unified Alert Pipeline", "Outbound Push + Filtered match[] Pull")

    c.container(58, 434, 410, 144, th["teal"], "rocket", "Client vmagent Push", "Zero Inbound Needed")
    c.boxgrid(72, 488, 382, 76, th["teal"], 2, [
        "Scrapes Loopback", "Collects Local",
        "Outbound HTTPS", "Remote Write",
    ], gap=6)

    c.container(535, 434, 410, 144, th["green"], "database", "PMM Server + match[]", "Central Store & Filter")
    c.boxgrid(549, 488, 382, 76, th["green"], 2, [
        "30d VictoriaMetrics", "Alert Series Only",
        "/federate API", "Token Protected",
    ], gap=6)

    c.container(1012, 434, 410, 144, th["orange"], "bell", "Prometheus -> Alertmanager", "Unified Alerting")
    c.boxgrid(1026, 488, 382, 76, th["orange"], 2, [
        "PMM + Blackbox", "Patroni + K8s",
        "Unified Rules", "Telegram Alerts",
    ], gap=6)

    c.edge("M468,216 H529", th["rose"], "blocked", 501, 204)
    c.edge("M945,216 H1006", th["rose"], "0 data", 978, 204)
    c.edge("M468,506 H529", th["green"], "push", 501, 494)
    c.edge("M945,506 H1006", th["orange"], "match[]", 978, 494)

    c.legend(632, [
        (th["rose"], "Direct Scrape Blocked (Loopback Only) -> Blind Alerts"),
        (th["green"], "Working Path: vmagent Push -> PMM match[] -> Alertmanager -> Telegram"),
    ])
    return c.build()
