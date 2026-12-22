#!/usr/bin/env python3
"""Kubernetes, ArgoCD, MetalLB & Longhorn nested-box diagrams (verified real-world flows)."""
from svg_engine import Canvas


def render_k8s_architecture(theme):
    c = Canvas(
        1480, 680,
        "Kubernetes Architecture · Control Plane & Worker Nodes",
        "All Control Flows Through kube-apiserver -> kubelet Drives CRI (Pods) & kube-proxy Programs Network Rules",
        "kubernetes", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["blue"], "kubernetes",
            "1. Control Plane (Cluster Brain)", "All Communication Flows Through kube-apiserver")

    c.container(58, 144, 270, 144, th["slate"], "user", "kubectl / Clients", "Cluster Entry Point")
    c.boxgrid(72, 198, 242, 76, th["slate"], 2, [
        "CLI / Dashboards", "REST Requests",
        "AuthN & AuthZ", "Manifest Apply",
    ], gap=6)

    c.container(376, 144, 320, 144, th["blue"], "server", "kube-apiserver", "Cluster Front Door")
    c.boxgrid(390, 198, 292, 76, th["blue"], 2, [
        "Validates Requests", "Watches & Events",
        "Only etcd Client", "State Gateway",
    ], gap=6)

    c.container(744, 144, 310, 144, th["amber"], "database", "etcd", "Distributed KV Store")
    c.boxgrid(758, 198, 282, 76, th["amber"], 2, [
        "Cluster SSOT", "Pods & Services",
        "Config & Secrets", "Strong Consistency",
    ], gap=6)

    c.container(1102, 144, 320, 144, th["teal"], "layers", "Scheduler & Controllers", "Placement & Reconciliation")
    c.boxgrid(1116, 198, 292, 76, th["teal"], 2, [
        ("kube-scheduler", "Assigns Pods"),
        ("Controller Mgr", "Matches Desired"),
    ], gap=6)

    c.panel(36, 386, 1408, 224, th["panel_green"], th["orange"], "layers",
            "2. Worker Nodes (Cluster Muscles)", "Worker Runtime & Rules", tx=240)

    c.container(58, 444, 410, 144, th["orange"], "activity", "kubelet", "Node Pod Agent")
    c.boxgrid(72, 498, 382, 76, th["orange"], 2, [
        "Watches API Server", "Manages Pod Spec",
        "Health Probes", "Reports Node Status",
    ], gap=6)

    c.container(535, 444, 410, 144, th["green"], "docker", "Container Runtime & Pods", "containerd / CRI-O")
    c.boxgrid(549, 498, 382, 76, th["green"], 2, [
        "Pulls OCI Images", "Runs Containers",
        "Pod Isolation", "App Workloads",
    ], gap=6)

    c.container(1012, 444, 410, 144, th["teal"], "refresh-cw", "kube-proxy", "Node Network Rules")
    c.boxgrid(1026, 498, 382, 76, th["teal"], 2, [
        "Watches Services", "EndpointSlices Sync",
        "iptables / IPVS", "ClusterIP Routing",
    ], gap=6)

    # Authentic Kubernetes control & CRI paths (kubelet -> CRI, kube-proxy <- API Server)
    c.edge("M328,216 H370", th["blue"], "HTTPS", 352, 204)
    c.edge("M696,216 H738", th["amber"], "persist", 720, 204)
    c.edge("M1102,184 H1066 V122 H536 V138", th["teal"], "watch & bind", 801, 114)
    c.edge("M460,288 V344 H263 V438", th["orange"], "pod spec (watch)", 361, 336)
    c.edge("M536,288 V360 H1217 V438", th["teal"], "service / endpoints (watch)", 876, 352)
    c.edge("M468,516 H529", th["green"], "CRI", 501, 504)
    c.edge("M1012,516 H951", th["teal"], "VIP rules", 981, 504)

    c.legend(646, [
        (th["blue"], "Control Plane & API Server"),
        (th["amber"], "etcd State Store"),
        (th["orange"], "kubelet -> Container Runtime (CRI)"),
        (th["teal"], "kube-proxy Service / EndpointSlices"),
    ])
    return c.build()


