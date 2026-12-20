---
sidebar_position: 7
---

# End-to-End GitOps & CI/CD Validation

Validate the full pipeline flow from developer push on `dev` through GitLab Runner (`deploy-lab`) -> Harbor (`robot$demo-ci`) -> ArgoCD Image Updater -> ArgoCD -> K3s HA -> Infisical.

---

## 1. Deploy `demo-app` Umbrella Chart (`helm`)

Add the stateless `demo-app` umbrella chart (`demo-app-common`, `demo-app-frontend`, `demo-app-backend`) and `argocd/demo-app/application-{dev,main,prod}.yaml`, then validate before pushing.

Input:

```bash
helm lint demo-app
```

Output:

```text
==> Linting demo-app
[INFO] Chart.yaml: icon is recommended

1 chart(s) linted, 0 chart(s) failed
```

Once pushed to `helm` `main`, `apps-root` creates the target application namespaces and `InfisicalSecret` objects matched by `helm/argocd/clusters/nonprod/patches/apps-root.yaml` (`*/application-dev.yaml` when constraining RAM to `dev`, or `{*/application-dev.yaml,*/application-main.yaml}` when `staging` is also active).

---

## 2. Sync App-Scoped Infisical Credentials (`iac`)

Run the `argocd` tag so Ansible detects `InfisicalSecret` objects referencing `projectId: e9b4c5ad-26a9-4051-9b52-afd0fe5cdbce` and injects `infisical-auth-credentials` using the `demo-app` `Viewer` identity.

Input:

```bash
ansible-playbook -i iac/ansible/inventory/shared -i iac/ansible/inventory/nonprod iac/ansible/plays/k3s_install.yml --tags argocd
```

Output:

```text
TASK [argocd : ArgoCD | Cari InfisicalSecret di cluster (namespace & project yang butuh kredensial)] ***
ok: [k3s-master-01]

TASK [argocd : ArgoCD | Bootstrap — Buat infisical-auth-credentials] ***
changed: [k3s-master-01]

PLAY RECAP *********************************************************************
k3s-master-01              : ok=35   changed=8    unreachable=0    failed=0
```

Verify secrets synced by Infisical Operator in `demo-app-dev`:

Input:

```bash
kubectl get secrets -n demo-app-dev
```

Output:

```text
NAME                         TYPE                             DATA   AGE
demo-backend-secret          Opaque                           6      36s
demo-frontend-secret         Opaque                           6      35s
harbor-registry-secret       kubernetes.io/dockerconfigjson   1      34s
infisical-auth-credentials   Opaque                           2      80s
```

---

## 3. Trigger CI Pipeline (`demo-backend` & `demo-frontend`)

Push stateless application sources to the `dev` branch. `multipass-runner-demo-app` (`deploy-lab`) picks up `sast-secretleak`, `dependency_check`, `build-image`, `image_scan`, `wiki-*-notify`, and `push-image` (see [CI/CD Template Breakdown](./ci-cd/1-presets-and-pipeline-flow.md) for per-file behavior and branch rules).

![GitLab demo-app runner executing CI jobs on demo-backend](/img/labs/devsecops/gitlab-demo-app-runner-online-jobs.png)

All 6 pipeline stages (`sast`, `sca`, `build`, `sca-image`, `notify`, `push`) pass on `dev`, pushing `dev` and `v0.1.1-dev` tags for both `demo-backend` and `demo-frontend` to `harbor.lab.local/demo-app/*`:

![All pipeline stages passed on demo-backend dev branch](/img/labs/devsecops/gitlab-demo-backend-pipeline-passed.png)

![Harbor demo-frontend repository receiving dev and v0.1.1-dev tags](/img/labs/devsecops/harbor-demo-frontend-tags.png)

---

## 4. ArgoCD Image Updater Git Write-Back (`helm`)

ArgoCD Image Updater detects `v0.1.1-dev` in Harbor and commits `demo-app/.argocd-source-demo-app-dev.yaml` to `gitlab.com/devsecops-paha/helm`:

Pull the latest `helm` commit:

Input:

```bash
git pull --ff-only origin main
```

Output:

```text
Updating ...
 demo-app/.argocd-source-demo-app-dev.yaml | 14 ++++++++++++++
```

Inspect the generated source override file:

Input:

```bash
cat demo-app/.argocd-source-demo-app-dev.yaml
```

Output:

