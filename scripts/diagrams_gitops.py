#!/usr/bin/env python3
"""DevSecOps, Topology & GitOps CI/CD diagrams for pndhkm.github.io."""
from svg_engine import Canvas


def render_arch_and_flow(theme):
    c = Canvas(
        1480, 660,
        "End-to-End CI/CD & GitOps Architecture",
        "Centralized Presets (ci-templates) -> Harbor Registry -> Image Updater -> helm-devsecops -> Kubernetes",
        "gitlab", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["teal"], "gitlab",
            "1. Continuous Integration", "dso/ci-templates -> Harbor")

    c.container(58, 144, 300, 144, th["slate"], "user", "Developer Push / MR", "Triggers Preset Pipeline")
    c.boxgrid(72, 198, 272, 76, th["slate"], 2, [
        "feature/*", "dev Branch",
        "main Branch", "Git Tag vX.Y.Z",
    ], gap=6)

    c.container(416, 144, 300, 144, th["teal"], "gitlab", "GitLab CI Preset", "Shared Central Pipeline")
    c.boxgrid(430, 198, 272, 76, th["teal"], 2, [
        "dso/ci-templates", "11-Stage Flow",
        "Zero Duplication", "Runner Executor",
    ], gap=6)

    c.container(774, 144, 300, 144, th["green"], "shield-check", "Security & Quality Gate", "Static & Container Scan")
    c.boxgrid(788, 198, 272, 76, th["green"], 2, [
        "Lint + SAST", "SonarQube Gate",
        "SCA (Trivy fs)", "Build + Trivy Img",
    ], gap=6)

    c.container(1132, 144, 290, 144, th["green"], "harbor", "Harbor Registry", "OCI Artifact Store")
    c.boxgrid(1146, 198, 262, 76, th["green"], 2, [
        "Push :dev", "Push :main / :sha",
        "Promote :vX.Y.Z", "Zero Rebuild",
    ], gap=6)

    c.panel(36, 376, 1408, 224, th["panel_amber"], th["orange"], "kubernetes",
            "2. GitOps Continuous Delivery", "Argo CD -> Kubernetes", tx=220)

    c.container(58, 434, 300, 144, th["orange"], "refresh-cw", "Argo CD Image Updater", "Automated Tag Watcher")
    c.boxgrid(72, 488, 272, 76, th["orange"], 2, [
        "Watches Harbor", "Polls :dev / :main",
        "Semver Strategy", "Git Write-Back",
    ], gap=6)

    c.container(416, 434, 300, 144, th["purple"], "git", "helm-devsecops", "Kubernetes GitOps SSOT")
    c.boxgrid(430, 488, 272, 76, th["purple"], 2, [
        "Helm Umbrella", "Immutable Tags",
        "Env Values", "App Definitions",
    ], gap=6)

    c.container(774, 434, 300, 144, th["blue"], "refresh-cw", "Argo CD", "Declarative Reconciler")
    c.boxgrid(788, 488, 272, 76, th["blue"], 2, [
        "Git -> Cluster", "Auto-Sync",
        "Self-Heal", "Auto-Prune",
    ], gap=6)

    c.container(1132, 434, 290, 144, th["blue"], "kubernetes", "Kubernetes Cluster", "Target Workloads")
    c.boxgrid(1146, 488, 262, 76, th["blue"], 2, [
        "dev Namespace", "staging Namespace",
        "prod Namespace", "HPA & Rollouts",
    ], gap=6)

    c.edge("M358,216 H410", th["teal"], "trigger", 387, 204)
    c.edge("M716,216 H768", th["green"], "scan", 745, 204)
    c.edge("M1074,216 H1126", th["green"], "push", 1103, 204)
    c.edge("M1277,288 V342 H208 V428", th["orange"], "poll :dev / :main / :vX.Y.Z", 742, 334)
    c.edge("M358,506 H410", th["orange"], "write", 387, 494)
    c.edge("M716,506 H768", th["blue"], "sync", 745, 494)
    c.edge("M1074,506 H1126", th["blue"], "apply", 1103, 494)

    c.legend(632, [
        (th["teal"], "CI · GitLab CI (dso/ci-templates)"),
        (th["green"], "Security & Artifact Registry (Harbor)"),
        (th["orange"], "CD · GitOps (helm-devsecops & Argo CD)"),
    ])
    return c.build()


