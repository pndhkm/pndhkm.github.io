import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# Auditd (CLI Activity)

Install Linux `auditd` on each monitored node to capture command execution at the kernel syscall boundary.

<ThemedImage
  alt="Linux auditd command execution capture flow from shell input to OpenSearch"
  sources={{
    light: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/auditd-flow-light.svg'),
    dark: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/auditd-flow-dark.svg'),
  }}
/>

- What it monitors: `execve` and `execveat` syscalls on both `b64` and `b32` architectures tagged with key `cli_activity`.
- Function: Writes an immutable-style process execution trail (`/var/log/audit/audit.log`, `ENRICHED` format) capped at `50` MB x `10` rotated files for shipping by Fluent Bit.

## 1. Install & Configure `auditd`

Update APT metadata and install `auditd`:

Input:

```bash
sudo apt update
```

Input:

```bash
sudo apt install -y auditd
```

Update `/etc/audit/auditd.conf` with `ENRICHED` resolution and bounded local rotation (`50` MB x `10` files):

```ini
local_events = yes
write_logs = yes
log_file = /var/log/audit/audit.log
log_group = adm
log_format = ENRICHED
flush = INCREMENTAL_ASYNC
freq = 50
max_log_file = 50
num_logs = 10
max_log_file_action = ROTATE
name_format = HOSTNAME
```

Create `/etc/audit/rules.d/cli-activity.rules`:

```ini
-D
-b 8192
-f 1
-r 0

-a always,exit -F arch=b64 -S execve,execveat -k cli_activity
-a always,exit -F arch=b32 -S execve,execveat -k cli_activity
```

## 2. Load Rules & Verify

Remove the OS default `/etc/audit/rules.d/audit.rules` file, load kernel rules, and enable `auditd`:

Input:

```bash
sudo rm -f /etc/audit/rules.d/audit.rules
```

Input:

```bash
sudo augenrules --load
```

Input:

```bash
sudo systemctl enable --now auditd
```

Confirm `cli_activity` rules are loaded in the kernel:

Input:

```bash
sudo auditctl -l
```

Output:

```text
-a always,exit -F arch=b64 -S execve,execveat -F key=cli_activity
-a always,exit -F arch=b32 -S execve,execveat -F key=cli_activity
```
