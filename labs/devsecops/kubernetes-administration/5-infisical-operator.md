---
sidebar_position: 5
---

# Infisical Operator & Secret Sync

Verify the Infisical Operator controller (`infisical` namespace), trace `InfisicalSecret` custom resources to Kubernetes `Secret` objects across `argocd` and application namespaces (`demo-app-dev`), and confirm runtime environment injection inside running pods.

---

## 1. Verify Infisical Operator Controller

Check that the `infisical-opera-controller-manager` pod is healthy:

Input:

```bash
kubectl get pods -n infisical -o wide
```

Output:

```text
NAME                                                  READY   STATUS    RESTARTS      AGE     IP            NODE
infisical-opera-controller-manager-5dbb474fbc-f6wdh   1/1     Running   6 (14m ago)   3h45m   10.42.3.125   k3s-worker-01
```

---

## 2. Inspect `InfisicalSecret` Custom Resources

List all `InfisicalSecret` objects synced across ArgoCD (`harbor-credentials-for-image-updater`) and app namespaces (`demo-app-dev`):

Input:

```bash
kubectl get infisicalsecret -A
```

Output:

```text
NAMESPACE      NAME                                   AGE
argocd         harbor-credentials-for-image-updater   3d21h
demo-app-dev   demo-backend-infisical                 4h18m
demo-app-dev   demo-frontend-infisical                4h18m
demo-app-dev   harbor-registry-secret-infisical       4h18m
```

Check `InfisicalSecret` reconcile conditions (`OK OK OK` confirms Universal Auth login and secret polling succeeded):

Input:

```bash
kubectl get infisicalsecret demo-backend-infisical -n demo-app-dev -o jsonpath='{.status.conditions[*].reason} -> {.status.conditions[1].message}{"\n"}'
```

Output:

```text
OK OK OK -> Infisical controller has started syncing your secrets. Last reconcile synced 6 secrets
```

---

## 3. Verify Synced Kubernetes Secrets & Pod Env Injection

Verify the synced `Opaque` and `kubernetes.io/dockerconfigjson` Secrets in `demo-app-dev`:

Input:

```bash
kubectl get secrets -n demo-app-dev
```

Output:

```text
NAME                         TYPE                             DATA   AGE
demo-backend-secret          Opaque                           6      3h45m
demo-frontend-secret         Opaque                           6      3h45m
harbor-registry-secret       kubernetes.io/dockerconfigjson   1      3h45m
infisical-auth-credentials   Opaque                           2      3h46m
```

Confirm `harbor-registry-secret` exists in `argocd` for ArgoCD Image Updater pulls:

Input:

```bash
kubectl get secrets -n argocd | grep harbor
```

Output:

```text
harbor-registry-secret                       kubernetes.io/dockerconfigjson   1      3d20h
```

Verify injected runtime variables directly inside the running `demo-backend` container:

Input:

```bash
kubectl exec -n demo-app-dev deploy/demo-backend -- env | grep -E "^(APP_|PORT|HOSTNAME)" | sort
```

Output:

```text
APP_COMPONENT=backend
APP_ENV=development
APP_GREETING=Hello from Infisical Development Environment
HOSTNAME=demo-backend-6db574b6db-29qp7
PORT=8080
```
