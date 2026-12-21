# Host Prep & Kernel Tuning

Prepare the central monitoring server with Docker Engine, Docker Compose, OpenSearch memory-map limits, compaction tuning, and persistent Transparent Huge Pages (`THP`) deactivation.

## 1. Install Docker Engine & Compose

Update package metadata and install prerequisite tools on Ubuntu/Debian:

Input:

```bash
sudo apt update
```

Input:

```bash
sudo apt install -y ca-certificates curl gnupg
```

Install Docker using the official convenience script:

Input:

```bash
curl -fsSL https://get.docker.com | sudo sh
```

Enable Docker on boot:

Input:

```bash
sudo systemctl enable --now docker
```

Add your user to the `docker` group, then run `newgrp docker` (or reconnect your SSH session) before invoking `docker` without `sudo`:

Input:

```bash
sudo usermod -aG docker "$USER"
```

Verify Docker Engine and Compose versions:

Input:

```bash
docker --version
```

Output:

```text
Docker version 29.10.2, build 57d3ebd
```

Input:

```bash
docker compose version
```

Output:

```text
Docker Compose version v5.8.1
```

## 2. Configure Kernel Parameters for OpenSearch & PMM

OpenSearch requires `vm.max_map_count` set to at least `262144`. Disabling proactive compaction (`vm.compaction_proactiveness=0`) and lowering swappiness (`vm.swappiness=10`) reduces `kcompactd0` CPU stalls under VictoriaMetrics and OpenSearch load.

Create `/etc/sysctl.d/99-monstack-tuning.conf`:

```ini
vm.max_map_count=262144
vm.compaction_proactiveness=0
vm.swappiness=10
```

Apply sysctl settings immediately:

Input:

```bash
sudo sysctl --system
```

Confirm the three tuning keys are active:

Input:

```bash
sudo sysctl vm.max_map_count vm.compaction_proactiveness vm.swappiness
```

Output:

```text
vm.max_map_count = 262144
vm.compaction_proactiveness = 0
vm.swappiness = 10
```

## 3. Disable Transparent Huge Pages (THP)

Database and time-series workloads (`ClickHouse`, `VictoriaMetrics`, `OpenSearch`) recommend disabling Transparent Huge Pages persistently across reboots.

Create `/etc/systemd/system/monstack-thp.service`:

```ini
[Unit]
Description=Disable Transparent Huge Pages for Monstack
DefaultDependencies=no
After=sysinit.target local-fs.target
Before=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/bin/sh -c 'echo never > /sys/kernel/mm/transparent_hugepage/enabled'
ExecStart=/bin/sh -c 'echo never > /sys/kernel/mm/transparent_hugepage/defrag'

[Install]
WantedBy=basic.target
```

Reload systemd unit files:

Input:

```bash
sudo systemctl daemon-reload
```

Enable and run the unit:

Input:

```bash
sudo systemctl enable --now monstack-thp.service
```

Output:

```text
Created symlink /etc/systemd/system/basic.target.wants/monstack-thp.service → /etc/systemd/system/monstack-thp.service.
```

Verify THP reads `[never]`:

Input:

```bash
cat /sys/kernel/mm/transparent_hugepage/enabled
```

Output:

```text
always madvise [never]
```
