---
sidebar_position: 3
---

import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';


# MetalLB & Traefik Ingress

Operate L2 LoadBalancer IP allocation (`metallb-system`), verify speaker and controller pods across nodes, inspect `IPAddressPool` and `L2Advertisement` manifests (`helm/argocd`), and confirm Traefik owns external VIP `10.200.50.220`.

<ThemedImage
  alt="MetalLB L2 LoadBalancer and Traefik Ingress Flow"
  sources={{
    light: useBaseUrl('/img/labs/devsecops/metallb-traefik-flow-light.svg'),
    dark: useBaseUrl('/img/labs/devsecops/metallb-traefik-flow-dark.svg'),
  }}
/>

---

## 1. Verify MetalLB Controller & Speaker Pods

`metallb-controller` runs as a single Deployment, while `metallb-speaker` runs on every cluster node (`master` + `worker`) to answer ARP requests for L2 LoadBalancer VIPs:

Input:

```bash
kubectl get pods -n metallb-system -o wide
```

Output:

```text
NAME                                  READY   STATUS    RESTARTS        AGE     IP              NODE
metallb-controller-55d5cb7f44-jljds   1/1     Running   11 (14m ago)    3d21h   10.42.3.114     k3s-worker-01
metallb-speaker-5j6dm                 4/4     Running   8 (5h25m ago)   3d21h   10.200.50.111   k3s-master-01
metallb-speaker-mstrw                 4/4     Running   15 (19m ago)    3d21h   10.200.50.25    k3s-master-02
metallb-speaker-mzhjm                 4/4     Running   14 (16m ago)    3d21h   10.200.50.168   k3s-master-03
metallb-speaker-qnlm7                 4/4     Running   94 (11m ago)    3d21h   10.200.50.103   k3s-worker-03
metallb-speaker-whsng                 4/4     Running   25 (14m ago)    3d21h   10.200.50.133   k3s-worker-01
metallb-speaker-xlx6g                 4/4     Running   9 (5h23m ago)   3d21h   10.200.50.198   k3s-worker-02
```

---

## 2. Inspect `IPAddressPool` & `L2Advertisement`

List the MetalLB pool and L2 advertisement resources reconciled by `metallb-config`:

Input:

```bash
kubectl get ipaddresspool,l2advertisement -n metallb-system
```

Output:

```text
NAME                                    AUTO ASSIGN   AVOID BUGGY IPS   ADDRESSES
ipaddresspool.metallb.io/default-pool   true          false             ["10.200.50.220-10.200.50.230"]

NAME                                          IPADDRESSPOOLS
l2advertisement.metallb.io/l2-advertisement   ["default-pool"]
```

Inspect the full `default-pool` spec and ArgoCD tracking metadata:

Input:

```bash
kubectl get ipaddresspool default-pool -n metallb-system -o yaml
```

Output:

```yaml
apiVersion: metallb.io/v1beta1
kind: IPAddressPool
metadata:
  name: default-pool
  namespace: metallb-system
spec:
  addresses:
    - 10.200.50.220-10.200.50.230
  autoAssign: true
  avoidBuggyIPs: false
```

Check `metallb-speaker` reconciliation logs:

Input:

```bash
kubectl logs -n metallb-system -l app.kubernetes.io/component=speaker --tail=6
```

Output:

```text
{"caller":"service_controller.go:64","controller":"ServiceReconciler","level":"info","start reconcile":"monitoring/kube-prometheus-stack-prometheus","ts":"2026-12-16T13:44:16Z"}
{"caller":"service_controller.go:115","controller":"ServiceReconciler","end reconcile":"monitoring/kube-prometheus-stack-prometheus","level":"info","ts":"2026-12-16T13:44:16Z"}
{"caller":"service_controller.go:64","controller":"ServiceReconciler","level":"info","start reconcile":"monitoring/prometheus-operated","ts":"2026-12-16T13:44:16Z"}
{"caller":"service_controller.go:115","controller":"ServiceReconciler","end reconcile":"monitoring/prometheus-operated","level":"info","ts":"2026-12-16T13:44:16Z"}
```

---

## 3. Verify Traefik LoadBalancer VIP & Ingress Routes

Confirm K3s's built-in `traefik` Service holds `EXTERNAL-IP` `10.200.50.220` from `default-pool`:

Input:

```bash
kubectl get svc traefik -n kube-system
```

Output:

```text
NAME      TYPE           CLUSTER-IP     EXTERNAL-IP     PORT(S)                      AGE
traefik   LoadBalancer   10.43.46.151   10.200.50.220   80:30423/TCP,443:30529/TCP   3d21h
```

List all active Traefik Ingress objects sharing VIP `10.200.50.220`:

Input:

```bash
kubectl get ingress -A
```

Output:

```text
NAMESPACE      NAME                               CLASS     HOSTS                            ADDRESS         PORTS   AGE
argocd         argocd-server-ingress              traefik   argocd.devsecops.local           10.200.50.220   80      3d21h
demo-app-dev   demo-backend                       traefik   api.dev.demo.lab.local           10.200.50.220   80      4h20m
demo-app-dev   demo-frontend                      traefik   dev.demo.lab.local               10.200.50.220   80      4h20m
monitoring     kube-prometheus-stack-prometheus   traefik   prometheus-k3s.devsecops.local   10.200.50.220   80      3d20h
```
