---
sidebar_position: 1
---

import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# Topology & Stack

End-to-end DevSecOps GitOps platform across 8 Ubuntu 24.04 nodes, Ansible IaC, Infisical (secret SSOT), Harbor, GitLab Runner, K3s HA, ArgoCD, and Longhorn.

:::info Environment Agnostic

All infrastructure playbooks (`iac/ansible`) operate purely over SSH against 8 Ubuntu 24.04 nodes. Multipass is used in this guide only as a lightweight local VM driver (`multipass/scripts/up.sh`); the same topology works on bare-metal on-prem servers, Proxmox, VMware vSphere, VirtualBox, KVM, or cloud VMs.

:::

## Topology

<ThemedImage
  alt="DevSecOps platform topology across Infisical, GitLab, Harbor, GitLab Runner, and K3s HA"
  sources={{
    light: useBaseUrl('/img/labs/devsecops/topology-flow-light.svg'),
    dark: useBaseUrl('/img/labs/devsecops/topology-flow-dark.svg'),
  }}
/>

---

## Node Inventory (SSH Targets)

| Host | Role | Spec | IP |
| --- | --- | --- | --- |
| `k3s-master-01` | etcd + control plane | 2 vCPU, 2G RAM, 15G disk | `10.200.50.111` |
| `k3s-master-02` | etcd + control plane | 2 vCPU, 2G RAM, 12G disk | `10.200.50.25` |
| `k3s-master-03` | etcd + control plane | 2 vCPU, 2G RAM, 12G disk | `10.200.50.168` |
| `k3s-worker-01` | worker + ArgoCD + Traefik | 3 vCPU, 3G RAM, 15G disk | `10.200.50.133` |
| `k3s-worker-02` | worker + Longhorn + MetalLB | 2 vCPU, 2G RAM, 15G disk | `10.200.50.198` |
| `k3s-worker-03` | worker + Prometheus + Longhorn | 3 vCPU, 3G RAM, 15G disk | `10.200.50.103` |
| `harbor-01` | container registry + Trivy | 2 vCPU, 3G RAM, 25G disk | `10.200.50.105` |
| `runner-01` | GitLab CI runner | 2 vCPU, 2G RAM, 20G disk | `10.200.50.241` |
