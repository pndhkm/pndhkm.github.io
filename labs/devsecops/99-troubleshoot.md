---
sidebar_position: 99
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

Check interface MTU first:

Input:

```bash
ip link show eth0
```

Output:

```text
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc mq state UP mode DEFAULT group default qlen 1000
```

Test TLS connectivity against Docker Hub:

Input:

```bash
curl -v https://registry-1.docker.io/v2/
```

Output:

```text
* SSL connection using TLSv1.3 ... (hangs after ClientHello when MTU=1500)
```

### Solve

Set both the VM interface MTU (`roles/common/tasks/mtu.yml`) and `/etc/docker/daemon.json` (`"mtu": 1300`) to `1300`:

```bash
sudo ip link set dev eth0 mtu 1300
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

Check host memory and swap pressure:

Input:

```bash
free -h
```

Output:

```text
               total        used        free      shared  buff/cache   available
Mem:            18Gi        17Gi       261Mi       116Mi       1.8Gi       1.6Gi
Swap:          4.0Gi       4.0Gi        13Mi
```

List pending Helm releases in `argocd`:

Input:

```bash
helm list -a -n argocd
```

Output:

```text
NAME    NAMESPACE  REVISION  STATUS           CHART
argocd  argocd     1         pending-install  argo-cd-10.20.9
```

### Solve

Stop unused non-cluster VMs first on single-host hypervisors, then uninstall the stuck release:

Input:

```bash
helm uninstall argocd -n argocd
```

Output:

```text
release "argocd" uninstalled
```

Re-run the `argocd` tag via Ansible:

Input:

```bash
ansible-playbook -i iac/ansible/inventory/shared -i iac/ansible/inventory/nonprod iac/ansible/plays/k3s_install.yml --tags argocd
```

Output:

```text
PLAY RECAP *********************************************************************
k3s-master-01              : ok=35   changed=8    unreachable=0    failed=0
```

---

## 5. CoreDNS `CrashLoopBackOff` Breaks Longhorn & Cluster DNS

### Condition

Longhorn pods stall (`longhorn-ui` exits `host not found in upstream "longhorn-backend"` and `longhorn-manager` times out on `*.longhorn-system.svc`).

### Debug

Inspect CoreDNS pod state in `kube-system`:

Input:

```bash
kubectl get pods -n kube-system -l k8s-app=kube-dns
```

Output:

```text
coredns-7dfb7cdcb4-4l2qh   0/1   CrashLoopBackOff
```

Inspect failing CoreDNS container logs:

Input:

```bash
kubectl logs -n kube-system -l k8s-app=kube-dns --tail=10
```

Output:

```text
plugin/hosts: this plugin can only be used once per Server Block
```

### Solve

:::warning Do Not Add a Second `hosts` Plugin Inside `*.override`

K3s `Corefile` already declares `hosts /etc/coredns/NodeHosts` inside `.:53`. Using `*.override` with another `hosts` plugin crashes CoreDNS immediately; always isolate custom lab zones in separate `*.server` blocks inside `coredns-custom`.

:::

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

Input:

```bash
kubectl rollout restart deployment/coredns -n kube-system
```

Output:

```text
deployment.apps/coredns restarted
```

---

## 6. ArgoCD Missing-CRD & Sync-Wave `Ingress` Deadlocks

### Condition

`infrastructure-root` stalls in `OutOfSync` / `Progressing` without creating MetalLB or Infisical Operator child Applications.

### Debug

Input:

```bash
kubectl get application infrastructure-root -n argocd -o jsonpath='{.status.operationState.message}'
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

---

## 7. Harbor Robot `unauthorized` in `docker login` and K3s Pull

### Condition

The `build-image` job fails on `docker login $HARBOR_HOST -u "$HARBOR_USERNAME" --password-stdin` with `unauthorized:`, even when `HARBOR_USERNAME` (`robot$demo-ci`) has `Expand variable reference` unchecked.

![GitLab build-image job failing on Harbor docker login](/img/labs/devsecops/harbor-robot-build-unauthorized.jpg)

### Debug

