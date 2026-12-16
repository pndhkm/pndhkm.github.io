---
sidebar_position: 4
---

# Longhorn & CSI Snapshotter

Install Longhorn distributed block storage (`v1.13.0`), validate `csi-snapshotter` and `VolumeSnapshotClass`, confirm only `longhorn` acts as the default `StorageClass`, and inspect volume, replica, and worker disk health.

---

## 1. Install Longhorn Storage (`deploy_longhorn.yml`)

Installs `open-iscsi` and `nfs-common` on `k3s_worker` nodes, deploys Longhorn (`longhorn-system`), and removes the default flag from K3s's built-in `local-path` StorageClass:

Input:

```bash
ansible-playbook -i iac/ansible/inventory/shared -i iac/ansible/inventory/nonprod iac/ansible/plays/deploy_longhorn.yml
```

Output:

```text
TASK [longhorn : Longhorn | Install/Upgrade Longhorn via Helm (tanpa --wait)] ***
changed: [k3s-master-01]

TASK [longhorn : Longhorn | Tampilkan output Helm install] *********************
ok: [k3s-master-01] => {
    "msg": [
        "Release \"longhorn\" does not exist. Installing it now.",
        "NAME: longhorn",
        "LAST DEPLOYED: Sat Dec 12 23:24:21 2026",
        "NAMESPACE: longhorn-system",
        "STATUS: deployed",
        "REVISION: 1"
    ]
}
```

---

## 2. Verify Longhorn & CSI Snapshotter Components

Check that all Longhorn DaemonSets and Deployments (`longhorn-manager`, `longhorn-csi-plugin`, `csi-attacher`, `csi-provisioner`, `csi-resizer`, `csi-snapshotter`) are ready:

Input:

```bash
kubectl get ds,deploy -n longhorn-system
```

Output:

```text
NAME                                      DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   AGE
daemonset.apps/engine-image-ei-2f3240cb   3         3         3       3            3           3d21h
daemonset.apps/engine-image-ei-4fd85ddc   3         3         3       3            3           5h47m
daemonset.apps/longhorn-csi-plugin        3         3         3       3            3           5h46m
daemonset.apps/longhorn-manager           3         3         3       3            3           3d21h

NAME                                       READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/csi-attacher               3/3     3            3           3d21h
deployment.apps/csi-provisioner            3/3     3            3           3d21h
deployment.apps/csi-resizer                3/3     3            3           3d21h
deployment.apps/csi-snapshotter            3/3     3            3           3d21h
deployment.apps/longhorn-driver-deployer   1/1     1            1           3d21h
deployment.apps/longhorn-global-manager    3/3     3            3           3d21h
deployment.apps/longhorn-ui                2/2     2            2           3d21h
```

Confirm the `csi-snapshotter` controller pod is running in `snapshot-controller`:

Input:

```bash
kubectl get pods -n snapshot-controller -o wide
```

Output:

```text
NAME                                                   READY   STATUS    RESTARTS       AGE     IP           NODE
csi-snapshotter-snapshot-controller-6dc4954964-474j7   1/1     Running   20 (20m ago)   3d21h   10.42.4.55   k3s-worker-02
```

Verify the `longhorn-snapshot-vsc` `VolumeSnapshotClass` deployed from `helm/infrastructure-manifests/common/longhorn-snapshotclass.yaml`:

Input:

```bash
kubectl get volumesnapshotclass
```

Output:

```text
NAME                    DRIVER               DELETIONPOLICY   AGE
longhorn-snapshot-vsc   driver.longhorn.io   Retain           5h54m
```

---

## 3. StorageClass, PVC & Volume Health

Verify only `longhorn` is marked `(default)` and Prometheus's 5Gi PVC is `Bound`:

Input:

```bash
kubectl get sc,pvc -A
```

Output:

```text
NAME                                             PROVISIONER             RECLAIMPOLICY   VOLUMEBINDINGMODE      ALLOWVOLUMEEXPANSION   AGE
storageclass.storage.k8s.io/local-path           rancher.io/local-path   Delete          WaitForFirstConsumer   false                  3d20h
storageclass.storage.k8s.io/longhorn (default)   driver.longhorn.io      Delete          Immediate              true                   3d19h
storageclass.storage.k8s.io/longhorn-static      driver.longhorn.io      Delete          Immediate              true                   3d19h

NAMESPACE    NAME                                                                                                                 STATUS   VOLUME                                     CAPACITY   STORAGECLASS
monitoring   persistentvolumeclaim/prometheus-kube-prometheus-stack-prometheus-db-prometheus-kube-prometheus-stack-prometheus-0   Bound    pvc-fb29a42e-6588-472a-b906-4208e0231173   5Gi        longhorn
```

Check declarative Longhorn settings managed by `helm/argocd/base/infrastructure/longhorn.yaml` (`10%` disk reserve so small lab root disks stay schedulable, `node-down-pod-deletion-policy` so dead-node PVCs detach automatically):

Input:

```bash
kubectl get setting.longhorn.io -n longhorn-system storage-minimal-available-percentage node-down-pod-deletion-policy replica-replenishment-wait-interval
```

Output:

```text
NAME                                   VALUE                                        APPLIED   AGE
storage-minimal-available-percentage   10                                           true      3d21h
node-down-pod-deletion-policy          delete-both-statefulset-and-deployment-pod   true      3d21h
replica-replenishment-wait-interval    600                                          true      3d21h
```

Check Longhorn volume state and robustness:

Input:

```bash
kubectl get volumes.longhorn.io -n longhorn-system
```

Output:

```text
NAME                                       DATA ENGINE   STATE      ROBUSTNESS   SCHEDULED   SIZE         NODE            AGE
pvc-fb29a42e-6588-472a-b906-4208e0231173   v1            attached   healthy                  5368709120   k3s-worker-03   3d20h
```

Check per-worker replica state (`running` vs `stopped`):

Input:

```bash
kubectl get replicas.longhorn.io -n longhorn-system -o jsonpath='{range .items[*]}{.metadata.name} {.spec.nodeID} desire={.spec.desireState} state={.status.currentState}{"\n"}{end}'
```

Output:

```text
pvc-fb29a42e-6588-472a-b906-4208e0231173-r-2a7bbbb8 k3s-worker-02 desire=running state=running
pvc-fb29a42e-6588-472a-b906-4208e0231173-r-6dcd49db k3s-worker-01 desire=stopped state=stopped
pvc-fb29a42e-6588-472a-b906-4208e0231173-r-b37997e2 k3s-worker-03 desire=running state=running
```

If a volume reports `degraded` with one replica `stopped`, check worker disk scheduling conditions (`storage-minimal-available-percentage` triggers `DiskPressure` if free space drops below `10%`):

Input:

```bash
kubectl get nodes.longhorn.io -n longhorn-system -o jsonpath='{range .items[*]}{.metadata.name}: {.status.diskStatus.*.conditions[?(@.type=="Schedulable")].status} ({.status.diskStatus.*.conditions[?(@.type=="Schedulable")].reason}){"\n"}{end}'
```

Output:

```text
k3s-worker-01: False (DiskPressure)
k3s-worker-02: False (DiskPressure)
k3s-worker-03: True ()
```

:::note Troubleshooting Dual `(default)` or `degraded` Volumes

If `local-path` and `longhorn` both show `(default)` or a Longhorn volume stays `degraded` due to disk thresholds, see [Troubleshoot #10](../99-troubleshoot.md#10-dual-default-storageclass-and-longhorn-volume-degraded).

:::
