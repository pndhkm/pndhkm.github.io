---
sidebar_position: 6
---

# Troubleshoot

Real failure modes encountered while building this lab, how to debug them, and how they were fixed.

---

## 1. Multipass Snap Confinement & `multipassd` Crash

### Condition

Launching instances with `--cloud-init /tmp/...` fails, or running parallel `multipass exec` loops against 8 VMs causes `multipass list` to hang at `Waiting for daemon...`.

### Debug

Input:

```bash
journalctl -u snap.multipass.multipassd -n 20 --no-pager
```

Output:

```text
multipassd: Cannot open cloud-init file in /tmp/ (Snap private /tmp isolation)
```

### Solve

- Store generated cloud-init files inside the project directory (`multipass/.cloud-init/`) instead of `/tmp/`.
- Configure `/etc/hosts`, certificates, and packages over direct SSH (`ssh devsecops@<VM_IP>`) instead of `multipass exec`.

---

## 2. TLS Handshake Stalls Over VPN Tunnel (`MTU 1300`)

### Condition

`docker pull` or `curl` inside Multipass VMs hangs on TLS ClientHello when host outbound traffic routes through a VPN interface (`tun0`).

### Debug

Input:

```bash
ip link show eth0
curl -v https://registry-1.docker.io/v2/
```

Output:

```text
* SSL connection using TLSv1.3 ... (hangs after ClientHello when MTU=1500)
```

### Solve

Set both the VM interface MTU (`roles/common/tasks/mtu.yml`) and `/etc/docker/daemon.json` (`"mtu": 1300`) to `1300`:

```bash
ip link set dev eth0 mtu 1300
```

---

## 3. Ansible 2.20 `_OmitType` Error in `xanmanning.k3s`

### Condition

`plays/k3s_install.yml` fails during `Ensure directories exist` when `private-registry` is unset in `k3s_runtime_config`.

### Debug

```text
The filter plugin 'ansible.builtin.dirname' failed: expected str, bytes or os.PathLike object, not _OmitType
```

### Solve

Guard `dirname` in `iac/ansible/roles/xanmanning.k3s/vars/main.yml` before applying it:

```yaml
path: "{{ (k3s_runtime_config['private-registry'] | dirname) if (k3s_runtime_config is defined and k3s_runtime_config is mapping and 'private-registry' in k3s_runtime_config and k3s_runtime_config['private-registry']) else omit }}"
```

---

## 4. Host Swap Pressure & Helm `pending-install` Lock

### Condition

Running 9 Multipass VMs simultaneously on an 18 GiB host exhausts RAM + swap, causing `k3s-server` to briefly lose etcd quorum and leaving Helm releases stuck in `pending-install`.

### Debug

Input:

```bash
free -h
sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml /usr/local/bin/helm list -a -n argocd
```

Output:

```text
Mem:  18Gi total, 18Gi used, 323Mi available | Swap: 4.0Gi total, 4.0Gi used
NAME    NAMESPACE  REVISION  STATUS           CHART
argocd  argocd     1         pending-install  argo-cd-10.20.9
```

### Solve

Stop unused VMs during K3s + Longhorn rollout, remove the stuck release, and re-run the `argocd` tag:

```bash
multipass stop runner-01
sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml /usr/local/bin/helm uninstall argocd -n argocd
ansible-playbook -i inventory/shared -i inventory/nonprod plays/k3s_install.yml --tags argocd
```

---

## 5. CoreDNS `CrashLoopBackOff` Breaks Longhorn & Cluster DNS

### Condition

Longhorn pods stall (`longhorn-ui` exits `host not found in upstream "longhorn-backend"` and `longhorn-manager` times out on `*.longhorn-system.svc`).

### Debug

Input:

```bash
sudo k3s kubectl get pods -n kube-system
sudo k3s kubectl logs -n kube-system coredns-7dfb7cdcb4-4l2qh --tail=10
```

Output:

```text
coredns-7dfb7cdcb4-4l2qh   0/1   CrashLoopBackOff
plugin/hosts: this plugin can only be used once per Server Block
```

### Solve

K3s `Corefile` already includes `hosts /etc/coredns/NodeHosts` inside `.:53`. Adding a second `hosts` block via `*.override` crashes CoreDNS. Move custom domains to separate `*.server` blocks in `coredns-custom`:

```corefile
lab.local:53 {
  errors
  cache 30
  hosts {
    10.200.50.105 harbor.lab.local
    10.200.50.220 dev.demo.lab.local staging.demo.lab.local
    fallthrough
  }
}
```

Then restart CoreDNS:

```bash
sudo k3s kubectl rollout restart deployment/coredns -n kube-system
```

---

## 6. ArgoCD Missing-CRD & Sync-Wave `Ingress` Deadlocks

### Condition

`infrastructure-root` stalls in `OutOfSync` / `Progressing` without creating MetalLB or Infisical Operator child Applications.

### Debug

Input:

```bash
sudo k3s kubectl get application infrastructure-root -n argocd -o jsonpath='{.status.operationState.message}'
```

Output:

```text
# Failure A (before SkipDryRunOnMissingResource):
failed to discover server resources for group version secrets.infisical.com/v1alpha1: the server could not find the requested resource

# Failure B (after Failure A is fixed):
waiting for healthy state of networking.k8s.io/Ingress/argocd-server-ingress
```

### Solve

1. Add `SkipDryRunOnMissingResource=true` on `InfisicalSecret` so ArgoCD validates it after `infisical-operator` (Wave 1) installs the CRD:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "2"
    argocd.argoproj.io/sync-options: SkipDryRunOnMissingResource=true
```

2. Move `argocd-server-ingress` to `sync-wave: "3"` because ArgoCD waits for `Ingress` to obtain a LoadBalancer IP (`traefik`), which only happens after `metallb` (Wave 1) and `metallb-config` (Wave 2) deploy:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "3"
```
