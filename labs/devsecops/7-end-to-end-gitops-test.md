---
sidebar_position: 7
---

# End-to-End GitOps & CI/CD Validation

Validate the full pipeline flow from developer push on `dev` through **GitLab Runner (`deploy-lab`) → Harbor (`robot$demo-ci`) → ArgoCD Image Updater → ArgoCD → K3s HA → Infisical**.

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

Once pushed to `helm` `main`, `apps-root` automatically creates `demo-app-dev` and `demo-app-main` namespaces plus their `InfisicalSecret` objects.

---

## 2. Sync App-Scoped Infisical Credentials (`iac`)

Run the `argocd` tag so Ansible detects `InfisicalSecret` objects referencing `projectId: e9b4c5ad-26a9-4051-9b52-afd0fe5cdbce` and injects `infisical-auth-credentials` using the `demo-app` `Viewer` identity.

Input:

```bash
cd iac/ansible
ansible-playbook -i inventory/shared -i inventory/nonprod plays/k3s_install.yml --tags argocd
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
sudo k3s kubectl get secrets -n demo-app-dev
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

Push stateless application sources to the `dev` branch. `multipass-runner-demo-app` (`deploy-lab`) picks up `sast-secretleak`, `dependency_check`, `sast-semgrep-scan`, `build-image`, `image_scan`, and `push-image`.

![GitLab demo-app runner executing CI jobs on demo-backend](/img/labs/devsecops/gitlab-demo-app-runner-online-jobs.png)
