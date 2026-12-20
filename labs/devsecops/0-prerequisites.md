---
sidebar_position: 0
---

# Prerequisites & Execution Order

Required controller workstation tools, GitLab repositories, Infisical connectivity, and ordered execution gates before provisioning any lab node.

---

## 1. Controller Workstation Tools

Run these single-command checks on your control machine inside `iac/ansible` before running playbooks:

Verify Ansible core (`ansible.cfg` sets `roles_path = roles`):

Input:

```bash
ansible --version
```

Output:

```text
ansible [core 2.20.1]
  config file = <WORKSPACE>/iac/ansible/ansible.cfg
  configured module search path = ['~/.ansible/plugins/modules', '/usr/share/ansible/plugins/modules']
  ansible python module location = /usr/lib/python3/dist-packages/ansible
  ansible collection location = ~/.ansible/collections:/usr/share/ansible/collections
  executable location = /usr/bin/ansible
  python version = 3.14.4 (main, Aug 20 2026, 10:41:58) [GCC 15.2.0] (/usr/bin/python3)
  jinja version = 3.1.6
  pyyaml version = 6.0.3 (with libyaml v0.2.5)
```

Verify `xanmanning.k3s` (`v3.4.0`, defined in `iac/ansible/requirements.yml`) is installed under `roles/`:

Input:

```bash
ansible-galaxy role list
```

Output:

```text
# <WORKSPACE>/iac/ansible/roles
- user_permissions, (unknown version)
- xanmanning.k3s, v3.4.0
```

Verify Git, OpenSSL, and OpenSSH client binaries:

Input:

```bash
git --version
```

Output:

```text
git version 2.53.0
```

Input:

```bash
openssl version
```

Output:

```text
OpenSSL 3.5.5 27 Jan 2026 (Library: OpenSSL 3.5.5 27 Jan 2026)
```

Input:

```bash
ssh -V
```

Output:

```text
OpenSSH_10.2p1 Ubuntu-2ubuntu3.8, OpenSSL 3.5.5 27 Jan 2026
```

---

## 2. Host Resource Check & Infisical Reachability

Check available RAM and swap if running all local VMs on a single workstation:

Input:

```bash
free -h
```

Output:

```text
               total        used        free      shared  buff/cache   available
Mem:            18Gi        16Gi       753Mi        53Mi       1.6Gi       1.9Gi
Swap:           13Gi       4.4Gi       9.0Gi
```

Confirm the existing Infisical API responds before creating projects or Machine Identities:

Input:

```bash
curl -sS -m 5 <INFISICAL_URL>/api/status
```

Output:

```text
{"date":"2026-12-20T05:24:38.154Z","message":"Ok","emailConfigured":false,"inviteOnlySignup":false,"redisConfigured":true,"secretScanningConfigured":false,"auditLogStorageDisabled":false,"maxIdentityAccessTokenTTL":7776000}
```

---

## 3. Repository Inventory

| Repository | Scope | Remote |
| --- | --- | --- |
| `iac` | Ansible playbooks (`common`, `harbor`, `runner`, `k3s_install`, `longhorn`) | `git@gitlab.com:devsecops-paha/iac.git` |
| `helm` | ArgoCD root apps, cluster patches, `demo-app` umbrella chart | `git@gitlab.com:devsecops-paha/helm.git` |
| `ci-templates` | Shared GitLab CI presets, SAST/SCA/DAST templates, custom rules | `git@gitlab.com:devsecops-paha/ci-templates.git` |
| `multipass` | Optional local VM launcher, PKI scripts, dynamic host inventory | `git@gitlab.com:devsecops-paha/multipass.git` |
| `demo-backend` | Stateless Node.js app service (separate app group) | `git@gitlab.com:demo-app3001751/demo-backend.git` |
| `demo-frontend` | Stateless Nginx reverse proxy + UI (separate app group) | `git@gitlab.com:demo-app3001751/demo-frontend.git` |

---

## 4. Ordered Execution Sequence

Follow each section sequentially so secrets, TLS trust, Harbor auth, and Kubernetes CRDs exist before downstream stages depend on them:

| Step | Page | Verification Gate Before Continuing |
| --- | --- | --- |
| `1` | [Topology & Stack](./1-topology-and-iac.md) | 8 target IPs and node sizing confirmed |
| `2` | [Infisical SSOT & Ansible Vault](./2-infisical-ssot-and-gitlab-setup.md) | `plays/test_infisical_fetch.yml` pulls all `iac` secrets |
| `3` | [Node Provisioning, Lab PKI & Baseline Hardening](./3-multipass-and-lab-pki.md) | `plays/common.yml` `failed=0`, `lab-ca.crt` trusted, `mtu 1300` |
| `4` | [Harbor Registry & GitLab Runner](./4-harbor-and-gitlab-runner.md) | `https://harbor.lab.local/v2/` returns `https` realm, `gitlab-runner verify` valid |
| `5` | [Kubernetes Administration](./kubernetes-administration/1-k3s-ha-and-networking.md) | 6 nodes `Ready`, VIP `10.200.50.220` assigned, `10/10` ArgoCD apps `Healthy` |
| `6` | [CI/CD](./ci-cd/1-presets-and-pipeline-flow.md) | Group CI/CD Variables and external config path aligned with branch rules |
| `7` | [End-to-End GitOps & CI/CD Validation](./7-end-to-end-gitops-test.md) | `/env.json`, `/api/info`, and HPA metrics return healthy responses |