def render_study_case_topology(theme):
    c = Canvas(
        1480, 680,
        "Kubernetes Study Case · Bare-Metal Cluster Topology",
        "kubectl (Workstation) -> Control Plane Node (etcd + API) -> Worker Nodes (containerd + Pods)",
        "kubernetes", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["blue"], "kubernetes",
            "1. Control Plane & Workstation", "Single Source of Cluster State")

    c.container(58, 144, 340, 144, th["slate"], "user", "Workstation (kubectl)", "Cluster Administration")
    c.boxgrid(72, 198, 312, 76, th["slate"], 2, [
        "kubeconfig", "kubectl apply",
        "kubectl logs", "Cluster Ops",
    ], gap=6)

    c.container(460, 144, 962, 144, th["blue"], "server", "Control Plane Node", "Kubernetes Control Plane Stack")
    c.boxgrid(474, 198, 934, 76, th["blue"], 4, [
        ("API Server", "Cluster Front Door"),
        ("Scheduler", "Pod Placement"),
        ("Controller Mgr", "Reconciliation"),
        ("etcd", "Cluster State DB"),
    ], gap=8)

    c.panel(36, 386, 1408, 224, th["panel_green"], th["orange"], "layers",
            "2. Worker Nodes", "Runs Stateful & Stateless Application Pods")

    c.container(58, 444, 650, 144, th["orange"], "layers", "Worker Node 1", "App & Cache Workloads")
    c.boxgrid(72, 498, 622, 76, th["orange"], 3, [
        ("kubelet", "Node Agent"),
        ("containerd", "OCI Runtime"),
        ("Pods", "Laravel + Redis"),
    ], gap=8)

    c.container(772, 444, 650, 144, th["green"], "layers", "Worker Node 2", "App & Database Workloads")
    c.boxgrid(786, 498, 622, 76, th["green"], 3, [
        ("kubelet", "Node Agent"),
        ("containerd", "OCI Runtime"),
        ("Pods", "Laravel + MariaDB"),
    ], gap=8)

    c.edge("M398,216 H454", th["blue"], "API", 426, 204)
    c.edge("M740,288 V344 H383 V438", th["orange"], "schedule & sync", 561, 336)
    c.edge("M1080,288 V438", th["green"], "schedule & sync", 1088, 344, anchor="start")

    c.legend(646, [
        (th["blue"], "Control Plane & kubectl"),
        (th["orange"], "Worker Node 1 (Laravel + Redis)"),
        (th["green"], "Worker Node 2 (Laravel + MariaDB)"),
    ])
    return c.build()


