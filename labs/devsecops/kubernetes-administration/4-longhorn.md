---
sidebar_position: 4
---

import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';


# Longhorn & CSI Snapshotter

Install Longhorn distributed block storage (`v1.13.0` initially, upgraded to `v1.13.1` via ArgoCD), validate `csi-snapshotter` and `VolumeSnapshotClass`, confirm only `longhorn` acts as the default `StorageClass`, and inspect volume, replica, and worker disk health.

Ansible (`iac/ansible/plays/deploy_longhorn.yml`) installs `open-iscsi` and `nfs-common` on workers and bootstraps the Helm release, while ArgoCD (`helm/argocd/base/infrastructure/longhorn.yaml`, `csi-snapshotter.yaml`) and `helm/infrastructure-manifests/common/longhorn-snapshotclass.yaml` reconcile declarative settings and snapshot resources continuously.

<ThemedImage
  alt="Longhorn Distributed Storage and CSI Snapshotter Flow"
  sources={{
    light: useBaseUrl('/img/labs/devsecops/longhorn-csi-flow-light.svg'),
    dark: useBaseUrl('/img/labs/devsecops/longhorn-csi-flow-dark.svg'),
  }}
/>

---

## 1. Install Longhorn Storage (`deploy_longhorn.yml`)

Installs `open-iscsi` and `nfs-common` on `k3s_worker` nodes, deploys Longhorn (`longhorn-system`), and removes the default flag from K3s's built-in `local-path` StorageClass (paired with `local-storage` under `k3s_server.disable` in `iac/ansible/inventory/*/group_vars/k3s_cluster.yml` so cluster restarts do not restore `local-path` as default):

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
NAME                                      DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR   AGE
daemonset.apps/engine-image-ei-2f3240cb   3         3         3       3            3           <none>          7d14h
daemonset.apps/engine-image-ei-4fd85ddc   3         3         3       3            3           <none>          3d22h
daemonset.apps/longhorn-csi-plugin        3         3         3       3            3           <none>          3d22h
daemonset.apps/longhorn-manager           3         3         3       3            3           <none>          7d14h

NAME                                       READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/csi-attacher               3/3     3            3           7d14h
deployment.apps/csi-provisioner            3/3     3            3           7d14h
deployment.apps/csi-resizer                3/3     3            3           7d14h
deployment.apps/csi-snapshotter            3/3     3            3           7d14h
deployment.apps/longhorn-driver-deployer   1/1     1            1           7d14h
deployment.apps/longhorn-global-manager    3/3     3            3           7d14h
deployment.apps/longhorn-ui                2/2     2            2           7d14h
```

Confirm the `csi-snapshotter` controller pod is running in `snapshot-controller`:

Input:

```bash
kubectl get pods -n snapshot-controller -o wide
```

Output:

```text
NAME                                                   READY   STATUS    RESTARTS       AGE     IP           NODE            NOMINATED NODE   READINESS GATES
csi-snapshotter-snapshot-controller-6dc4954964-474j7   1/1     Running   26 (45m ago)   7d13h   10.42.4.75   k3s-worker-02   <none>           <none>
```

Verify the `longhorn-snapshot-vsc` `VolumeSnapshotClass` deployed from `helm/infrastructure-manifests/common/longhorn-snapshotclass.yaml`:

Input:

```bash
kubectl get volumesnapshotclass
```

Output:

```text
NAME                    DRIVER               DELETIONPOLICY   AGE
longhorn-snapshot-vsc   driver.longhorn.io   Retain           3d22h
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
storageclass.storage.k8s.io/local-path           rancher.io/local-path   Delete          WaitForFirstConsumer   false                  7d14h
storageclass.storage.k8s.io/longhorn (default)   driver.longhorn.io      Delete          Immediate              true                   7d13h
storageclass.storage.k8s.io/longhorn-static      driver.longhorn.io      Delete          Immediate              true                   7d14h

NAMESPACE    NAME                                                                                                                 STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
monitoring   persistentvolumeclaim/prometheus-kube-prometheus-stack-prometheus-db-prometheus-kube-prometheus-stack-prometheus-0   Bound    pvc-fb29a42e-6588-472a-b906-4208e0231173   5Gi        RWO            longhorn       <unset>                 7d13h
```

Check declarative Longhorn settings managed by `helm/argocd/base/infrastructure/longhorn.yaml` (`10%` minimal available threshold, `200%` over-provisioning ratio for thin replicas, and `delete-both-statefulset-and-deployment-pod` so dead-node PVCs detach automatically):

Input:

```bash
kubectl get setting.longhorn.io -n longhorn-system default-replica-count storage-minimal-available-percentage storage-over-provisioning-percentage node-down-pod-deletion-policy
```

Output:

```text
NAME                                   VALUE                                        APPLIED   AGE
default-replica-count                  {"v1":"3","v2":"3"}                          true      7d14h
storage-minimal-available-percentage   10                                           true      7d14h
storage-over-provisioning-percentage   200                                          true      7d14h
node-down-pod-deletion-policy          delete-both-statefulset-and-deployment-pod   true      7d14h
```

Check Longhorn worker disk scheduling status across all 3 worker nodes:

Input:

```bash
kubectl get nodes.longhorn.io -n longhorn-system -o jsonpath='{range .items[*]}{.metadata.name}: {.status.diskStatus.*.conditions[?(@.type=="Schedulable")].status} ({.status.diskStatus.*.conditions[?(@.type=="Schedulable")].reason}){"\n"}{end}'
```

Output:

```text
k3s-worker-01: True ()
k3s-worker-02: True ()
k3s-worker-03: True ()
```

Check Longhorn volume attachment and robustness:

Input:

```bash
kubectl get volumes.longhorn.io -n longhorn-system
```

Output:

```text
NAME                                       DATA ENGINE   STATE      ROBUSTNESS   SCHEDULED   SIZE         NODE            AGE
pvc-fb29a42e-6588-472a-b906-4208e0231173   v1            attached   degraded                 5368709120   k3s-worker-03   7d13h
```

Check active replica state per worker:

Input:

```bash
kubectl get replicas.longhorn.io -n longhorn-system -o jsonpath='{range .items[*]}{.metadata.name} {.spec.nodeID} desire={.spec.desireState} state={.status.currentState}{"\n"}{end}'
```

Output:

```text
pvc-fb29a42e-6588-472a-b906-4208e0231173-r-b37997e2 k3s-worker-03 desire=running state=running
```

:::note Why `pvc-fb29a42e-...` runs with `1/3` replica (`degraded`) on 15G lab VMs

Longhorn enforces `(StorageAvailable - ActualSize) > StorageMaximum * storageMinimalAvailablePercentage / 100` before scheduling a replica rebuild. Once Prometheus TSDB reaches `2.29 GB` (`2,287,828,992` bytes) actual size on `14.48 GB` (`15G`) shared root disks (`2.62 GB` free on `k3s-worker-01` and `2.83 GB` free on `k3s-worker-02`), replicating `2.29 GB` onto those workers would leave less than the `1.45 GB` (`10%`) minimum buffer and trigger kubelet `DiskPressure`. On bare-metal/VM hosts with dedicated data disks (`/var/lib/longhorn` >= `20G`) or `>= 3.8 GB` free per worker, Longhorn schedules all `3/3` replicas and reports `ROBUSTNESS: healthy`. See [Troubleshoot #10](../99-troubleshoot.md#10-dual-default-storageclass-and-longhorn-volume-degraded).

:::
