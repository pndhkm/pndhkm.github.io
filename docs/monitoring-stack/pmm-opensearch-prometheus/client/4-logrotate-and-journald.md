import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# Logrotate & Journald Caps

Bound local log growth on monitored hosts alongside `fluent-bit` forwarding.

<ThemedImage
  alt="Local text logrotate pipeline and systemd-journald disk cap flow"
  sources={{
    light: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/logrotate-flow-light.svg'),
    dark: useBaseUrl('/img/monitoring-stack/pmm-opensearch-prometheus/logrotate-flow-dark.svg'),
  }}
/>

- What it manages: `/var/log/syslog`, `/var/log/auth.log`, `/var/log/kern.log`, `/var/log/messages`, `/var/log/user.log`, `/var/log/mail.log`, `/var/log/cron.log`, `/var/log/fluent-bit/*.log`, and `systemd-journald` binary journals.
- Function: Rotates logs daily (`7` days, compressed, `100M` early trigger) and caps journal storage at `200M` so verbose host activity never fills the root filesystem.

## 1. Configure `logrotate`

Ensure `logrotate` is installed:

Input:

```bash
sudo apt update
```

Input:

```bash
sudo apt install -y logrotate
```

Create `/etc/logrotate.d/base-logs` (`su root syslog` is required on Ubuntu 24.04 because `/var/log` is owned by `root:syslog` with `0775` permissions):

```text
/var/log/syslog
/var/log/auth.log
/var/log/kern.log
/var/log/messages
/var/log/user.log
/var/log/mail.log
/var/log/cron.log {
    su root syslog
    daily
    rotate 7
    maxsize 100M
    compress
    delaycompress
    missingok
    notifempty
    dateext
    create 0640 syslog adm
    sharedscripts
    postrotate
        invoke-rc.d rsyslog rotate > /dev/null 2>&1 || true
    endscript
}

/var/log/fluent-bit/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    dateext
    copytruncate
}
```

Remove `/etc/logrotate.d/rsyslog` to avoid `duplicate log entry` errors and test in dry-run mode:

Input:

```bash
sudo rm -f /etc/logrotate.d/rsyslog
```

Input:

```bash
sudo logrotate -d /etc/logrotate.d/base-logs
```

Output:

```text
warning: logrotate in debug mode does nothing except printing debug messages!  Consider using verbose mode (-v) instead if this is not what you want.

reading config file /etc/logrotate.d/base-logs
Reading state from file: /var/lib/logrotate/status
state file /var/lib/logrotate/status does not exist
Allocating hash table for state file, size 64 entries

Handling 2 logs

rotating pattern: /var/log/syslog
/var/log/auth.log
/var/log/kern.log
/var/log/messages
/var/log/user.log
/var/log/mail.log
/var/log/cron.log  after 1 days (7 rotations)
empty log files are not rotated, log files >= 104857600 are rotated earlier, old logs are removed
switching euid from 0 to 0 and egid from 0 to 102 (pid 13644)
considering log /var/log/syslog
Creating new state
  Now: 2026-12-20 19:07
  Last rotated at 2026-12-20 19:00
  log does not need rotating (log has already been rotated)
considering log /var/log/auth.log
Creating new state
  Now: 2026-12-20 19:07
  Last rotated at 2026-12-20 19:00
  log does not need rotating (log has already been rotated)
considering log /var/log/kern.log
Creating new state
  Now: 2026-12-20 19:07
  Last rotated at 2026-12-20 19:00
  log does not need rotating (log has already been rotated)
considering log /var/log/messages
  log /var/log/messages does not exist -- skipping
Creating new state
considering log /var/log/user.log
  log /var/log/user.log does not exist -- skipping
Creating new state
considering log /var/log/mail.log
  log /var/log/mail.log does not exist -- skipping
Creating new state
considering log /var/log/cron.log
  log /var/log/cron.log does not exist -- skipping
Creating new state
not running postrotate script, since no logs were rotated
switching euid from 0 to 0 and egid from 102 to 0 (pid 13644)

rotating pattern: /var/log/fluent-bit/*.log  after 1 days (7 rotations)
empty log files are not rotated, old logs are removed
considering log /var/log/fluent-bit/*.log
Creating new state
```

## 2. Cap `systemd-journald` Disk Usage

Create the drop-in directory first (absent by default on stock Ubuntu 24.04):

Input:

```bash
sudo mkdir -p /etc/systemd/journald.conf.d
```

Create `/etc/systemd/journald.conf.d/size.conf`:

```ini
[Journal]
SystemMaxUse=200M
SystemKeepFree=500M
MaxRetentionSec=7day
```

Restart `systemd-journald` to apply the cap:

Input:

```bash
sudo systemctl restart systemd-journald
```