def render_study_case_stack(theme):
    c = Canvas(
        1480, 740,
        "Kubernetes Study Case · Target Production Stack",
        "Internet -> MetalLB VIP -> Ingress NGINX -> Laravel PHP-FPM -> Redis (Cache) & MariaDB (SQL + PV)",
        "kubernetes", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 250, th["panel_blue"], th["blue"], "refresh-cw",
            "1. North-South Traffic & Application Tier", "Ingress Front -> Laravel App -> Cache & Database")

    c.container(58, 144, 260, 170, th["blue"], "refresh-cw", "MetalLB + Ingress", "Bare-Metal LB & L7")
    c.boxgrid(72, 198, 232, 102, th["blue"], 1, [
        ("Internet -> MetalLB VIP", "L2 External ARP"),
        ("Ingress NGINX", "L7 Host Routing"),
    ], gap=6)

    c.container(366, 144, 340, 170, th["orange"], "activity", "Laravel App (PHP-FPM)", "Stateless Web Tier")
    c.boxgrid(380, 198, 312, 102, th["orange"], 2, [
        "Web Requests", "Queue Workers",
        "ConfigMap", "K8s Secrets",
    ], gap=6)

    # Put MariaDB + Storage next to Laravel (direct SQL), and Redis in Tier 2 or right-branch from Laravel!
    c.container(754, 144, 310, 170, th["green"], "database", "MariaDB (SQL)", "StatefulSet Database")
    c.boxgrid(768, 198, 282, 102, th["green"], 2, [
        "Primary DB", "InnoDB Data",
        "ClusterIP Svc", "App Schema",
    ], gap=6)

    c.container(1112, 144, 310, 170, th["teal"], "archive", "Persistent Volume", "hostPath / NFS Storage")
    c.boxgrid(1126, 198, 282, 102, th["teal"], 2, [
        "PVC Claim", "StorageClass",
        "DB Durability", "Pod Reschedule",
    ], gap=6)

    c.panel(36, 408, 1408, 256, th["panel_purple"], th["purple"], "gitlab",
            "2. Cache, GitOps & Telemetry", "Redis · ArgoCD · Prometheus", tx=250)

    c.container(58, 468, 340, 172, th["rose"], "layers", "Redis Cache & Session", "In-Memory Store")
    c.boxgrid(72, 522, 312, 102, th["rose"], 2, [
        "Session Store", "App Cache",
        "Queue Broker", "ClusterIP Svc",
    ], gap=6)

    c.container(446, 468, 470, 172, th["purple"], "gitlab", "GitOps Delivery (ArgoCD)", "Single Source of Truth")
    c.boxgrid(460, 522, 442, 102, th["purple"], 3, [
        ("Git Repo", "Manifests SSOT"),
        ("ArgoCD", "Sync & Drift"),
        ("Auto-Apply", "Updates App"),
    ], gap=8)

    c.container(964, 468, 458, 172, th["amber"], "prometheus", "Monitoring Stack", "Metrics & Dashboards")
    c.boxgrid(978, 522, 430, 102, th["amber"], 3, [
        ("Prometheus", "Scrapes Targets"),
        ("ServiceMonitor", "Laravel & DB"),
        ("Grafana", "Dashboards"),
    ], gap=8)

    # Authentic connections: Ingress -> Laravel -> MariaDB -> PV, Laravel -> Redis, ArgoCD -> Laravel, Prom -> Laravel & MariaDB
    c.edge("M318,229 H360", th["blue"], "L7", 342, 217)
    c.edge("M706,229 H748", th["green"], "SQL", 730, 217)
    c.edge("M1064,229 H1106", th["teal"], "PVC", 1088, 217)
    c.edge("M430,314 V372 H228 V462", th["rose"], "cache / session", 329, 364)
    c.edge("M600,468 V320", th["purple"], "ArgoCD apply", 608, 376, anchor="start")
    c.edge("M1193,468 V366 H909 V320", th["amber"], "scrape metrics", 1051, 358)

    c.legend(704, [
        (th["blue"], "MetalLB & Ingress Routing"),
        (th["green"], "Laravel -> MariaDB -> Persistent Volume"),
        (th["rose"], "Laravel -> Redis Cache & Session"),
        (th["purple"], "GitOps (ArgoCD) & Prometheus Monitoring"),
    ])
    return c.build()


