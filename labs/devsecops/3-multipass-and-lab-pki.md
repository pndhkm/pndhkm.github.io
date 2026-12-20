---
sidebar_position: 3
---

# Node Provisioning, Lab PKI & Baseline Hardening

Provision 8 Ubuntu 24.04 nodes (on-prem bare-metal, Proxmox, VirtualBox, VMware, KVM, cloud VMs, or Multipass), generate a local Root CA + SAN certificate for `harbor.lab.local`, map the Ansible SSH inventory, and run baseline hardening + MTU `1300`.

---

## 1. Provision 8 Ubuntu 24.04 Nodes

Any virtualization platform or bare-metal setup works as long as all 8 hosts run Ubuntu 24.04 with SSH key access and sudo privileges (and at least `2G` swap when fitting into constrained RAM).

- On-prem / Proxmox / VirtualBox / KVM: install Ubuntu 24.04 on 8 VMs or physical hosts, configure static IPs (`10.200.50.*` or your LAN subnet), and populate `iac/ansible/inventory/nonprod/hosts` directly with those IPs and your SSH key.
- Local Multipass option (used in this walkthrough): `multipass/scripts/up.sh` automates creating SSH keys, `2G` swapfiles, and the 8 local instances sequentially. (Stop other idle local VMs first if host RAM is under 18 GiB.)

Input (Multipass local helper example):

```bash
./multipass/scripts/up.sh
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

:::note Snap Private `/tmp` Confinement

Cloud-init templates are rendered inside `multipass/.cloud-init/` instead of `/tmp/` because Snap-confined Multipass cannot read `/tmp/`. See [Troubleshoot #1](./99-troubleshoot.md#1-multipass-snap-confinement--multipassd-crash).

:::

---

## 2. Generate Lab PKI, `/etc/hosts`, and Ansible Inventory

Generate `lab-ca.crt` and `harbor.crt` (`SAN: harbor.lab.local, 10.200.50.105`) and distribute trust certs across all 8 nodes:

Input:

```bash
./multipass/scripts/pki.sh
```

Output:

```text
Distributed lab-ca.crt to all 8 VMs.
```

Generate `iac/ansible/inventory/nonprod/hosts` and update persistent `/etc/hosts` on all nodes:

Input:

```bash
./multipass/scripts/inventory.sh
```

Output:

```text
Updated ../iac/ansible/inventory/nonprod/hosts
  k3s-master-01=10.200.50.111  k3s-master-02=10.200.50.25  k3s-master-03=10.200.50.168
  k3s-worker-01=10.200.50.133  k3s-worker-02=10.200.50.198  k3s-worker-03=10.200.50.103
  harbor-01=10.200.50.105  runner-01=10.200.50.241
Updated persistent /etc/hosts on running VMs.
```

---

## 3. Run Baseline Hardening & MTU `1300` (`common.yml`)

Apply timezone, SSH hardening, Fail2Ban, logrotate, and set interface MTU to `1300` (prevents PMTU TLS blackholes when traffic exits through a host VPN tunnel `tun0`).

Input:

```bash
ansible-playbook -i iac/ansible/inventory/shared -i iac/ansible/inventory/nonprod iac/ansible/plays/common.yml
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

Verify interface MTU (`1300`) is applied before proceeding to Harbor and K3s deployment:

Input:

```bash
ssh devsecops@10.200.50.111 'ip link show eth0'
```

Output:

```text
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1300 qdisc fq_codel state UP mode DEFAULT group default qlen 1000
    link/ether 52:54:00:87:83:1c brd ff:ff:ff:ff:ff:ff
    altname enp0s3
```
