---
sidebar_position: 6
---

# Kubernetes Administration

Day-2 Kubernetes commands for validating K3s HA (`v1.36.4+k3s1`), tracing how Ansible, Infisical, Harbor, and Helm configs map to live cluster objects, and diagnosing pod scheduling or sync failures.

---

## Config-to-Cluster Correlation Map

| Source Config (IaC / GitOps) | Kubernetes Object | Live Impact |
| --- | --- | --- |
| `iac/ansible` (`xanmanning.k3s`) | `/etc/rancher/k3s/k3s.yaml`, `Node` (`3` masters, `3` workers) | Kubeconfig access, etcd quorum, worker scheduling |
| `iac/ansible` (`registries.yaml`) | `/etc/rancher/k3s/registries.yaml` | Node-level containerd Harbor endpoint & TLS config |
| `iac/ansible` (`coredns-custom`) | `ConfigMap/coredns-custom` (`kube-system`) | Internal DNS for `harbor.lab.local` and `*.demo.lab.local` |
| `helm/argocd` (`metallb-config`) | `IPAddressPool`, `L2Advertisement`, `Service/traefik` | Assigns MetalLB VIP `10.200.50.220` to Traefik |
| `helm/demo-app` (`InfisicalSecret`) | `InfisicalSecret`, `Secret`, `Deployment.spec` (`envFrom`, `imagePullSecrets`) | Syncs runtime env vars and Harbor robot pull credentials |
| `helm/argocd/demo-app` | `Application/demo-app-dev`, `argocd-image-updater` | Watches Harbor tags, writes `.argocd-source-*.yaml`, syncs deployments |
| `iac/ansible` (`deploy_longhorn.yml`) | `StorageClass`, `PersistentVolumeClaim`, `volumes.longhorn.io` | Distributed block storage for stateful workloads (`prometheus`) |

---

## 1. Cluster Access, `kubeconfig` & Node Health

`iac/ansible/plays/k3s_install.yml` (`--tags kubeconfig`) configures cluster access automatically on every master node (`write-kubeconfig-mode: "0644"`):

- `/etc/rancher/k3s/k3s.yaml`: admin kubeconfig.
- `/etc/profile.d/k3s.sh`: exports `KUBECONFIG=/etc/rancher/k3s/k3s.yaml`.
- `~/.kube/config`: symlinked for the `devsecops` SSH user on `k3s_master` nodes.

:::tip Running `kubectl` from a Jumpbox or Workstation

`/usr/local/bin/kubectl` and `/usr/local/bin/crictl` on K3s nodes are hardlinks to `/usr/local/bin/k3s`, so non-root calls print `WARN open /etc/rancher/k3s/config.yaml.d: permission denied` before running. For silent output or workstation access, copy `/etc/rancher/k3s/k3s.yaml` to `~/.kube/config` on your jumpbox (change `127.0.0.1` to `10.200.50.111`) or run `sudo kubectl`.

:::

Verify control-plane endpoints, CoreDNS, and metrics-server:

Input:

```bash
ssh devsecops@10.200.50.111
kubectl cluster-info
kubectl get nodes -o wide
```

Output:

```text
Kubernetes control plane is running at https://127.0.0.1:6443
CoreDNS is running at https://127.0.0.1:6443/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy
Metrics-server is running at https://127.0.0.1:6443/api/v1/namespaces/kube-system/services/https:metrics-server:https/proxy

NAME            STATUS   ROLES                AGE     VERSION        INTERNAL-IP     OS-IMAGE             CONTAINER-RUNTIME
k3s-master-01   Ready    control-plane,etcd   3d18h   v1.36.4+k3s1   10.200.50.111   Ubuntu 24.04.5 LTS   containerd://2.3.4-k3s1.36
k3s-master-02   Ready    control-plane,etcd   3d18h   v1.36.4+k3s1   10.200.50.25    Ubuntu 24.04.5 LTS   containerd://2.3.4-k3s1.36
k3s-master-03   Ready    control-plane,etcd   3d18h   v1.36.4+k3s1   10.200.50.168   Ubuntu 24.04.5 LTS   containerd://2.3.4-k3s1.36
k3s-worker-01   Ready    <none>               3d18h   v1.36.4+k3s1   10.200.50.133   Ubuntu 24.04.5 LTS   containerd://2.3.4-k3s1.36
k3s-worker-02   Ready    <none>               3d18h   v1.36.4+k3s1   10.200.50.198   Ubuntu 24.04.5 LTS   containerd://2.3.4-k3s1.36
k3s-worker-03   Ready    <none>               3d18h   v1.36.4+k3s1   10.200.50.103   Ubuntu 24.04.5 LTS   containerd://2.3.4-k3s1.36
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

---

## 2. Containerd Registry (`registries.yaml`) vs `imagePullSecrets`

Node-level K3s `registries.yaml` only configures Harbor endpoint TLS on containerd (`auth` carries a static placeholder when credentials come from Infisical). Private image pulls (`demo-app/*`) rely on each Deployment's `imagePullSecrets` (`harbor-registry-secret`), which Infisical Operator keeps synchronized per namespace.

Inspect node containerd registry config:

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

Verify pod pull secret and `envFrom` wiring on the deployed app:

Input:

```bash
kubectl get deploy demo-backend -n demo-app-dev \
  -o jsonpath='imagePullSecrets={.spec.template.spec.imagePullSecrets} envFrom={.spec.template.spec.containers[0].envFrom}{"\n"}'
```

Output:

```text
imagePullSecrets=[{"name":"harbor-registry-secret"}] envFrom=[{"configMapRef":{"name":"demo-backend-config"}},{"secretRef":{"name":"demo-backend-secret","optional":true}}]
```

When a pod shows `ErrImagePull` or `ImagePullBackOff`, read recent namespace events to distinguish an expired Harbor robot secret from a missing image tag:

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

## 3. CoreDNS Custom Zone (`coredns-custom`)

K3s loads `*.server` keys from `ConfigMap/coredns-custom` (`kube-system`) into separate CoreDNS Server Blocks so pods resolve internal lab domains without colliding with K3s's built-in `hosts` plugin.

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

After editing `coredns-custom`, restart CoreDNS and confirm it stays `1/1 Running`:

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

## 4. Infisical Operator (`InfisicalSecret` -> `Secret` -> Pod `env`)

Each app namespace uses two `InfisicalSecret` CRDs (`demo-backend-infisical`, `demo-frontend-infisical`, and `harbor-registry-secret-infisical`) pointing to `infisical-auth-credentials` (`projectId`, `envSlug`).

List active `InfisicalSecret` objects and rendered K8s secrets:

Input:

```bash
kubectl get infisicalsecret -A
kubectl get secrets -n demo-app-dev
```

Output:

```text
NAMESPACE       NAME                                   AGE
argocd          harbor-credentials-for-image-updater   3d18h
demo-app-dev    demo-backend-infisical                 102m
demo-app-dev    demo-frontend-infisical                102m
demo-app-dev    harbor-registry-secret-infisical       102m
demo-app-main   demo-backend-infisical                 91m
demo-app-main   demo-frontend-infisical                84m
demo-app-main   harbor-registry-secret-infisical       84m

NAME                         TYPE                             DATA   AGE
demo-backend-secret          Opaque                           6      69m
demo-frontend-secret         Opaque                           6      69m
harbor-registry-secret       kubernetes.io/dockerconfigjson   1      69m
infisical-auth-credentials   Opaque                           2      70m
```

Check `InfisicalSecret` reconciliation status and verify injected runtime variables inside the running container:

Input:

```bash
kubectl get infisicalsecret demo-backend-infisical -n demo-app-dev \
  -o jsonpath='{.status.conditions[*].reason} -> {.status.conditions[1].message}{"\n"}'
kubectl exec -n demo-app-dev deploy/demo-backend -- env | grep -E "^(APP_|PORT|HOSTNAME)" | sort
```

Output:

```text
OK OK OK -> Infisical controller has started syncing your secrets. Last reconcile synced 6 secrets

APP_COMPONENT=backend
APP_ENV=development
APP_GREETING=Hello from Infisical Development Environment
HOSTNAME=demo-backend-6db574b6db-29qp7
PORT=8080
```

---

## 5. ArgoCD GitOps & Image Updater Control

Inspect every Application sync/health state and verify all 8 ArgoCD control-plane pods are `Running`:

Input:

```bash
kubectl get applications -n argocd
kubectl get pods -n argocd -o wide
```

Output:

```text
NAME                       SYNC STATUS   HEALTH STATUS
apps-root                  Synced        Healthy
csi-snapshotter            Synced        Healthy
demo-app-dev               Synced        Healthy
demo-app-main              Synced        Degraded
infisical-operator         Synced        Healthy
infrastructure-manifests   Synced        Healthy
infrastructure-root        Synced        Healthy
kube-prometheus-stack      Synced        Healthy
longhorn                   Synced        Healthy
metallb                    Synced        Healthy
metallb-config             Synced        Healthy

NAME                                                READY   STATUS    RESTARTS       AGE     IP            NODE
argocd-application-controller-0                     1/1     Running   0              3m32s   10.42.3.105   k3s-worker-01
argocd-applicationset-controller-67f9df4569-ml5gr   1/1     Running   2 (169m ago)   3d18h   10.42.4.50    k3s-worker-02
argocd-dex-server-678b9f45f8-pf4ml                  1/1     Running   2 (169m ago)   3d18h   10.42.4.66    k3s-worker-02
argocd-image-updater-54d9996dcc-rtmln               1/1     Running   0              7m43s   10.42.3.98    k3s-worker-01
argocd-notifications-controller-9df976d47-29gvh     1/1     Running   2 (169m ago)   3d18h   10.42.4.54    k3s-worker-02
argocd-redis-595f6c5c49-x89wg                       1/1     Running   2 (169m ago)   3d18h   10.42.3.73    k3s-worker-01
argocd-repo-server-7785859465-bj8hv                 1/1     Running   4 (169m ago)   3d18h   10.42.3.72    k3s-worker-01
argocd-server-749fb564cf-cxzrh                      1/1     Running   0              9m31s   10.42.3.97    k3s-worker-01
```

Force an immediate Git refresh without waiting for the default 3-minute polling cycle, and tail Image Updater logs:

Input:

```bash
kubectl annotate application demo-app-dev -n argocd argocd.argoproj.io/refresh=hard --overwrite
kubectl logs -n argocd -l app.kubernetes.io/name=argocd-image-updater --tail=5
```

Output:

```text
application.argoproj.io/demo-app-dev annotated

time="2026-12-16T11:07:13Z" level=info msg="git push origin main" dir=/tmp/git-demo-app-dev88025837 execID=6f044
time="2026-12-16T11:07:15Z" level=info msg="Successfully updated the live application spec" application=demo-app-dev
time="2026-12-16T11:07:15Z" level=info msg="Processing results: applications=2 images_considered=4 images_skipped=0 images_updated=2 errors=0"
```

---

## 6. MetalLB VIP, Traefik Ingress & Longhorn Storage

Confirm MetalLB advertises pool `10.200.50.220-10.200.50.230` and Traefik owns VIP `10.200.50.220`:

Input:

```bash
kubectl get ipaddresspool,l2advertisement -n metallb-system
kubectl get svc traefik -n kube-system
```

Output:

```text
NAME                                    AUTO ASSIGN   AVOID BUGGY IPS   ADDRESSES
ipaddresspool.metallb.io/default-pool   true          false             ["10.200.50.220-10.200.50.230"]

NAME                                          IPADDRESSPOOLS
l2advertisement.metallb.io/l2-advertisement   ["default-pool"]

NAME      TYPE           CLUSTER-IP     EXTERNAL-IP     PORT(S)                      AGE
traefik   LoadBalancer   10.43.46.151   10.200.50.220   80:30423/TCP,443:30529/TCP   3d19h
```

Inspect `StorageClass`, bound `PersistentVolumeClaim`, Longhorn volume robustness, and replicas across worker nodes (confirm only `longhorn` is marked `(default)` and `ROBUSTNESS` is `healthy`):

Input:

```bash
kubectl get sc,pvc -A
kubectl get volumes.longhorn.io -n longhorn-system
kubectl get replicas.longhorn.io -n longhorn-system
```

Output:

```text
NAME                                             PROVISIONER             RECLAIMPOLICY   VOLUMEBINDINGMODE      ALLOWVOLUMEEXPANSION   AGE
storageclass.storage.k8s.io/local-path           rancher.io/local-path   Delete          WaitForFirstConsumer   false                  3d20h
storageclass.storage.k8s.io/longhorn (default)   driver.longhorn.io      Delete          Immediate              true                   3d19h
storageclass.storage.k8s.io/longhorn-static      driver.longhorn.io      Delete          Immediate              true                   3d19h

NAMESPACE    NAME                                                                                                                 STATUS   VOLUME                                     CAPACITY   STORAGECLASS
monitoring   persistentvolumeclaim/prometheus-kube-prometheus-stack-prometheus-db-prometheus-kube-prometheus-stack-prometheus-0   Bound    pvc-fb29a42e-6588-472a-b906-4208e0231173   5Gi        longhorn

NAME                                       DATA ENGINE   STATE      ROBUSTNESS   SIZE         NODE
pvc-fb29a42e-6588-472a-b906-4208e0231173   v1            attached   healthy      5368709120   k3s-worker-03

NAME                                                  DATA ENGINE   STATE     NODE            DISK
pvc-fb29a42e-6588-472a-b906-4208e0231173-r-2a7bbbb8   v1            running   k3s-worker-02   76360df1-b829-4165-96ed-5c65d6453e1f
pvc-fb29a42e-6588-472a-b906-4208e0231173-r-6dcd49db   v1            running   k3s-worker-01   42941a42-13b6-4521-a8b2-5aaf909b83b7
pvc-fb29a42e-6588-472a-b906-4208e0231173-r-b37997e2   v1            running   k3s-worker-03   947a3637-fa85-4971-8f32-89971b16eaa4
```

:::note Troubleshooting Dual `(default)` or `degraded` Volumes

If `local-path` and `longhorn` both appear as `(default)` or a Longhorn volume stays `degraded`, see [Troubleshoot #10](./99-troubleshoot.md#10-dual-default-storageclass-and-longhorn-volume-degraded).

:::

---

## 7. Day-2 Node Rebalancing (`cordon` / `uncordon`)

When one 2 GiB worker saturates while other workers remain idle, cordon the busy node temporarily, delete stateless deployments (or `argocd-application-controller-0`, which has no PVC) so K3s reschedules them onto healthy workers, then uncordon.

:::danger Do Not Force-Delete Stateful Longhorn Pods

Never run `--force --grace-period=0` on pods with mounted Longhorn RWX/RWO volumes (`prometheus-kube-prometheus-stack-prometheus-0`), because forced deletion can leave multi-attach volume locks behind. Reserve forced pod deletion for stateless workloads or `argocd-application-controller-0`.

:::

Input:

```bash
kubectl cordon k3s-worker-03
kubectl delete pod -n argocd -l app.kubernetes.io/name=argocd-server
kubectl delete pod -n argocd -l app.kubernetes.io/name=argocd-image-updater
kubectl delete pod argocd-application-controller-0 -n argocd --force --grace-period=0
kubectl rollout status statefulset/argocd-application-controller -n argocd --timeout=120s
kubectl uncordon k3s-worker-03
```

Output:

```text
node/k3s-worker-03 cordoned
pod "argocd-server-749fb564cf-ldqwb" deleted from argocd namespace
pod "argocd-image-updater-54d9996dcc-x8fdt" deleted from argocd namespace
pod "argocd-application-controller-0" force deleted from argocd namespace
statefulset rolling update complete 1 pods at revision argocd-application-controller-...
node/k3s-worker-03 uncordoned
```