def render_argocd_gitops_flow(theme):
    c = Canvas(
        1480, 680,
        "GitOps with ArgoCD · CI/CD & Continuous Reconciliation",
        "Developer Push -> CI Pipeline (Build & Update Tag) -> Git Manifests -> ArgoCD Sync -> Kubernetes",
        "gitlab", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["teal"], "git",
            "1. Developer & CI Pipeline", "Builds Image, Pushes Registry & Updates Git Manifests")

    c.container(58, 144, 300, 144, th["slate"], "user", "1. Developer", "Code & PR Workflow")
    c.boxgrid(72, 198, 272, 76, th["slate"], 2, [
        "Code Change", "Pull Request",
        "Merge to main", "Git Audit Trail",
    ], gap=6)

    c.container(416, 144, 300, 144, th["teal"], "docker", "2. CI Pipeline", "Build & Push Artifact")
    c.boxgrid(430, 198, 272, 76, th["teal"], 2, [
        "Docker Build", "Push Registry",
        "Immutable Tag", "Automated Test",
    ], gap=6)

    c.container(774, 144, 300, 144, th["green"], "tag", "3. Update Manifests", "Git Tag Write-Back")
    c.boxgrid(788, 198, 272, 76, th["green"], 2, [
        "kustomization.yaml", "Update newTag",
        "Commit & Push", "Zero kubectl",
    ], gap=6)

    c.container(1132, 144, 290, 144, th["purple"], "git", "4. Git Manifest Repo", "Cluster SSOT")
    c.boxgrid(1146, 198, 262, 76, th["purple"], 2, [
        "base/ Manifests", "overlays/ Env",
        "Version History", "git revert Ready",
    ], gap=6)

    c.panel(36, 386, 1408, 224, th["panel_purple"], th["purple"], "refresh-cw",
            "2. GitOps Reconciliation (ArgoCD)", "Polls Git, Detects Drift & Syncs Kubernetes", tx=210)

    c.container(58, 444, 410, 144, th["purple"], "refresh-cw", "5. ArgoCD Controller", "Git Poll & Drift Check")
    c.boxgrid(72, 498, 382, 76, th["purple"], 2, [
        "Detects Git Change", "Compares Live State",
        "Drift Detection", "Sync History",
    ], gap=6)

    c.container(535, 444, 410, 144, th["blue"], "kubernetes", "6. Kubernetes Cluster", "Rolling Update Apply")
    c.boxgrid(549, 498, 382, 76, th["blue"], 2, [
        "Applies Deployment", "Pulls New Image",
        "Rolling Update", "Zero Downtime",
    ], gap=6)

    c.container(1012, 444, 410, 144, th["amber"], "bell", "7. Status & Rollback", "Observability & Recovery")
    c.boxgrid(1026, 498, 382, 76, th["amber"], 2, [
        "Synced & Healthy", "Notify Team",
        "UI History Tab", "1-Click Rollback",
    ], gap=6)

    c.edge("M358,216 H410", th["teal"], "CI", 387, 204)
    c.edge("M716,216 H768", th["green"], "tag", 745, 204)
    c.edge("M1074,216 H1126", th["purple"], "push", 1103, 204)
    c.edge("M1277,288 V344 H263 V438", th["purple"], "poll & detect change", 770, 336)
    c.edge("M468,516 H529", th["blue"], "sync", 501, 504)
    c.edge("M945,516 H1006", th["amber"], "status", 978, 504)

    c.legend(646, [
        (th["teal"], "CI Build & Push"),
        (th["green"], "Git Manifest Update"),
        (th["purple"], "ArgoCD Poll & Sync"),
        (th["blue"], "Kubernetes Rolling Update"),
    ])
    return c.build()


def render_argocd_app_of_apps(theme):
    c = Canvas(
        1480, 690,
        "ArgoCD App-of-Apps & Image Updater Architecture",
        "GitOps Repo (infrastructure-root & apps-root) + Harbor Registry -> ArgoCD -> K3s Cluster Namespaces",
        "kubernetes", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_purple"], th["purple"], "git",
            "1. GitOps SSOT & Image Sources", "Helm Charts & Harbor Container Registry")

    c.container(58, 144, 410, 144, th["purple"], "git", "helm GitOps Repo", "Root Applications")
    c.boxgrid(72, 198, 382, 76, th["purple"], 2, [
        "infrastructure-root", "apps-root",
        "Cluster Patches", ".argocd-source",
    ], gap=6)

    c.container(535, 144, 410, 144, th["green"], "harbor", "Harbor Registry", "App Container Images")
    c.boxgrid(549, 198, 382, 76, th["green"], 2, [
        "demo-backend", "demo-frontend",
        "Tag :v*-dev", "Tag :v*-rc",
    ], gap=6)

    c.container(1012, 144, 410, 144, th["orange"], "refresh-cw", "ArgoCD Image Updater", "Automated Tag Watcher")
    c.boxgrid(1026, 198, 382, 76, th["orange"], 2, [
        "Watches Harbor", "Latest Strategy",
        "Write-Back Git", "Updates Chart Tag",
    ], gap=6)

    c.panel(36, 386, 1408, 238, th["panel_blue"], th["blue"], "kubernetes",
            "2. ArgoCD Reconciler & K3s Namespaces", "Traefik Ingress UI + Declarative Cluster State", tx=255)

    c.container(58, 444, 410, 144, th["blue"], "refresh-cw", "ArgoCD Server & Controller", "ns: argocd")
    c.boxgrid(72, 498, 382, 76, th["blue"], 2, [
        "App-of-Apps Sync", "Auto-Sync & Prune",
        "Self-Heal", "Traefik Web UI",
    ], gap=6)

    c.container(535, 444, 410, 144, th["teal"], "layers", "Infrastructure Namespaces", "Managed by infrastructure-root")
    c.boxgrid(549, 498, 382, 76, th["teal"], 2, [
        "metallb-system", "longhorn-system",
        "infisical", "monitoring",
    ], gap=6)

    c.container(1012, 444, 410, 144, th["orange"], "activity", "Application Namespaces", "Managed by apps-root")
    c.boxgrid(1026, 498, 382, 76, th["orange"], 2, [
        "demo-app-dev", "demo-app-staging",
        "demo-app-prod", "Infisical Secrets",
    ], gap=6)

    c.edge("M945,216 H1006", th["green"], "poll", 978, 204)
    c.edge("M1217,288 V334 H340 V294", th["orange"], "write-back tag", 778, 326)
    c.edge("M263,288 V438", th["purple"], "reconcile", 271, 356, anchor="start")
    c.edge("M468,516 H529", th["teal"], "infra", 501, 504)
    c.edge("M263,588 V610 H1217 V594", th["orange"], "apps sync", 740, 604)

    c.legend(654, [
        (th["purple"], "GitOps Root App Sync"),
        (th["orange"], "Image Updater Write-Back & App Rollout"),
        (th["teal"], "Cluster Infrastructure Namespaces"),
    ])
    return c.build()