Inspect `harbor-core` logs on `harbor-01` and test the synced K3s `harbor-registry-secret` directly from `runner-01`:

Input:

```bash
ssh devsecops@10.200.50.105 "sudo docker logs --tail 20 harbor-core 2>&1 | grep -iE 'robot|demo-ci|Invalid'"
```

Output:

```text
2026-12-16T10:12:39Z [ERROR] [/server/middleware/security/robot.go:58]: failed to authenticate robot account: robot$demo-ci
2026-12-16T10:12:40Z [ERROR] [/server/middleware/security/basic_auth.go:72][client IP="10.200.50.241, 172.18.0.1"]: failed to authenticate user:robot$demo-ci, error:Failed to authenticate user, due to error 'Invalid credentials'
```

Testing `docker login` inside `harbor.lab.local/dockerhub/docker:29.10.0-cli` on `runner-01` using the password extracted from `demo-app-dev/harbor-registry-secret` returns the same `unauthorized:` error, confirming the secret stored in Infisical / K3s / GitLab no longer matches the active robot secret in Harbor.

### Solve

1. In Harbor UI (`Administration -> Robot Accounts`), select `robot$demo-ci`, click `ACTION -> REFRESH SECRET`, and copy the new secret.

![Refresh Harbor robot$demo-ci secret in Harbor UI](/img/labs/devsecops/harbor-robot-refresh-secret.png)

2. Update the new secret in all three stores so CI builds and K3s `imagePullSecrets` stay aligned:
   - GitLab Group `Settings -> CI/CD -> Variables`: update `HARBOR_PASSWORD` (keep `Masked`; uncheck `Protect variable` and `Expand variable reference`), and ensure `HARBOR_USERNAME` (`robot$demo-ci`) also has `Expand variable reference` unchecked.
   - Infisical project `devsecops-lab` (`env: iac`): update `VAULT_HARBOR_PASSWORD`.
   - Infisical project `demo-app` (`env: dev`, `staging`, `prod`): update `VAULT_HARBOR_PASSWORD` so `infisical-operator` re-syncs `harbor-registry-secret` into K3s namespaces.

:::warning Keep GitLab and Infisical Synchronized After Refresh

Clicking `REFRESH SECRET` invalidates the previous robot secret immediately. Existing K3s namespaces (`argocd`, `demo-app-dev`, `demo-app-main`) fail private pulls until `VAULT_HARBOR_PASSWORD` is updated in both `devsecops-lab` and `demo-app` Infisical projects so `infisical-operator` re-syncs `harbor-registry-secret`.

:::

3. Verify the synced K3s secret authenticates from `runner-01`, then retry `build-image`:

Input:

```bash
kubectl get secret harbor-registry-secret -n demo-app-dev -o jsonpath="{.data.\.dockerconfigjson}" \
  | base64 -d | python3 -c 'import sys,json; print(list(json.load(sys.stdin)["auths"].values())[0]["password"])' \
  | ssh devsecops@10.200.50.241 'sudo docker run --rm -i -v /var/run/docker.sock:/var/run/docker.sock \
    harbor.lab.local/dockerhub/docker:29.10.0-cli \
    sh -c "read -r P; echo \"\$P\" | docker login harbor.lab.local -u \"robot\\\$demo-ci\" --password-stdin"'
```

Output:

```text
Login Succeeded
```

---

## 8. BuildKit `400 Bad Request: Unable to handle service:` on Harbor Token

### Condition

After `Login Succeeded`, `docker build` (`DOCKER_BUILDKIT=1`) fails while fetching metadata for a base image from Harbor with `400 Bad Request: Unable to handle service:`.

![BuildKit failing to fetch Harbor OAuth token with 400 Bad Request](/img/labs/devsecops/harbor-token-400-bad-request.jpg)

### Debug

Check Harbor's `Www-Authenticate` response header first:

Input:

```bash
curl -sk -D - https://harbor.lab.local/v2/ -o /dev/null | grep -i www-authenticate
```

Output:

```text
Www-Authenticate: Bearer realm="http://harbor.lab.local/service/token",service="harbor-registry"
```