def render_branching_matrix(theme):
    c = Canvas(
        1480, 1096,
        "GitOps Release Workflow · Branching & Tagging Matrix",
        "MR (Fast Feedback) -> dev (:dev) -> main (Staging Full Suite) -> Git Tag vX.Y.Z (Immutable Prod)",
        "git-merge", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 224, th["panel_blue"], th["teal"], "git",
            "1. Development & Integration", "MR Fast Feedback + :dev Build")

    c.container(58, 144, 290, 144, th["slate"], "git", "Feature / Fix Branch", "Developer Workspace")
    c.boxgrid(72, 198, 262, 76, th["slate"], 2, [
        "feature/*", "bugfix/*",
        "hotfix/*", "No Direct Deploy",
    ], gap=6)

    c.container(408, 144, 300, 144, th["teal"], "shield-check", "MR Fast Gate", "Fast Merge Feedback")
    c.boxgrid(422, 198, 272, 76, th["teal"], 2, [
        "Gitleaks Scan", "Semgrep SAST",
        "1-2m Feedback", "Block on Leak",
    ], gap=6)

    c.container(768, 144, 300, 144, th["teal"], "scan", "Branch: dev", "Continuous Integration")
    c.boxgrid(782, 198, 272, 76, th["teal"], 2, [
        "Gitleaks", "SonarQube",
        "Trivy Scan", "Wiki Report",
    ], gap=6)

    c.container(1128, 144, 294, 144, th["green"], "docker", "Build & Push (:dev)", "Dev Container Tag")
    c.boxgrid(1142, 198, 266, 76, th["green"], 2, [
        "Docker Build", "Harbor :dev",
        "Tag :v*-dev", "Deploy Dev",
    ], gap=6)

    c.panel(36, 376, 1408, 390, th["panel_purple"], th["purple"], "layers",
            "2. Staging · Full Security Suite", "Branch: main / master", tx=260)

    c.container(58, 434, 420, 134, th["purple"], "shield-check", "Lint + Secret & SAST Gate", "Branch Integration Trigger")
    c.boxgrid(72, 488, 392, 66, th["purple"], 3, [
        "Code Lint", "Gitleaks", "Semgrep SAST",
    ], gap=6)

    c.container(530, 434, 420, 134, th["purple"], "scan", "SCA & Quality Gate", "Code Quality + CVE Scan")
    c.boxgrid(544, 488, 392, 66, th["purple"], 3, [
        "Trivy fs (SCA)", "SonarQube", "Quality Gate",
    ], gap=6)

    c.container(1002, 434, 420, 134, th["purple"], "docker", "Docker Build", "Artifact Export")
    c.boxgrid(1016, 488, 392, 66, th["purple"], 3, [
        "Build :main", ":rc / :sha", "image.tar.gz",
    ], gap=6)

    c.container(58, 612, 420, 134, th["green"], "harbor", "Trivy Image Scan", "Container CVE & SBOM")
    c.boxgrid(72, 666, 392, 66, th["green"], 3, [
        "Scan .tar.gz", "gl-container", "CycloneDX SBOM",
    ], gap=6)

    c.container(530, 612, 420, 134, th["green"], "harbor", "Push Harbor (:main)", "Ready for Staging")
    c.boxgrid(544, 666, 392, 66, th["green"], 3, [
        "Push :main", "Tag :v*-rc", "Commit :sha",
    ], gap=6)

    c.container(1002, 612, 420, 134, th["amber"], "radar", "Runtime & Reporting", "Opt-Out Gates & Wiki")
    c.boxgrid(1016, 666, 392, 66, th["amber"], 3, [
        "k6 Load", "DAST ZAP / VA", "Wiki & Issues",
    ], gap=6)

    c.panel(36, 832, 1408, 200, th["panel_green"], th["green"], "rocket",
            "3. Production Release (Immutable)", "Tag vX.Y.Z · Zero Rebuild", tx=260)

    c.container(58, 890, 420, 122, th["green"], "tag", "Trivy Re-scan & Promote", "Immutable Promotion")
    c.boxgrid(72, 944, 392, 54, th["green"], 3, [
        "Re-scan :main", "Promote :vX.Y.Z", "Zero Rebuild",
    ], gap=6)

    c.container(530, 890, 420, 122, th["blue"], "kubernetes", "Argo CD Deploy Prod", "Production Sync")
    c.boxgrid(544, 944, 392, 54, th["blue"], 3, [
        "Sync Cluster", "Pull :vX.Y.Z", "Self-Heal",
    ], gap=6)

    c.container(1002, 890, 420, 122, th["amber"], "shield-check", "Manual Prod Verify", "Post-Deploy Gate")
    c.boxgrid(1016, 944, 392, 54, th["amber"], 3, [
        "Prod DAST ZAP", "Manual Gate", "Sign-Off",
    ], gap=6)

    c.edge("M348,216 H402", th["teal"], "MR", 378, 204)
    c.edge("M708,216 H762", th["teal"], "merge", 738, 204)
    c.edge("M1068,216 H1122", th["green"], "push", 1098, 204)

    c.edge("M918,288 V344 H268 V428", th["purple"], "Merge to main (Staging)", 593, 336)
    c.edge("M478,501 H524", th["purple"], "scan", 504, 489)
    c.edge("M950,501 H996", th["purple"], "build", 976, 489)
    c.edge("M1212,568 V590 H268 V606", th["green"], "verify", 740, 583)
    c.edge("M478,679 H524", th["green"], "push", 504, 667)
    c.edge("M950,679 H996", th["amber"], "test", 976, 667)

    c.edge("M740,746 V800 H268 V884", th["green"], "Git Tag vX.Y.Z", 504, 792)
    c.edge("M478,951 H524", th["blue"], "GitOps", 504, 939)
    c.edge("M950,951 H996", th["amber"], "manual", 976, 939)

    c.legend(1070, [
        (th["teal"], "Development & MR Gate"),
        (th["purple"], "Staging Pipeline (main)"),
        (th["green"], "Production Release (vX.Y.Z)"),
        (th["amber"], "Manual / Runtime Gate"),
    ])
    return c.build()


