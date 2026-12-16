---
sidebar_position: 6
---

# Prometheus & Monitoring

Operate `kube-prometheus-stack` in `monitoring`, inspect Prometheus StatefulSet memory limits (`1Gi` limit, `60s` scrape interval) and live pod footprint, verify `ServiceMonitor` targets across `monitoring` and `argocd`, and check Prometheus Ingress exposure.

---

## 1. Verify Monitoring Pods & Resource Footprint

List all `kube-prometheus-stack` pods (Prometheus, Alertmanager, kube-state-metrics, Prometheus Operator, and per-node Node Exporter):

Input:

```bash
kubectl get pods -n monitoring -o wide
```

Output:

```text
NAME                                                       READY   STATUS    RESTARTS        AGE     IP              NODE
alertmanager-kube-prometheus-stack-alertmanager-0          2/2     Running   4 (5h24m ago)   3d20h   10.42.4.68      k3s-worker-02
kube-prometheus-stack-kube-state-metrics-dd8f6459d-9t826   1/1     Running   16 (14m ago)    3d20h   10.42.3.110     k3s-worker-01
kube-prometheus-stack-operator-d59864b74-vtcr6             1/1     Running   11 (14m ago)    3d20h   10.42.3.112     k3s-worker-01
kube-prometheus-stack-prometheus-node-exporter-ftkzn       1/1     Running   15 (12m ago)    3d20h   10.200.50.103   k3s-worker-03
kube-prometheus-stack-prometheus-node-exporter-jtv94       1/1     Running   3 (19m ago)     3d20h   10.200.50.25    k3s-master-02
kube-prometheus-stack-prometheus-node-exporter-kwnv4       1/1     Running   2 (5h25m ago)   3d20h   10.200.50.111   k3s-master-01
kube-prometheus-stack-prometheus-node-exporter-lzxwx       1/1     Running   3 (14m ago)     3d20h   10.200.50.133   k3s-worker-01
kube-prometheus-stack-prometheus-node-exporter-np65r       1/1     Running   2 (5h24m ago)   3d20h   10.200.50.198   k3s-worker-02
kube-prometheus-stack-prometheus-node-exporter-tjrq5       1/1     Running   3 (17m ago)     3d20h   10.200.50.168   k3s-master-03
prometheus-kube-prometheus-stack-prometheus-0              2/2     Running   0               3m58s   10.42.5.83      k3s-worker-03
```

Confirm the Prometheus container enforces the `1Gi` memory limit set in `helm/argocd/base/infrastructure/monitoring.yaml`:

Input:

```bash
kubectl get statefulset prometheus-kube-prometheus-stack-prometheus -n monitoring -o jsonpath='{.spec.template.spec.containers[0].resources}{"\n"}'
```

Output:

```text
{"limits":{"cpu":"500m","memory":"1Gi"},"requests":{"cpu":"100m","memory":"512Mi"}}
```

Check real-time CPU and memory consumption across monitoring pods:

Input:

```bash
kubectl top pods -n monitoring
```

Output:

```text
NAME                                                       CPU(cores)   MEMORY(bytes)
alertmanager-kube-prometheus-stack-alertmanager-0          1m           32Mi
kube-prometheus-stack-kube-state-metrics-dd8f6459d-9t826   4m           31Mi
kube-prometheus-stack-operator-d59864b74-vtcr6             5m           46Mi
kube-prometheus-stack-prometheus-node-exporter-ftkzn       1m           24Mi
kube-prometheus-stack-prometheus-node-exporter-jtv94       2m           14Mi
kube-prometheus-stack-prometheus-node-exporter-kwnv4       1m           8Mi
kube-prometheus-stack-prometheus-node-exporter-lzxwx       1m           16Mi
kube-prometheus-stack-prometheus-node-exporter-np65r       1m           16Mi
kube-prometheus-stack-prometheus-node-exporter-tjrq5       2m           8Mi
prometheus-kube-prometheus-stack-prometheus-0              45m          998Mi
```

:::note WAL Replay Memory Budget

Prometheus requires up to ~800-1000 MiB during TSDB WAL replay on startup before settling lower. Setting `limits.memory: 1Gi` prevents `OOMKilled` loops during worker restarts while capping TSDB growth (`retention: 1d`, `retentionSize: 2GB`). See [Troubleshoot #11](../99-troubleshoot.md#11-prometheus-unbounded-memory-stalls-longhorn--hpa-metrics-failedgetresourcemetric).

:::

---

## 2. Inspect `ServiceMonitor` Targets & Ingress

Verify active `ServiceMonitor` resources across `monitoring` and `argocd` (reconciled by `infrastructure-manifests`):

Input:

```bash
kubectl get servicemonitor -A
```

Output:

```text
NAMESPACE    NAME                                             AGE
argocd       argocd-metrics                                   5h54m
argocd       argocd-repo-server-metrics                       5h54m
argocd       argocd-server-metrics                            5h54m
monitoring   kube-prometheus-stack-alertmanager               3d20h
monitoring   kube-prometheus-stack-apiserver                  3d20h
monitoring   kube-prometheus-stack-coredns                    3d20h
monitoring   kube-prometheus-stack-kube-controller-manager    3d20h
monitoring   kube-prometheus-stack-kube-etcd                  3d20h
monitoring   kube-prometheus-stack-kube-proxy                 3d20h
monitoring   kube-prometheus-stack-kube-scheduler             3d20h
monitoring   kube-prometheus-stack-kube-state-metrics         3d20h
monitoring   kube-prometheus-stack-kubelet                    3d20h
monitoring   kube-prometheus-stack-operator                   3d20h
monitoring   kube-prometheus-stack-prometheus                 3d20h
monitoring   kube-prometheus-stack-prometheus-node-exporter   3d20h
```

Verify the Prometheus Web UI Ingress route (`prometheus-k3s.devsecops.local`):

Input:

```bash
kubectl get ingress -n monitoring
```

Output:

```text
NAME                               CLASS     HOSTS                            ADDRESS         PORTS   AGE
kube-prometheus-stack-prometheus   traefik   prometheus-k3s.devsecops.local   10.200.50.220   80      3d20h
```