def render_metallb_flow(theme):
    c = Canvas(
        1480, 680,
        "MetalLB L2 & Traefik Ingress Flow",
        "IPAddressPool & L2Adv -> MetalLB Speaker Announces ARP VIP -> Clients Reach Traefik -> Services -> Pods",
        "refresh-cw", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["blue"], "refresh-cw",
            "1. L2 VIP Allocation & ARP Advertisement", "MetalLB Assigns External VIP (Control/L2 Plane, Not Proxy)")

    c.container(58, 144, 410, 144, th["purple"], "git", "IPAddressPool & L2Adv", "Reconciled by ArgoCD")
    c.boxgrid(72, 198, 382, 76, th["purple"], 2, [
        "default-pool", "Auto-Assign VIP",
        "L2Advertisement", "metallb-config",
    ], gap=6)

    c.container(535, 144, 410, 144, th["blue"], "refresh-cw", "MetalLB Controller & Speaker", "ns: metallb-system")
    c.boxgrid(549, 198, 382, 76, th["blue"], 2, [
        "Controller (1x)", "Speaker (All Nodes)",
        "Assigns LB IP", "Answers ARP L2",
    ], gap=6)

    c.container(1012, 144, 410, 144, th["slate"], "user", "Clients / Workstations", "External Traffic Entry")
    c.boxgrid(1026, 198, 382, 76, th["slate"], 2, [
        "Browser Requests", "REST API Calls",
        "Hostname Routing", "Targets L2 VIP",
    ], gap=6)

    c.panel(36, 386, 1408, 224, th["panel_green"], th["teal"], "layers",
            "2. Traefik Ingress & Target Services", "Traefik Owns External VIP & Routes L7 HTTP/HTTPS", tx=260)

    c.container(58, 444, 410, 144, th["teal"], "layers", "Traefik LoadBalancer", "ns: kube-system")
    c.boxgrid(72, 498, 382, 76, th["teal"], 2, [
        "Owns External VIP", "Ingress Controller",
        "Host & Path Rules", "TLS Termination",
    ], gap=6)

    c.container(535, 444, 410, 144, th["green"], "server", "Endpoints / Services", "K8s Service Discovery")
    c.boxgrid(549, 498, 382, 76, th["green"], 2, [
        "argocd-server", "prometheus-k3s",
        "demo-frontend", "demo-backend",
    ], gap=6)

    c.container(1012, 444, 410, 144, th["orange"], "activity", "Worker Application Pods", "Scheduled on K3s Workers")
    c.boxgrid(1026, 498, 382, 76, th["orange"], 2, [
        "ArgoCD Web UI", "Prometheus UI",
        "App Frontend", "App Backend",
    ], gap=6)

    # Authentic L2 flow: IPPool -> MetalLB -> binds VIP on Traefik; Clients -> Traefik directly via VIP!
    c.edge("M468,216 H529", th["purple"], "pool", 501, 204)
    c.edge("M740,288 V344 H263 V438", th["blue"], "announces L2 ARP VIP", 501, 336)
    c.edge("M1217,288 V364 H325 V438", th["slate"], "VIP HTTP/HTTPS", 771, 357)
    c.edge("M468,516 H529", th["teal"], "L7 route", 501, 504)
    c.edge("M945,516 H1006", th["orange"], "pods", 978, 504)

    c.legend(646, [
        (th["purple"], "GitOps IPAddressPool & L2Advertisement"),
        (th["blue"], "MetalLB L2 ARP VIP Advertisement"),
        (th["slate"], "Direct Client Traffic to Traefik VIP"),
        (th["teal"], "Traefik L7 Routing -> Endpoints -> Pods"),
    ])
    return c.build()


