---
sidebar_position: 1
---

# Topology & Stack

End-to-end DevSecOps GitOps platform across **8 Ubuntu 24.04 nodes**, **Ansible IaC**, **Infisical** (secret SSOT), **Harbor**, **GitLab Runner**, **K3s HA**, **ArgoCD**, and **Longhorn**.

:::info Environment Agnostic

All infrastructure playbooks (`iac/ansible`) operate purely over SSH against **8 Ubuntu 24.04 nodes**. Multipass is used in this guide only as a lightweight local VM driver (`multipass/scripts/up.sh`); the same topology works on **bare-metal on-prem servers, Proxmox, VMware vSphere, VirtualBox, KVM, or cloud VMs**.

:::

## Topology

```mermaid
flowchart TB
    subgraph L1 ["1. Secret SSOT & Git"]
        direction LR
        INF["Infisical (Existing)<br />env: iac, helm"]
        GL["GitLab Group<br />ci-templates, helm, iac"]
    end

    subgraph L2 ["2. Platform Nodes"]
        direction LR
        HAR["harbor-01 (10.200.50.105)<br />Harbor v2.16.0 + Trivy + Nginx TLS"]
        RUN["runner-01 (10.200.50.241)<br />GitLab Runner (Docker)"]
    end

    subgraph L3 ["3. K3s HA Cluster (v1.36.4+k3s1)"]
        direction LR
        M["3x Masters<br />10.200.50.111, .25, .168"]
        W["3x Workers<br />10.200.50.133, .198, .103"]
    end

    L1 --> L2 --> L3
```

---

## Node Inventory (SSH Targets)

| Host | Role | Spec | IP |
| --- | --- | --- | --- |
| `k3s-master-01` | etcd + control plane | 2 vCPU, 2G RAM, 15G disk | `10.200.50.111` |
| `k3s-master-02` | etcd + control plane | 2 vCPU, 1.5G RAM, 12G disk | `10.200.50.25` |
| `k3s-master-03` | etcd + control plane | 2 vCPU, 1.5G RAM, 12G disk | `10.200.50.168` |
| `k3s-worker-01` | worker + Longhorn + MetalLB | 2 vCPU, 2G RAM, 15G disk | `10.200.50.133` |
| `k3s-worker-02` | worker + Longhorn + MetalLB | 2 vCPU, 2G RAM, 15G disk | `10.200.50.198` |
| `k3s-worker-03` | worker + Longhorn + MetalLB | 2 vCPU, 2G RAM, 15G disk | `10.200.50.103` |
| `harbor-01` | container registry + Trivy | 2 vCPU, 3G RAM, 25G disk | `10.200.50.105` |
| `runner-01` | GitLab CI runner | 2 vCPU, 2G RAM, 20G disk | `10.200.50.241` |
