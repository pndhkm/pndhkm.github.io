---
sidebar_position: 1
---

# K3s HA, Containerd & CoreDNS

Provision the 3-master + 3-worker K3s HA cluster (`v1.36.4+k3s1`), verify node and control-plane health, inspect node containerd Harbor TLS settings (`registries.yaml`), check `coredns-custom` resolution, and rebalance pods across workers.

---

## 1. Config-to-Cluster Correlation Map

| Source Config (IaC / GitOps) | Kubernetes Object | Live Impact |
| --- | --- | --- |
| `iac/ansible` (`xanmanning.k3s`) | `/etc/rancher/k3s/k3s.yaml`, `Node` (`3` masters, `3` workers) | Admin kubeconfig, etcd quorum, worker scheduling |
| `iac/ansible` (`registries.yaml`) | `/etc/rancher/k3s/registries.yaml` | Node-level containerd Harbor endpoint & TLS config |
| `iac/ansible` (`coredns-custom`) | `ConfigMap/coredns-custom` (`kube-system`) | Internal DNS for `harbor.lab.local` and `*.demo.lab.local` |
| `helm/argocd` (`metallb-config`) | `IPAddressPool`, `L2Advertisement`, `Service/traefik` | Assigns MetalLB VIP `10.200.50.220` to Traefik |
| `helm/demo-app` (`InfisicalSecret`) | `InfisicalSecret`, `Secret`, `Deployment.spec` (`envFrom`, `imagePullSecrets`) | Syncs runtime env vars and Harbor robot pull credentials |
| `helm/argocd/demo-app` | `Application/demo-app-dev`, `argocd-image-updater` | Watches Harbor tags, writes `.argocd-source-*.yaml`, syncs deployments |
| `iac/ansible` (`deploy_longhorn.yml`) | `StorageClass`, `PersistentVolumeClaim`, `volumes.longhorn.io` | Distributed block storage for stateful workloads (`prometheus`) |

---

## 2. Pre-Cache `k3s` Binary (Optional for VPN Links)

Cache the `k3s` binary once on the Ansible controller so 6 nodes do not download 75 MB simultaneously:

Input:

```bash
curl -fSL -o iac/ansible/files/k3s https://github.com/k3s-io/k3s/releases/download/v1.36.4%2Bk3s1/k3s
```

Output:

```text
100 75.33M  100 75.33M    0     0   561.6k      0  0:02:17  0:02:17 --:--:-- 1.08M
```

Mark the cached binary executable:

Input:

```bash
chmod +x iac/ansible/files/k3s
```

Output:

```text
```

---

## 3. Install K3s HA Cluster & ArgoCD (`k3s_install.yml`)

Installs 3 control-plane/etcd nodes (`--cluster-init`) + 3 workers, writes `/etc/rancher/k3s/registries.yaml` and `coredns-custom`, and deploys ArgoCD + ArgoCD Image Updater:

Input:

```bash
ansible-playbook -i iac/ansible/inventory/shared -i iac/ansible/inventory/nonprod iac/ansible/plays/k3s_install.yml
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

During initial `argocd` and `longhorn` bootstrap on a single hypervisor with limited RAM (e.g. 18 GiB), stopping unused non-cluster VMs prevents swap thrashing across concurrent guests.

:::

---

## 4. Cluster Access, `kubeconfig` & Node Health

`iac/ansible/plays/k3s_install.yml` (`--tags kubeconfig`) sets up direct `kubectl` and `helm` access on all `k3s_master` nodes (`write-kubeconfig-mode: "0644"`):

- `/etc/rancher/k3s/k3s.yaml`: admin kubeconfig.
- `/etc/profile.d/k3s.sh`: exports `KUBECONFIG=/etc/rancher/k3s/k3s.yaml`.
- `~/.kube/config`: symlinked for the `devsecops` SSH user.

:::tip Jumpbox or Workstation Access

`/usr/local/bin/kubectl` and `/usr/local/bin/crictl` on K3s nodes are hardlinks to `/usr/local/bin/k3s`, so non-root runs print `WARN open /etc/rancher/k3s/config.yaml.d: permission denied` before executing. Copy `/etc/rancher/k3s/k3s.yaml` to `~/.kube/config` on your jumpbox (replacing `127.0.0.1` with `10.200.50.111`) for silent local runs.

:::

Open an SSH session to `k3s-master-01`:

Input:

```bash
ssh devsecops@10.200.50.111
```

Output:

```text
Welcome to Ubuntu 24.04.5 LTS (GNU/Linux 6.8.0-147-generic x86_64)
devsecops@k3s-master-01:~$
```

Verify control-plane endpoints:

Input:

```bash
kubectl cluster-info
```

Output:

```text
Kubernetes control plane is running at https://127.0.0.1:6443
CoreDNS is running at https://127.0.0.1:6443/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy
Metrics-server is running at https://127.0.0.1:6443/api/v1/namespaces/kube-system/services/https:metrics-server:https/proxy
```

List all 6 cluster nodes with IPs and containerd runtime versions:

Input:

```bash
kubectl get nodes -o wide
```

Output:

```text
NAME            STATUS   ROLES                AGE     VERSION        INTERNAL-IP     EXTERNAL-IP   OS-IMAGE             KERNEL-VERSION              CONTAINER-RUNTIME
k3s-master-01   Ready    control-plane,etcd   3d21h   v1.36.4+k3s1   10.200.50.111   <none>        Ubuntu 24.04.5 LTS   6.8.0-147-generic (amd64)   containerd://2.3.4-k3s1.36
k3s-master-02   Ready    control-plane,etcd   3d21h   v1.36.4+k3s1   10.200.50.25    <none>        Ubuntu 24.04.5 LTS   6.8.0-155-generic (amd64)   containerd://2.3.4-k3s1.36
k3s-master-03   Ready    control-plane,etcd   3d21h   v1.36.4+k3s1   10.200.50.168   <none>        Ubuntu 24.04.5 LTS   6.8.0-155-generic (amd64)   containerd://2.3.4-k3s1.36
k3s-worker-01   Ready    <none>               3d21h   v1.36.4+k3s1   10.200.50.133   <none>        Ubuntu 24.04.5 LTS   6.8.0-155-generic (amd64)   containerd://2.3.4-k3s1.36
k3s-worker-02   Ready    <none>               3d21h   v1.36.4+k3s1   10.200.50.198   <none>        Ubuntu 24.04.5 LTS   6.8.0-155-generic (amd64)   containerd://2.3.4-k3s1.36
k3s-worker-03   Ready    <none>               3d21h   v1.36.4+k3s1   10.200.50.103   <none>        Ubuntu 24.04.5 LTS   6.8.0-155-generic (amd64)   containerd://2.3.4-k3s1.36
```

Check real-time CPU and RAM utilization per node:

Input:

```bash
kubectl top nodes
```

Output:

```text
NAME            CPU(cores)   CPU(%)   MEMORY(bytes)   MEMORY(%)
k3s-master-01   640m         32%      1488Mi          75%
k3s-master-02   333m         16%      1575Mi          80%
k3s-master-03   322m         16%      1333Mi          67%
k3s-worker-01   1593m        53%      1719Mi          57%
k3s-worker-02   504m         25%      1177Mi          60%
k3s-worker-03   1060m        35%      1913Mi          64%
```

Inspect node pressure conditions (`MemoryPressure`, `DiskPressure`, `PIDPressure`) before debugging pod restarts:

Input:

```bash
kubectl describe node k3s-worker-03 | grep -A6 "Conditions:"
```

Output:

```text
Conditions:
  Type             Status  Reason                       Message
  ----             ------  ------                       -------
  MemoryPressure   False   KubeletHasSufficientMemory   kubelet has sufficient memory available
  DiskPressure     False   KubeletHasNoDiskPressure     kubelet has no disk pressure
  PIDPressure      False   KubeletHasSufficientPID      kubelet has sufficient PID available
  Ready            True    KubeletReady                 kubelet is posting ready status