Check host Nginx access logs on `harbor-01`:

Input:

```bash
sudo tail -n 5 /var/log/nginx/access.log
```

Output:

```text
10.200.50.103 - - [16/Dec/2026:17:29:11 +0700] "POST /service/token HTTP/1.1" 301 178 "-" "containerd/v2.3.4-k3s1.36"
10.200.50.103 - - [16/Dec/2026:17:29:11 +0700] "GET /service/token HTTP/1.1" 400 26 "http://harbor.lab.local/service/token" "containerd/v2.3.4-k3s1.36"
```

Because `external_url` was commented out in `/opt/harbor/harbor.yml`, Harbor returned `http://` in `Www-Authenticate`. When BuildKit sent `POST /service/token` to HTTP port 80, Nginx returned `301`, which converted `POST` into `GET` and dropped the form body (`service=harbor-registry`), causing `harbor-core` to reject the empty `service` parameter.

### Solve

1. Ensure `external_url: https://harbor.lab.local` is active in `/opt/harbor/harbor.yml` inside [deploy.sh](https://gitlab.com/devsecops-paha/iac) even on existing installations so `Www-Authenticate` uses `https://`.
2. Harden `nginx-harbor.conf.tmpl` with `return 308 https://$host$request_uri;` on port 80, `server_tokens off`, TLS 1.2/1.3 ciphers, and baseline security headers (`Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`), then re-run `plays/deploy_harbor.yml`.
3. Verify `Www-Authenticate` uses `https://` and BuildKit builds cleanly from `runner-01`:

Input:

```bash
curl -sk -D - https://harbor.lab.local/v2/ -o /dev/null | grep -iE "Www-Authenticate|Strict-Transport|X-Content|X-Frame"
```

Output:

```text
Www-Authenticate: Bearer realm="https://harbor.lab.local/service/token",service="harbor-registry"
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
```

---

## 9. Single Worker Overload Stalls ArgoCD Reconciliation (`http2: client connection lost`)

### Condition

`argocd-application-controller-0`, `argocd-server`, and `argocd-image-updater` pile onto one 2 GiB worker node (`k3s-worker-03`), causing `compare_app_state_ms=99902` (`~102s` per app), `http2: client connection lost` watch errors, and `demo-app-dev` stalling in `op=Running` even after Image Updater pushes to Git.

### Debug

Check memory and CPU load on the overloaded worker (`10.200.50.103`):

Input:

```bash
ssh devsecops@10.200.50.103 'free -m | sed -n "2p"; uptime'
```

Output:

```text
Mem:            1961        1914          78           9         106          47
 17:58:26 up  2:35,  2 users,  load average: 32.25, 36.38, 34.27
```

Inspect `argocd-application-controller-0` logs for slow watch/reconcile timing:

Input:

```bash
kubectl logs -n argocd argocd-application-controller-0 --tail=10
```

Output:

```text
Unable to decode an event from the watch stream: http2: client connection lost
Reconciliation completed ... compare_app_state_ms=99902 ... time_ms=102109
```

### Solve

Temporarily cordon the overloaded worker, delete stateless ArgoCD pods so K3s reschedules them onto healthy workers, then uncordon:

Input:

```bash
kubectl cordon k3s-worker-03
```

Output:

```text
node/k3s-worker-03 cordoned
```

Delete the overloaded ArgoCD pods on `k3s-worker-03`:

Input:

```bash
kubectl delete pod argocd-application-controller-0 -n argocd --force --grace-period=0
```

Output:

```text
pod "argocd-application-controller-0" force deleted from argocd namespace
```

Uncordon the worker once `argocd-application-controller-0` settles on another worker:

Input:

```bash
kubectl uncordon k3s-worker-03
```

Output:

```text
node/k3s-worker-03 uncordoned
```

---

## 10. Dual `(default)` StorageClass and Longhorn Volume `degraded`

### Condition

`kubectl get sc` shows both `local-path (default)` and `longhorn (default)` after control-plane restarts, or Prometheus PVC (`pvc-fb29a42e-...`) remains `ROBUSTNESS: degraded` with only one running replica and `precheck new replica failed: insufficient storage`.

### Debug

Check active StorageClasses:

Input:

```bash
kubectl get sc
```

Output:

```text
NAME                   PROVISIONER             RECLAIMPOLICY   VOLUMEBINDINGMODE      ALLOWVOLUMEEXPANSION   AGE
local-path (default)   rancher.io/local-path   Delete          WaitForFirstConsumer   false                  7d13h
longhorn (default)     driver.longhorn.io      Delete          Immediate              true                   7d13h
longhorn-static        driver.longhorn.io      Delete          Immediate              true                   7d13h
```

Check Longhorn volume scheduling conditions (`Scheduled: False / ReplicaSchedulingFailure`) and `Actual Size`:

Input:

```bash
kubectl describe volume.longhorn.io pvc-fb29a42e-6588-472a-b906-4208e0231173 -n longhorn-system | grep -E "Reason:|Message:|Actual Size:"
```

Output:

```text
  Actual Size:  2287828992
    Message:                  precheck new replica failed: insufficient storage
    Reason:                   ReplicaSchedulingFailure
```

Check Longhorn over-provisioning and minimal-available settings:

Input:

```bash
kubectl get setting.longhorn.io storage-over-provisioning-percentage storage-minimal-available-percentage -n longhorn-system
```

Output:

```text
NAME                                   VALUE   APPLIED   AGE
storage-over-provisioning-percentage   100     true      7d13h
storage-minimal-available-percentage   10      true      7d13h
```

Check worker disk availability reported to Longhorn (`avail`, `max`, `Schedulable`):

Input:

```bash
kubectl get nodes.longhorn.io -n longhorn-system -o jsonpath='{range .items[*]}{.metadata.name}: avail={.status.diskStatus.*.storageAvailable} max={.status.diskStatus.*.storageMaximum} cond={.status.diskStatus.*.conditions[?(@.type=="Schedulable")].status}{"\n"}{end}'
```

Output:

```text
k3s-worker-01: avail=2516582400 max=14483001344 cond=True
k3s-worker-02: avail=2202009600 max=14483001344 cond=True
k3s-worker-03: avail=524288000 max=14483001344 cond=False
```

### Solve

1. Unset K3s `local-path` as default immediately:

Input:

```bash
kubectl patch storageclass local-path -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"false"}}}'
```

Output:

```text
storageclass.storage.k8s.io/local-path patched
```

2. Persist `local-storage` under `k3s_server.disable` in `iac/ansible/inventory/*/group_vars/k3s_cluster.yml` (and `/etc/rancher/k3s/config.yaml` on control-plane nodes) so K3s's built-in `local-storage` Addon does not restore `is-default-class: "true"` on control-plane restarts.

3. Enable `storageOverProvisioningPercentage: '200'` alongside `storageMinimalAvailablePercentage: '10'` in `helm/argocd/base/infrastructure/longhorn.yaml` so thin-provisioned 5Gi volumes pass Longhorn's Scheduling Space Condition.

4. Reclaim containerd space on constrained worker root disks (or mount a dedicated `/var/lib/longhorn` disk >= `20G`) so `(StorageAvailable - ActualSize) > StorageMaximum * 10%` holds on every target worker:

Input:

```bash
sudo k3s crictl rmi --prune
```

Output:

```text
Deleted: docker.io/rancher/mirrored-pause:3.10.2
```

:::tip Verify Rebuild Completion

Monitor `kubectl get volumes.longhorn.io -n longhorn-system` and `kubectl get replicas.longhorn.io -n longhorn-system` until all 3 worker replicas show `state=running` and `ROBUSTNESS` transitions from `degraded` to `healthy`.

:::

---

## 11. Prometheus Unbounded Memory Stalls Longhorn & HPA Metrics (`FailedGetResourceMetric`)

### Condition

ArgoCD reports `kube-prometheus-stack` `Degraded` (alongside older PreSync timeouts from initial boot), `longhorn` stuck `Progressing` on readiness probe timeouts, and `demo-app-dev` `Degraded` on HPA `demo-frontend` (`FailedGetResourceMetric`).

![ArgoCD kube-prometheus-stack Degraded status and PreSync failure](/img/labs/devsecops/argocd-prometheus-presync-degraded.jpg)

![ArgoCD longhorn-manager readiness probe timeout on overloaded worker](/img/labs/devsecops/argocd-longhorn-probe-timeout.png)

![ArgoCD demo-frontend HPA failing to retrieve CPU resource metrics](/img/labs/devsecops/argocd-hpa-failed-metrics.png)

### Debug

Check per-node CPU and memory usage first:

Input:

```bash
kubectl top nodes
```

Output:

```text
NAME            CPU(cores)   CPU(%)   MEMORY(bytes)   MEMORY(%)
k3s-worker-01   624m         31%      1412Mi          71%
k3s-worker-02   428m         21%      1123Mi          57%
k3s-worker-03   1995m        99%      1675Mi          85%
```

Inspect `metrics-server` logs to confirm why HPA cannot scrape `demo-frontend` on `k3s-worker-03`:

Input:

```bash
kubectl logs -n kube-system -l k8s-app=metrics-server --tail=5
```

Output:

```text
E1216 13:08:03.678779       1 scraper.go:147] "Failed to scrape node, timeout to access kubelet" err="Get \"https://10.200.50.103:10250/metrics/resource\": context deadline exceeded" node="k3s-worker-03" timeout="10s"
```

Check top memory-consuming pods across the cluster:

Input:

```bash
kubectl top pods -A --no-headers | sort -k3 -hr | head -n 5
```

Output:

```text
monitoring        prometheus-kube-prometheus-stack-prometheus-0     293m   982Mi
argocd            argocd-application-controller-0                   82m    366Mi
longhorn-system   longhorn-manager-kw4vv                            92m    105Mi
```

Without a memory limit, Prometheus (`982Mi`) saturates `k3s-worker-03` (`1961Mi` total, `kswapd0` thrashing CPU at 99%), causing `longhorn-manager`, `prometheus-0`, and `metrics-server` kubelet scrapes on `k3s-worker-03` to time out together.

### Solve

1. Cap Prometheus memory and widen the scrape interval inside `helm/argocd/base/infrastructure/monitoring.yaml` (`valuesObject.prometheus.prometheusSpec`):

```yaml
valuesObject:
  prometheus:
    prometheusSpec:
      scrapeInterval: 60s
      evaluationInterval: 60s
      resources:
        requests:
          cpu: 100m
          memory: 512Mi
        limits:
          cpu: 500m
          memory: 1Gi
```

2. Cordon `k3s-worker-03` before moving `demo-frontend` off the busy node:

Input:

```bash
kubectl cordon k3s-worker-03
```

Output:

```text
node/k3s-worker-03 cordoned
```

3. Delete the `demo-frontend` pod so K3s reschedules it onto another worker:

Input:

```bash
kubectl delete pod -n demo-app-dev -l app.kubernetes.io/name=frontend
```

Output:

```text
pod "demo-frontend-64b497cfc6-h88dg" deleted from demo-app-dev namespace
```

4. Wait for the Deployment rollout to succeed:

Input:

```bash
kubectl rollout status deploy/demo-frontend -n demo-app-dev --timeout=120s
```

Output:

```text
deployment "demo-frontend" successfully rolled out
```

5. Uncordon `k3s-worker-03` once scheduling completes:

Input:

```bash
kubectl uncordon k3s-worker-03
```

Output:

```text
node/k3s-worker-03 uncordoned
```

6. Verify `demo-frontend` HPA returns `ValidMetricFound`:

Input:

```bash
kubectl describe hpa demo-frontend -n demo-app-dev | grep -A4 "Conditions:"
```

Output:

```text
Conditions:
  Type            Status  Reason              Message
  ----            ------  ------              -------
  AbleToScale     True    ReadyForNewScale    recommended size matches current size
  ScalingActive   True    ValidMetricFound    the HPA was able to successfully calculate a replica count from cpu resource utilization (percentage of request)
```
