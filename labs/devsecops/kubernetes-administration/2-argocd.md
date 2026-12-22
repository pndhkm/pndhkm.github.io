---
sidebar_position: 2
---

import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';


# ArgoCD & Image Updater

Manage ArgoCD App-of-Apps reconciliation (`infrastructure-root`, `apps-root`), access the Web UI at `argocd.devsecops.local`, inspect Application sync status, trigger hard Git refreshes, and verify ArgoCD Image Updater write-back commits.

<ThemedImage
  alt="ArgoCD App-of-Apps and Image Updater Architecture"
  sources={{
    light: useBaseUrl('/img/labs/devsecops/argocd-app-of-apps-light.svg'),
    dark: useBaseUrl('/img/labs/devsecops/argocd-app-of-apps-dark.svg'),
  }}
/>

---

## 1. Access ArgoCD Web UI (`argocd.devsecops.local`)

Check the ArgoCD Ingress rule defined in `helm/argocd/clusters/nonprod/patches/argocd-ingress.yaml`:

Input:

```bash
kubectl get ingress -n argocd
```

Output:

```text
NAME                    CLASS     HOSTS                    ADDRESS         PORTS   AGE
argocd-server-ingress   traefik   argocd.devsecops.local   10.200.50.220   80      3d21h
```

Verify the workstation `/etc/hosts` entry mapping `argocd.devsecops.local` to the Traefik MetalLB VIP `10.200.50.220`:

Input:

```bash
grep argocd /etc/hosts
```

Output:

```text
10.200.50.220 argocd.devsecops.local prometheus-k3s.devsecops.local dev.demo.lab.local staging.demo.lab.local
```

Retrieve the initial `admin` password from `argocd-initial-admin-secret`:

Input:

```bash
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d; echo
```

Output:

```text
<ARGOCD_ADMIN_PASSWORD>
```

Open `http://argocd.devsecops.local` in a browser and sign in as `admin`:

![ArgoCD Web UI login page at argocd.devsecops.local](/img/labs/devsecops/argocd-login-ui.jpg)

---

## 2. Inspect ArgoCD Control-Plane Pods

Verify all 8 ArgoCD control-plane and Image Updater pods are running across worker nodes:

Input:

```bash
kubectl get pods -n argocd -o wide
```

Output:

```text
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

---

## 3. Application Inventory & Sync Verification

Check sync and health status for all managed ArgoCD Applications:

Input:

```bash
kubectl get applications -n argocd
```

Output:

```text
NAME                       SYNC STATUS   HEALTH STATUS
apps-root                  Synced        Healthy
csi-snapshotter            Synced        Healthy
demo-app-dev               Synced        Healthy
infisical-operator         Synced        Healthy
infrastructure-manifests   Synced        Healthy
infrastructure-root        Synced        Healthy
kube-prometheus-stack      Synced        Healthy
longhorn                   Synced        Healthy
metallb                    Synced        Healthy
metallb-config             Synced        Healthy
```

![All 10 ArgoCD Applications Healthy and Synced](/img/labs/devsecops/argocd-all-healthy-apps.jpg)

Inspect the root infrastructure Application Git revision (`argocd/clusters/nonprod`):

Input:

```bash
kubectl get application infrastructure-root -n argocd -o jsonpath='repo={.spec.source.repoURL} path={.spec.source.path} rev={.status.sync.revision} status={.status.sync.status}/{.status.health.status}{"\n"}'
```

Output:

```text
repo=https://gitlab.com/devsecops-paha/helm.git path=argocd/clusters/nonprod rev=f1690025322164307e15921f972e9bd0635ba87a status=Synced/Healthy
```

Inspect the workload Application Git revision (`demo-app`):

Input:

```bash
kubectl get application demo-app-dev -n argocd -o jsonpath='repo={.spec.source.repoURL} path={.spec.source.path} rev={.status.sync.revision} status={.status.sync.status}/{.status.health.status}{"\n"}'
```

Output:

```text
repo=https://gitlab.com/devsecops-paha/helm.git path=demo-app rev=f1690025322164307e15921f972e9bd0635ba87a status=Synced/Healthy
```

---

## 4. Force Git Refresh & Check Image Updater

Trigger an immediate Git refresh without waiting for the default 3-minute polling interval:

Input:

```bash
kubectl annotate application demo-app-dev -n argocd argocd.argoproj.io/refresh=hard --overwrite
```

Output:

```text
application.argoproj.io/demo-app-dev annotated
```

Tail ArgoCD Image Updater logs to verify Harbor tag detection and Git write-back (`demo-app/.argocd-source-demo-app-dev.yaml`):

Input:

```bash
kubectl logs -n argocd -l app.kubernetes.io/name=argocd-image-updater --tail=5
```

Output:

```text
time="2026-12-16T11:07:13Z" level=info msg="git push origin main" dir=/tmp/git-demo-app-dev88025837 execID=6f044
time="2026-12-16T11:07:15Z" level=info msg="Successfully updated the live application spec" application=demo-app-dev
time="2026-12-16T11:07:15Z" level=info msg="Processing results: applications=2 images_considered=4 images_skipped=0 images_updated=2 errors=0"
```