def render_topology_flow(theme):
    c = Canvas(
        1340, 990,
        "DevSecOps Platform Topology · IaC, GitOps & K3s HA",
        "1. Control, Secret SSOT & Git  ->  2. Platform Services  ->  3. MetalLB/Traefik -> K3s Workers <- K3s Masters",
        "kubernetes", theme,
    )
    th = c.th

    c.panel(50, 86, 1244, 218, th["panel_blue"], th["teal"], "key-round",
            "1. Control, Secret SSOT & Git", "Infisical · GitLab · Ansible")

    c.container(72, 162, 370, 124, th["teal"], "shield-check", "Ansible Controller", "IaC Provisioning & Hardening")
    c.boxgrid(86, 214, 342, 58, th["teal"], 2, [
        "OS & Hardening", "Harbor / Runner",
        "K3s HA Cluster", "Longhorn CSI",
    ], gap=6)

    c.container(484, 162, 370, 124, th["purple"], "gitlab", "GitLab Group", "Single Pipeline Entry Point")
    c.boxgrid(498, 214, 342, 58, th["purple"], 2, [
        "ci-templates", "helm (GitOps)",
        "iac (Ansible)", "demo-app FE/BE",
    ], gap=6)

    c.container(896, 162, 370, 124, th["amber"], "key-round", "Infisical (Secret SSOT)", "Centralized Secrets")
    c.boxgrid(910, 214, 342, 58, th["amber"], 2, [
        "Env: iac (Infra)", "dev / staging / prod",
        "infisical_fetch", "K8s Operator Sync",
    ], gap=6)

    c.panel(50, 378, 1244, 206, th["panel_green"], th["green"], "docker",
            "2. Platform Nodes", "Registry & CI Executor", tx=45)

    c.container(140, 436, 360, 128, th["green"], "harbor", "Harbor Registry", "OCI Store & Vulnerability Scan")
    c.boxgrid(154, 490, 332, 60, th["green"], 2, [
        "Harbor + Trivy", "TLS + Lab CA",
        "Image Mirror", "Robot Pull Auth",
    ], gap=6)

    c.container(550, 436, 340, 128, th["teal"], "docker", "GitLab Runner", "Docker Executor")
    c.boxgrid(564, 490, 312, 60, th["teal"], 2, [
        "Docker Socket", "Tag: deploy-lab",
        "BuildKit Cache", "CI Jobs",
    ], gap=6)

    c.panel(50, 658, 1244, 260, th["panel_blue"], th["blue"], "kubernetes",
            "3. Ingress & K3s HA Cluster", "MetalLB / Traefik Front -> Workers <- Masters")

    c.container(72, 718, 290, 180, th["blue"], "refresh-cw", "MetalLB & Traefik (Front)", "L2 VIP -> Reverse Proxy")
    c.boxgrid(86, 772, 262, 112, th["blue"], 2, [
        ("MetalLB L2", "ARP VIP Pool"),
        ("Traefik LB", "Ingress Route"),
        ("TLS / HTTP", "ClusterIP Svc"),
        ("App Routes", "argocd · prom · app"),
    ], gap=6)

    c.container(404, 718, 526, 180, th["orange"], "layers", "3x K3s Workers (Workloads)", "App Pods, GitOps & Storage")
    c.boxgrid(418, 772, 498, 112, th["orange"], 3, [
        ("Argo CD", "GitOps Sync"),
        ("Longhorn", "3x Block CSI"),
        ("Prometheus", "Agent + Alerts"),
        ("Infisical Op", "Secret Sync"),
        ("demo-app", "FE & BE Pods"),
        ("HPA & PDB", "Auto-Scale"),
    ], gap=6)

    c.container(970, 718, 296, 180, th["blue"], "kubernetes", "3x K3s Masters (HA)", "Control Plane + Etcd")
    c.boxgrid(984, 772, 268, 112, th["blue"], 2, [
        ("API Server", "Control Plane"),
        ("Embedded Etcd", "HA Quorum"),
        ("CoreDNS", "Custom Zones"),
        ("Etcd Snapshot", "Periodic Backup"),
    ], gap=6)

    # Disjoint X-lanes, zero crossings, zero overlaps!
    c.edge("M1081,162 V134 H257 V156", th["amber"], "fetch secrets (iac)", 669, 126)
    c.edge("M110,286 V346 H26 V760 H66", th["teal"], "k3s_install + longhorn", 32, 616, anchor="start")
    c.edge("M320,286 V430", th["teal"], "deploy harbor", 312, 344, anchor="end")
    c.edge("M410,286 V344 H590 V430", th["teal"], "deploy runner", 500, 336)
    c.edge("M740,286 V430", th["purple"], "CI jobs", 748, 344, anchor="start")
    c.edge("M830,286 V344 H905 V712", th["purple"], "ArgoCD sync (helm)", 913, 500, anchor="start")
    c.edge("M1040,286 V624 H916 V712", th["amber"], "InfisicalSecret sync", 1048, 520, anchor="start")
    c.edge("M550,500 H506", th["green"], "push", 528, 488)
    c.edge("M320,564 V608 H490 V712", th["green"], "image pull", 405, 600)
    c.edge("M362,808 H398", th["blue"], "VIP", 380, 796)
    c.edge("M970,808 H936", th["blue"], "CP", 953, 796)

    c.legend(962, [
        (th["amber"], "Infisical Secret SSOT"),
        (th["teal"], "Ansible IaC"),
        (th["purple"], "GitLab CI / GitOps"),
        (th["green"], "Harbor Image Push / Pull"),
        (th["blue"], "MetalLB VIP & Control Plane"),
    ])
    return c.build()