def render_longhorn_flow(theme):
    c = Canvas(
        1480, 680,
        "Longhorn Distributed Storage & CSI Snapshotter Flow",
        "Ansible Bootstrap & ArgoCD Config -> StorageClass & PVC -> CSI Controllers -> Worker Daemons -> 3x Replicas",
        "database", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["teal"], "shield-check",
            "1. StorageClass, GitOps & Ansible Bootstrap", "Declarative Config + Worker Node Prerequisites")

    c.container(58, 144, 410, 144, th["green"], "layers", "StorageClass & PVC", "Default Cluster Storage")
    c.boxgrid(72, 198, 382, 76, th["green"], 2, [
        "longhorn (Default)", "RWO / RWX Modes",
        "StatefulSet PVCs", "Dynamic Provision",
    ], gap=6)

    c.container(535, 144, 410, 144, th["purple"], "git", "ArgoCD & Snapshotter", "Declarative Reconciliation")
    c.boxgrid(549, 198, 382, 76, th["purple"], 2, [
        "longhorn App", "csi-snapshotter",
        "VolumeSnapshotClass", "Auto-Sync Config",
    ], gap=6)

    c.container(1012, 144, 410, 144, th["teal"], "shield-check", "Ansible (deploy_longhorn)", "Bootstrap & Worker Prereqs")
    c.boxgrid(1026, 198, 382, 76, th["teal"], 2, [
        "open-iscsi", "nfs-common",
        "Helm Bootstrap", "Unset local-path",
    ], gap=6)

    c.panel(36, 386, 1408, 224, th["panel_green"], th["green"], "database",
            "2. CSI Control & Volumes (longhorn-system)", "Attach, Mount & Cross-Node Replication", tx=255)

    c.container(58, 444, 410, 144, th["blue"], "refresh-cw", "CSI Controllers", "Volume Lifecycle")
    c.boxgrid(72, 498, 382, 76, th["blue"], 2, [
        "csi-provisioner", "csi-attacher",
        "csi-resizer", "csi-snapshotter",
    ], gap=6)

    c.container(535, 444, 410, 144, th["orange"], "server", "Worker Node Daemons", "Engine & Block Attach")
    c.boxgrid(549, 498, 382, 76, th["orange"], 2, [
        "longhorn-manager", "longhorn-csi-plugin",
        "engine-image", "iSCSI Block Mount",
    ], gap=6)

    c.container(1012, 444, 410, 144, th["green"], "database", "3x Replicated Volumes", "Cross-Worker Resilience")
    c.boxgrid(1026, 498, 382, 76, th["green"], 2, [
        "Worker 1 Replica", "Worker 2 Replica",
        "Worker 3 Replica", "Volume Snapshots",
    ], gap=6)

    c.edge("M535,216 H474", th["purple"], "reconcile", 501, 204)
    c.edge("M263,288 V438", th["green"], "PVC -> CSI", 271, 344, anchor="start")
    c.edge("M1217,288 V344 H740 V438", th["teal"], "open-iscsi + helm bootstrap", 978, 336)
    c.edge("M468,516 H529", th["orange"], "attach", 501, 504)
    c.edge("M945,516 H1006", th["green"], "3x sync", 978, 504)

    c.legend(646, [
        (th["teal"], "Ansible Worker Prereqs & Bootstrap"),
        (th["purple"], "ArgoCD & CSI Snapshotter Config"),
        (th["green"], "PVC -> CSI Provision -> 3x Replication"),
    ])
    return c.build()
