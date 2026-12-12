---
sidebar_position: 3
---

# Multipass VMs, PKI & Baseline Hardening

Provision the 8 Ubuntu 24.04 VMs, generate a local Root CA + SAN certificate for `harbor.lab.local`, generate the Ansible inventory, and apply baseline hardening + MTU `1300`.

---

## 1. Launch the 8 Multipass VMs

Stop unused VMs to free host RAM, then run `up.sh` to create SSH keys, `2G` swapfiles, and the 8 instances sequentially.

Input:

```bash
multipass stop <unused-vms>
cd multipass
./scripts/up.sh
```

Output:

```text
Name                    State             IPv4             Image
harbor-01               Running           10.200.50.105    Ubuntu 24.04 LTS
k3s-master-01           Running           10.200.50.111    Ubuntu 24.04 LTS
k3s-master-02           Running           10.200.50.25     Ubuntu 24.04 LTS
k3s-master-03           Running           10.200.50.168    Ubuntu 24.04 LTS
k3s-worker-01           Running           10.200.50.133    Ubuntu 24.04 LTS
k3s-worker-02           Running           10.200.50.198    Ubuntu 24.04 LTS
k3s-worker-03           Running           10.200.50.103    Ubuntu 24.04 LTS
runner-01               Running           10.200.50.241    Ubuntu 24.04 LTS
```

> Cloud-init templates are rendered inside `multipass/.cloud-init/` instead of `/tmp/` because Snap-confined Multipass cannot read `/tmp/`.

---

## 2. Generate Lab PKI, `/etc/hosts`, and Ansible Inventory

Generate `lab-ca.crt` + `harbor.crt` (`SAN: harbor.lab.local, 10.200.50.105`), distribute trust certs and `/etc/hosts` via direct SSH, then write `iac/ansible/inventory/nonprod/hosts`.

Input:

```bash
./scripts/pki.sh
./scripts/inventory.sh
```

---

## 3. Run Baseline Hardening & MTU `1300` (`common.yml`)

Apply timezone, SSH hardening, Fail2Ban, logrotate, and set interface MTU to `1300` (prevents PMTU TLS blackholes when traffic exits through a host VPN tunnel `tun0`).

Input:

```bash
cd ../iac/ansible
ansible-playbook -i inventory/shared -i inventory/nonprod plays/common.yml
```

Output:

```text
TASK [common : MTU | Apply MTU 1300 immediately on primary interface] **********
changed: [harbor-01]
changed: [k3s-master-01]
changed: [k3s-master-02]
changed: [k3s-master-03]
changed: [k3s-worker-01]
changed: [k3s-worker-02]
changed: [k3s-worker-03]
changed: [runner-01]

PLAY RECAP *********************************************************************
harbor-01                  : ok=24   changed=5    unreachable=0    failed=0
k3s-master-01              : ok=24   changed=5    unreachable=0    failed=0
k3s-master-02              : ok=24   changed=5    unreachable=0    failed=0
k3s-master-03              : ok=24   changed=5    unreachable=0    failed=0
k3s-worker-01              : ok=24   changed=5    unreachable=0    failed=0
k3s-worker-02              : ok=24   changed=5    unreachable=0    failed=0
k3s-worker-03              : ok=24   changed=5    unreachable=0    failed=0
runner-01                  : ok=24   changed=5    unreachable=0    failed=0
```