```

List active namespaces across the cluster:

Input:

```bash
kubectl get ns
```

Output:

```text
NAME                  STATUS   AGE
argocd                Active   3d21h
default               Active   3d21h
demo-app-dev          Active   4h30m
infisical             Active   3d21h
kube-node-lease       Active   3d21h
kube-public           Active   3d21h
kube-system           Active   3d21h
longhorn-system       Active   3d21h
metallb-system        Active   3d21h
monitoring            Active   3d21h
snapshot-controller   Active   3d21h
```

Verify Helm releases installed by Ansible (`argocd`, `argocd-image-updater`, `longhorn`, `traefik`):

Input:

```bash
helm list -A
```

Output:

```text
NAME                    NAMESPACE       REVISION  UPDATED                                   STATUS    CHART                         APP VERSION
argocd                  argocd          2         2026-12-16 16:58:34.203007631 +0700 WIB   deployed  argo-cd-10.20.12              v3.6.6
argocd-image-updater    argocd          2         2026-12-16 17:01:56.319583656 +0700 WIB   deployed  argocd-image-updater-0.9.7    v0.12.2
longhorn                longhorn-system 1         2026-12-12 23:24:21.021745076 +0700 WIB   deployed  longhorn-1.13.0               v1.13.0
traefik                 kube-system     2         2026-12-12 16:08:21.134482268 +0000 UTC   deployed  traefik-40.1.4+up40.1.0       v3.7.1
traefik-crd             kube-system     1         2026-12-12 16:06:06.207527955 +0000 UTC   deployed  traefik-crd-40.1.4+up40.1.0   v3.7.1
```

---

## 5. Containerd Registry (`registries.yaml`) & `imagePullSecrets`

Node-level K3s `registries.yaml` only configures Harbor endpoint TLS on containerd (`auth` keeps a static placeholder when credentials come from Infisical). Private image pulls (`demo-app/*`) rely on each Deployment's `imagePullSecrets` (`harbor-registry-secret`), kept synchronized per namespace by Infisical Operator.

Inspect node containerd registry configuration:

Input:

```bash
sudo cat /etc/rancher/k3s/registries.yaml
```

Output:

```yaml
---
configs:
  harbor.lab.local:
    auth:
      password: CHANGE_ME_HARBOR_ROBOT_PASSWORD
      username: robot$demo-ci
    tls:
      insecure_skip_verify: true
mirrors: {}
```

Verify pod pull secret and `envFrom` wiring on the deployed backend:

Input:

```bash
kubectl get deploy demo-backend -n demo-app-dev -o jsonpath='imagePullSecrets={.spec.template.spec.imagePullSecrets} envFrom={.spec.template.spec.containers[0].envFrom}{"\n"}'
```

Output:

```text
imagePullSecrets=[{"name":"harbor-registry-secret"}] envFrom=[{"configMapRef":{"name":"demo-backend-config"}},{"secretRef":{"name":"demo-backend-secret","optional":true}}]
```

When a pod shows `ErrImagePull` or `ImagePullBackOff`, check namespace events to distinguish an expired Harbor robot secret from a missing tag:

Input:

```bash
kubectl get events -n demo-app-dev --sort-by=.lastTimestamp | tail -n 5
```

Output:

```text
6m18s  Normal   Pulling  pod/demo-backend-77454b4db7-sb489  Pulling image "harbor.lab.local/demo-app/demo-backend:v0.1.0"
6m5s   Warning  Failed   pod/demo-backend-77454b4db7-sb489  Failed to pull image "harbor.lab.local/demo-app/demo-backend:v0.1.0": rpc error: code = NotFound desc = ... not found
```

---

## 6. CoreDNS Custom Zone (`coredns-custom`)

K3s loads `*.server` keys from `ConfigMap/coredns-custom` (`kube-system`) into separate CoreDNS server blocks so pods resolve internal domains without colliding with K3s's built-in `hosts` plugin:

Input:

```bash
kubectl get cm coredns-custom -n kube-system -o yaml
```

Output:

```yaml
apiVersion: v1
data:
  lab.server: |
    lab.local:53 {
      errors
      cache 30
      hosts {
        10.200.50.105 harbor.lab.local
        10.200.50.220 dev.demo.lab.local staging.demo.lab.local
        fallthrough
      }
    }
    devsecops.local:53 {
      errors
      cache 30
      hosts {
        10.200.50.220 argocd.devsecops.local prometheus-k3s.devsecops.local
        fallthrough
      }
    }
kind: ConfigMap
metadata:
  name: coredns-custom
  namespace: kube-system
```

Verify CoreDNS remains `1/1 Running`:

Input:

```bash
kubectl get pods -n kube-system -l k8s-app=kube-dns -o wide
```

Output:

```text
NAME                       READY   STATUS    RESTARTS       AGE     IP          NODE
coredns-7db94ff9d6-wbsr4   1/1     Running   2 (3h1m ago)   3d18h   10.42.2.4   k3s-master-03
```

---

## 7. Node Rebalancing (`cordon` / `uncordon`)

When a single worker node hits high load while sibling workers have spare capacity, cordon the busy node, reschedule stateless pods onto healthy workers, then uncordon.

:::danger Do Not Force-Delete Stateful Longhorn Pods

Never run `--force --grace-period=0` on pods with mounted Longhorn RWX/RWO volumes (`prometheus-kube-prometheus-stack-prometheus-0`), because forced deletion can leave multi-attach volume locks behind. Reserve forced pod deletion for stateless workloads or `argocd-application-controller-0`.

:::

Cordon the busy worker so the scheduler stops placing new pods on it:

Input:

```bash
kubectl cordon k3s-worker-03
```

Output:

```text
node/k3s-worker-03 cordoned
```

Delete a stateless deployment pod so K3s reschedules it onto remaining workers:

Input:

```bash
kubectl delete pod -n argocd -l app.kubernetes.io/name=argocd-server
```

Output:

```text
pod "argocd-server-749fb564cf-ldqwb" deleted from argocd namespace
```

Wait for the rescheduled pod rollout to report healthy:

Input:

```bash
kubectl rollout status statefulset/argocd-application-controller -n argocd --timeout=120s
```

Output:

```text
statefulset rolling update complete 1 pods at revision argocd-application-controller-...
```

Uncordon the worker once load stabilizes:

Input:

```bash
kubectl uncordon k3s-worker-03
```

Output:

```text
node/k3s-worker-03 uncordoned
```
