---
sidebar_position: 5
---

# K3s HA, ArgoCD & Longhorn

Install the **3-master + 3-worker K3s HA** cluster (`v1.36.4+k3s1`), configure `registries.yaml` + CoreDNS custom hosts for `harbor.lab.local`, deploy **ArgoCD + Image Updater**, then install **Longhorn** distributed storage.

---

## 1. Pre-Cache `k3s` Binary (Optional for VPN Links)

Cache the `k3s` binary once on the Ansible controller so 6 nodes do not download 75 MB simultaneously.

Input:

```bash
curl -fSL -o iac/ansible/files/k3s \
  https://github.com/k3s-io/k3s/releases/download/v1.36.4%2Bk3s1/k3s
chmod +x iac/ansible/files/k3s
```

Output:

```text
100 75.33M  100 75.33M    0     0   561.6k      0  0:02:17  0:02:17 --:--:-- 1.08M
```

---

## 2. Install K3s HA Cluster & ArgoCD (`k3s_install.yml`)

Installs 3 control-plane/etcd nodes (`--cluster-init`) + 3 workers, configures `/etc/rancher/k3s/registries.yaml` and `coredns-custom`, and installs ArgoCD (`v3.6.6`) + ArgoCD Image Updater (`v0.12.2`).

Input:

```bash
cd iac/ansible
ansible-playbook -i inventory/shared -i inventory/nonprod plays/k3s_install.yml
```

Output:

```text
TASK [xanmanning.k3s : Check that all nodes to be ready] ***********************
ok: [k3s-master-01]
ok: [k3s-master-02]
ok: [k3s-master-03]

TASK [Tunggu instalasi Traefik utama selesai] **********************************
ok: [k3s-master-01]
```

:::tip Memory-Constrained Single Host

During `argocd` install on a single host with limited RAM (e.g. 18 GiB running all 8 VMs), stopping unused non-cluster VMs avoids swap thrashing across concurrent guests.

:::

---

## 3. Install Longhorn Storage (`deploy_longhorn.yml`)

Installs `open-iscsi` and `nfs-common` across `k3s_worker` nodes, then deploys Longhorn (`v1.13.0`, 2 replicas by default) into `longhorn-system`.

Input:

```bash
ansible-playbook -i inventory/shared -i inventory/nonprod plays/deploy_longhorn.yml
```

Output:

```text
TASK [longhorn : Longhorn | Install/Upgrade Longhorn via Helm (tanpa --wait)] ***
changed: [k3s-master-01]

TASK [longhorn : Longhorn | Tampilkan output Helm install] *********************
ok: [k3s-master-01] => {
    "msg": [
        "Release \"longhorn\" does not exist. Installing it now.",
        "NAME: longhorn",
        "LAST DEPLOYED: Sat Dec 12 23:24:21 2026",
        "NAMESPACE: longhorn-system",
        "STATUS: deployed",
        "REVISION: 1"
    ]
}
```

---

## 4. Verify Nodes & Helm Releases

Confirm all 6 nodes report `Ready` and Helm releases (`argocd`, `argocd-image-updater`, `longhorn`, `traefik`) are deployed. On master nodes, `k3s_install.yml` configures `/etc/profile.d/k3s.sh` and `~/.kube/config` (`devsecops` user), so `kubectl` and `helm` run directly over SSH:

Input:

```bash
ssh devsecops@10.200.50.111
kubectl get nodes
```

Output:

```text
NAME            STATUS   ROLES                AGE   VERSION
k3s-master-01   Ready    control-plane,etcd   28m   v1.36.4+k3s1
k3s-master-02   Ready    control-plane,etcd   26m   v1.36.4+k3s1
k3s-master-03   Ready    control-plane,etcd   26m   v1.36.4+k3s1
k3s-worker-01   Ready    <none>               25m   v1.36.4+k3s1
k3s-worker-02   Ready    <none>               25m   v1.36.4+k3s1
k3s-worker-03   Ready    <none>               25m   v1.36.4+k3s1
```

Input:

```bash
helm list -A
```

Output:

```text
NAME                    NAMESPACE       REVISION  UPDATED                                   STATUS    CHART                        APP VERSION
argocd                  argocd          1         2026-12-12 23:21:49.545553316 +0700 WIB   deployed  argo-cd-10.20.9              v3.6.6
argocd-image-updater    argocd          1         2026-12-12 23:22:36.676703578 +0700 WIB   deployed  argocd-image-updater-0.9.7   v0.12.2
longhorn                longhorn-system 1         2026-12-12 23:24:21.021745076 +0700 WIB   deployed  longhorn-1.13.0              v1.13.0
traefik                 kube-system     2         2026-12-12 16:08:21.134482268 +0000 UTC   deployed  traefik-40.1.4+up40.1.0      v3.7.1
traefik-crd             kube-system     1         2026-12-12 16:06:06.207527955 +0000 UTC   deployed  traefik-crd-40.1.4+up40.1.0  v3.7.1
```

Next: run day-2 validation and trace how configs correlate to live objects in [Kubernetes Admin: Validation & Config Correlation](./6-kubernetes-admin.md).