```yaml
helm:
  parameters:
  - name: frontend.image.repository
    value: harbor.lab.local/demo-app/demo-frontend
    forcestring: true
  - name: frontend.image.tag
    value: v0.1.1-dev
    forcestring: true
  - name: backend.image.repository
    value: harbor.lab.local/demo-app/demo-backend
    forcestring: true
  - name: backend.image.tag
    value: v0.1.1-dev
    forcestring: true
```

---

## 5. Verify Pods, Infisical Runtime Injection, and Ingress (`dev`)

ArgoCD syncs `demo-app-dev` (`Synced` / `Healthy`) and both pods run with environment values injected by Infisical Operator:

Input:

```bash
kubectl get pods,ingress -n demo-app-dev -o wide
```

Output:

```text
NAME                                 READY   STATUS    RESTARTS   AGE   IP           NODE            NOMINATED NODE   READINESS GATES
pod/demo-backend-6db574b6db-29qp7    1/1     Running   0          46s   10.42.4.72   k3s-worker-02   <none>           <none>
pod/demo-frontend-64b497cfc6-h88dg   1/1     Running   0          42s   10.42.5.68   k3s-worker-03   <none>           <none>

NAME                                      CLASS     HOSTS                    ADDRESS         PORTS   AGE
ingress.networking.k8s.io/demo-backend    traefik   api.dev.demo.lab.local   10.200.50.220   80      103m
ingress.networking.k8s.io/demo-frontend   traefik   dev.demo.lab.local       10.200.50.220   80      103m
```

![ArgoCD demo-app-dev resource tree Synced and Healthy](/img/labs/devsecops/argocd-demo-app-dev-tree.jpg)

![ArgoCD live manifest view of Infisical-synced demo-backend-secret](/img/labs/devsecops/argocd-demo-backend-secret.jpg)

Verify HPA metrics resolve from `metrics-server` (`ValidMetricFound`):

Input:

```bash
kubectl get hpa -n demo-app-dev
```

Output:

```text
NAME            REFERENCE                  TARGETS       MINPODS   MAXPODS   REPLICAS   AGE
demo-backend    Deployment/demo-backend    cpu: 2%/80%   1         2         1          3d19h
demo-frontend   Deployment/demo-frontend   cpu: 2%/80%   1         2         1          3d19h
```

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

Confirm your workstation `/etc/hosts` resolves `dev.demo.lab.local` to Traefik VIP `10.200.50.220` before browser checks:

Input:

```bash
grep -E "devsecops\.local|demo\.lab\.local|harbor\.lab\.local" /etc/hosts
```

Output:

```text
10.200.50.105 harbor.lab.local
10.200.50.220 dev.demo.lab.local
10.200.50.220 argocd.devsecops.local
```

Verify the frontend Nginx runtime config (`/env.json`) through Traefik VIP `10.200.50.220`:

Input:

```bash
curl -sS -H "Host: dev.demo.lab.local" http://10.200.50.220/env.json
```

Output:

```json
{
  "service": "demo-frontend",
  "env": "development",
  "greeting": "Hello from Infisical Development Environment"
}
```

Verify the frontend reverse-proxy route to the backend (`/api/info`):

Input:

```bash
curl -sS -H "Host: dev.demo.lab.local" http://10.200.50.220/api/info
```

Output:

```json
{"service":"demo-backend","env":"development","greeting":"Hello from Infisical Development Environment","hostname":"demo-backend-6db574b6db-29qp7","path":"/api/info","timestamp":"2026-12-16T11:10:22.956Z"}
```

![Live browser verification of dev.demo.lab.local rendering frontend and backend JSON](/img/labs/devsecops/dev-demo-app-browser.png)

---

## 6. Staging (`main`) & Release Promotion (`vX.Y.Z`) Reference

Once host RAM permits enabling `demo-app-main` alongside `demo-app-dev`:

- Update `helm/argocd/clusters/nonprod/patches/apps-root.yaml` `include` to `{*/application-dev.yaml,*/application-main.yaml}` so `demo-app-main` deploys `staging.demo.lab.local` and watches `^v.*-rc` Harbor tags pushed from `main`/`master`.
- Tagging a release (`git tag v1.0.0 && git push origin v1.0.0`) runs `promote-image` in `templates/build/push.yml` (re-tagging `:main` to `:v1.0.0` without rebuilding), ready for manual production selection in `demo-app/.argocd-source-demo-app-prod.yaml`. See [Build, Push & Immutable Promote](./ci-cd/4-build-push-and-promote.md).