def render_cicd_flow(theme):
    c = Canvas(
        1480, 1080,
        "CI/CD Flow · ci-templates -> Harbor -> helm -> K3s HA",
        "CI Builds & Scans in GitLab CI  ->  Harbor Registry  ->  CD Pulls New Tags via Argo CD Image Updater",
        "gitlab", theme,
    )
    th = c.th

    c.panel(36, 86, 1408, 410, th["panel_blue"], th["teal"], "gitlab",
            "1. CI · GitLab CI (ci-templates)", "App Repo -> Static Gates -> Build & Scan -> Harbor")

    c.container(58, 148, 280, 152, th["slate"], "git", "App Repo (demo-app)", "Trigger Sources")
    c.boxgrid(72, 202, 252, 84, th["slate"], 2, [
        "Developer Push", "Merge Request",
        "dev / main", "Tag vX.Y.Z",
    ], gap=6)

    c.container(386, 148, 330, 152, th["teal"], "shield-check", "CI Preset & Static Gates", "devsecops.yml Templates")
    c.boxgrid(400, 202, 302, 84, th["teal"], 2, [
        ("Gitleaks", "Fail on Leak"),
        ("Semgrep + Lint", "SAST Rules"),
        ("SonarQube", "Code Quality"),
        ("Trivy fs (SCA)", "Dependencies"),
    ], gap=6)

    c.container(764, 148, 330, 152, th["green"], "docker", "Build, Image Scan & Notify", "BuildKit + Trivy + SBOM")
    c.boxgrid(778, 202, 302, 84, th["green"], 2, [
        ("BuildKit", "Harbor Mirror"),
        ("Trivy Image", "Scan .tar.gz"),
        ("CycloneDX 1.6", "SBOM Export"),
        ("Wiki / Issues", "Alert Notify"),
    ], gap=6)

    c.container(1142, 148, 280, 152, th["amber"], "radar", "Runtime Tests (CI)", "Optional / Manual Gates")
    c.boxgrid(1156, 202, 252, 84, th["amber"], 2, [
        ("DAST ZAP", "Manual Gate"),
        ("k6 Load Test", "ENABLE_PERF"),
        ("OpenVAS VA", "Opt-Out"),
        ("Verify Stage", "Post-Deploy"),
    ], gap=6)

    c.container(58, 334, 658, 142, th["green"], "harbor", "Harbor Push & Promote", "Immutable Tag Lifecycle")
    c.boxgrid(72, 388, 630, 74, th["green"], 4, [
        (":v*-dev", "Dev Branch"),
        (":v*-rc / :sha", "Main Branch"),
        ("Promote :vX.Y.Z", "Zero Rebuild"),
        ("robot$demo-ci", "Push Auth"),
    ], gap=6)

    c.container(764, 334, 658, 142, th["amber"], "key-round", "Infisical Secret Sync", "Environment Secrets")
    c.boxgrid(778, 388, 630, 74, th["amber"], 4, [
        ("Infisical Server", "Central SSOT"),
        ("env: dev", "Dev Secrets"),
        ("env: staging", "Staging Secrets"),
        ("env: prod", "Prod Secrets"),
    ], gap=6)

    c.panel(36, 566, 1408, 434, th["panel_purple"], th["purple"], "kubernetes",
            "2. CD · GitOps (helm & Argo CD)", "Harbor -> Image Updater -> Helm SSOT -> Argo CD -> K3s HA", tx=215)

    c.container(58, 628, 300, 152, th["green"], "harbor", "Harbor Registry", "demo-app/* Project")
    c.boxgrid(72, 682, 272, 84, th["green"], 2, [
        "Dev Image Tags", "RC Image Tags",
        "Prod vX.Y.Z", "Pull Secret",
    ], gap=6)

    c.container(406, 628, 320, 152, th["orange"], "refresh-cw", "Argo CD Image Updater", "Automated Tag Watcher")
    c.boxgrid(420, 682, 292, 84, th["orange"], 2, [
        ("dev Branch", "^v.*-dev"),
        ("main Branch", "^v.*-rc"),
        ("Latest Strategy", "Pull Secret"),
        ("Write-Back", "Updates Git"),
    ], gap=6)

    c.container(774, 628, 300, 152, th["purple"], "git", "helm (GitOps SSOT)", "Umbrella Chart Repo")
    c.boxgrid(788, 682, 272, 84, th["purple"], 2, [
        ".argocd-source", "demo-app Chart",
        "Main Branch", "Env Overrides",
    ], gap=6)

    c.container(1122, 628, 300, 152, th["blue"], "refresh-cw", "Argo CD", "Continuous Reconciliation")
    c.boxgrid(1136, 682, 272, 84, th["blue"], 2, [
        "Auto-Sync", "Auto-Prune",
        "Self-Heal", "App Health",
    ], gap=6)

    c.container(58, 832, 860, 148, th["blue"], "kubernetes", "Kubernetes · K3s HA (3M + 3W)", "Declarative Workloads & Secrets")
    c.boxgrid(72, 886, 832, 80, th["blue"], 4, [
        ("demo-app-dev", "Active Dev NS"),
        ("demo-app-main", "Staging NS"),
        ("demo-app-prod", "Prod NS"),
        ("Infisical Op", "Injects Secrets"),
    ], gap=8)

    c.container(966, 832, 456, 148, th["rose"], "prometheus", "Monitoring & Alerting", "kube-prometheus-stack")
    c.boxgrid(980, 886, 428, 80, th["rose"], 2, [
        ("Prometheus Agent", "Longhorn PVC"),
        ("Alertmanager", "Alert Routing"),
    ], gap=8)

    c.edge("M338,224 H380", th["teal"], "CI", 362, 212)
    c.edge("M716,224 H758", th["green"], "build", 740, 212)
    c.edge("M929,300 V318 H387 V328", th["green"], "push image", 658, 312)
    c.edge("M1282,300 V318 H1150", th["amber"], None, 0, 0)
    c.edge("M208,476 V622", th["green"], "image :tag", 216, 530, anchor="start")
    c.edge("M1350,476 V540 H1456 V816 H840 V826", th["amber"], "inject secrets", 1180, 532)
    c.edge("M358,704 H400", th["orange"], "poll", 382, 692)
    c.edge("M726,704 H768", th["orange"], "commit", 750, 692)
    c.edge("M1074,704 H1116", th["blue"], "sync", 1098, 692)
    c.edge("M1272,780 V802 H488 V826", th["blue"], "deploy", 880, 796)
    c.edge("M918,906 H960", th["rose"], "metrics", 942, 894)

    c.legend(1046, [
        (th["teal"], "CI · GitLab CI (ci-templates)"),
        (th["green"], "Harbor Artifact Registry"),
        (th["orange"], "Argo CD Image Updater"),
        (th["purple"], "GitOps SSOT & Argo CD"),
        (th["amber"], "Infisical Secrets & Manual Gates"),
    ])
    return c.build()
