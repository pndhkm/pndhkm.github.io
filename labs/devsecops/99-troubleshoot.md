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

Input:

```bash
free -h
helm list -a -n argocd
```

Output:

```text
               total        used        free      shared  buff/cache   available
Mem:            18Gi        17Gi       261Mi       116Mi       1.8Gi       1.6Gi
Swap:          4.0Gi       4.0Gi        13Mi

NAME    NAMESPACE  REVISION  STATUS           CHART
argocd  argocd     1         pending-install  argo-cd-10.20.9
```

### Solve

Stop unused local VMs (if running all nodes on one constrained host), remove the stuck release, and re-run the `argocd` tag:

```bash
# On single-host lab hypervisors, free RAM/swap on non-cluster VMs first
helm uninstall argocd -n argocd
ansible-playbook -i inventory/shared -i inventory/nonprod plays/k3s_install.yml --tags argocd
```

---

## 5. CoreDNS `CrashLoopBackOff` Breaks Longhorn & Cluster DNS

### Condition

Longhorn pods stall (`longhorn-ui` exits `host not found in upstream "longhorn-backend"` and `longhorn-manager` times out on `*.longhorn-system.svc`).

### Debug

Input:

```bash
kubectl get pods -n kube-system
kubectl logs -n kube-system coredns-7dfb7cdcb4-4l2qh --tail=10
```

Output:

```text
coredns-7dfb7cdcb4-4l2qh   0/1   CrashLoopBackOff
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

Check Harbor's `Www-Authenticate` header and host Nginx access logs on `harbor-01`:

Input:

```bash
curl -sk -D - https://harbor.lab.local/v2/ -o /dev/null | grep -i www-authenticate
sudo tail -n 5 /var/log/nginx/access.log
```

Output:

```text
Www-Authenticate: Bearer realm="http://harbor.lab.local/service/token",service="harbor-registry"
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

Compare memory and CPU load across all three worker VMs, then inspect `argocd-application-controller-0` logs:

Input:

```bash
for ip in 10.200.50.133 10.200.50.198 10.200.50.103; do
  echo "=== $ip ==="
  ssh devsecops@$ip 'free -m | sed -n "2p"; uptime'
done
kubectl logs -n argocd argocd-application-controller-0 --tail=10
```

Output:

```text
=== 10.200.50.133 ===
Mem:            1961        1074         172           5         907         886
 17:58:22 up  2:36,  2 users,  load average: 4.08, 2.51, 1.86
=== 10.200.50.198 ===
Mem:            1961         977          85           5        1088         984
 17:58:24 up  2:36,  2 users,  load average: 0.90, 0.61, 0.66
=== 10.200.50.103 ===
Mem:            1961        1914          78           9         106          47
 17:58:26 up  2:35,  2 users,  load average: 32.25, 36.38, 34.27

Unable to decode an event from the watch stream: http2: client connection lost
Reconciliation completed ... compare_app_state_ms=99902 ... time_ms=102109
```

### Solve

Temporarily cordon the overloaded worker, delete stateless ArgoCD / app pods (`argocd-server`, `argocd-image-updater`, `argocd-application-controller-0`) so K3s reschedules them onto `k3s-worker-01` and `k3s-worker-02`, then uncordon:

```bash
kubectl cordon k3s-worker-03
kubectl delete pod -n argocd -l app.kubernetes.io/name=argocd-server
kubectl delete pod -n argocd -l app.kubernetes.io/name=argocd-image-updater
kubectl delete pod argocd-application-controller-0 -n argocd --force --grace-period=0
# Wait until controller schedules onto worker-01/02 and becomes Ready
kubectl uncordon k3s-worker-03
```

Output after rescheduling:

```text
Reconciliation completed ... application=demo-app-dev ... time_ms=209
```

---

## 10. Dual `(default)` StorageClass and Longhorn Volume `degraded`

### Condition

`kubectl get sc` shows both `local-path (default)` and `longhorn (default)`, and Prometheus PVC (`pvc-fb29a42e-...`) remains `ROBUSTNESS: degraded` with only one running replica.

### Debug

Check Longhorn replicas and node disk scheduling conditions:

Input:

```bash
kubectl get sc
kubectl get replicas.longhorn.io -n longhorn-system
kubectl get nodes.longhorn.io -n longhorn-system -o jsonpath='{range .items[*]}{.metadata.name}: {.status.diskStatus.*.conditions[?(@.type=="Schedulable")].message}{"\n"}{end}'
```

Output:

```text
storageclass.storage.k8s.io/local-path (default)   rancher.io/local-path
storageclass.storage.k8s.io/longhorn (default)     driver.longhorn.io

pvc-fb29a42e-6588-472a-b906-4208e0231173-r-b37997e2   v1   running   k3s-worker-03

k3s-worker-01: Disk ... is not schedulable for more replica; Actual space usage condition failed: CurrentAvailable = 2516582400 is less than or equal to MinimalAvailable = 3620750336 (25% of Storage Max).
k3s-worker-02: Disk ... is not schedulable for more replica; Actual space usage condition failed: CurrentAvailable = 2306867200 is less than or equal to MinimalAvailable = 3620750336 (25% of Storage Max).
```

### Solve

1. Unset K3s `local-path` as default so only `longhorn` stays `(default)` (persisted in `iac/ansible/roles/longhorn/tasks/main.yml`):

```bash
kubectl patch storageclass local-path \
  -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"false"}}}'
```

2. On production/on-prem nodes, mount dedicated storage disks or expand worker disks so free space stays above 25%. For constrained 15 GiB lab disks, set `storage-minimal-available-percentage` to `10` (persisted via `defaultSettings.storageMinimalAvailablePercentage: '10'` in `helm/argocd/base/infrastructure/longhorn.yaml`):

```bash
kubectl patch settings.longhorn.io storage-minimal-available-percentage -n longhorn-system \
  --type=merge -p '{"value":"10"}'
```

:::tip Verify Rebuild Completion

Monitor `kubectl get engines.longhorn.io -n longhorn-system` and `kubectl get volumes.longhorn.io -n longhorn-system` until all 3 worker replicas finish syncing and `ROBUSTNESS` changes from `degraded` to `healthy`.

:::
