---
sidebar_position: 3
---

# SCA & Container Image Scanning

File-by-file breakdown of Trivy `0.76.2` Software Composition Analysis templates: source filesystem dependency scanning (`trivy-dependency.yml`) before build, and container tarball/registry scanning plus SBOM generation (`trivy-image.yml`) before Harbor push.

---

## 1. Dependency Vulnerability Scan (`templates/sca/trivy-dependency.yml`)

### Purpose

Runs `dependency_check` in stage `sca` using `harbor.lab.local/dockerhub/aquasec/trivy:0.76.2`. Using `.trivy-cache/` for CVE DB caching, Trivy scans the repository workspace (`trivy fs ... .`) on `dev`, `master`, and `main` and emits three outputs:

```yaml
dependency_check:
  stage: sca
  image:
    name: harbor.lab.local/dockerhub/aquasec/trivy:0.76.2
    entrypoint: [""]
  cache:
    key: "trivy-db-cache"
    paths:
      - .trivy-cache/
  script:
    - trivy fs --no-progress --cache-dir .trivy-cache --severity HIGH,CRITICAL . || true
    - trivy fs --no-progress --cache-dir .trivy-cache --format template --template "@/contrib/gitlab.tpl" --output gl-dependency-scanning-report.json . || true
    - trivy fs --no-progress --cache-dir .trivy-cache --format json --output trivy-dependency-raw.json . || true
  artifacts:
    when: always
    paths:
      - gl-dependency-scanning-report.json
      - trivy-dependency-raw.json
    reports:
      dependency_scanning: gl-dependency-scanning-report.json
  allow_failure: true
```

### Output

1. Observed console output on `demo-backend` (`dev`):

```text
$ trivy fs --no-progress --cache-dir .trivy-cache --severity HIGH,CRITICAL . || true
INFO [vulndb] Downloading vulnerability DB...
INFO [vulndb] Artifact successfully downloaded repo="mirror.gcr.io/aquasec/trivy-db:2"
INFO [report] No issues detected with scanner(s). scanners=[secret]
Report Summary: Target=- Type=- Vulnerabilities=- Secrets=-
```

![GitLab dependency_check job downloading Trivy DB and scanning filesystem](/img/labs/devsecops/ci-job-dependency-check.jpg)

2. Two JSON artifacts:
   - `gl-dependency-scanning-report.json`: formatted for GitLab Dependency Scanning reports.
   - `trivy-dependency-raw.json`: native Trivy JSON consumed by downstream Wiki/Issue sync jobs.

### Why It Runs

Modern applications bundle far more third-party library code (npm, Composer, Go, pip) than first-party code. Scanning source manifests and lockfiles with `trivy fs` catches known CVEs before Docker image compilation begins.

---

## 2. Container Image Scan & SBOM (`templates/sca/trivy-image.yml`)

### Purpose

Runs `image_scan` in stage `sca-image` with `aquasec/trivy:0.76.2` in two modes:

- Branch pipelines (`dev`, `master`, `main`): fetches `image.tar.gz` directly from `build-image` (`needs: [build-image]`) and scans the local tarball (`--input image.tar.gz`) before `push-image` uploads anything to Harbor.
- Git Tag pipelines (`vX.Y.Z`): skips `build-image` and pulls `$IMAGE_NAME:main` from Harbor to scan that exact digest against the newest Trivy CVE database.

Each run executes four passes:

```bash
# [1/4] Console summary for HIGH & CRITICAL CVEs
trivy image --no-progress --cache-dir .trivy-cache --severity HIGH,CRITICAL --input image.tar.gz || true
# [2/4] GitLab Container Scanning template report
trivy image --no-progress --cache-dir .trivy-cache --format template --template "@/contrib/gitlab.tpl" --input image.tar.gz --output gl-container-scanning-report.json || true
# [3/4] Raw Trivy JSON for Wiki, GitLab Issues, Jira, and Planner jobs
trivy image --no-progress --cache-dir .trivy-cache --format json --input image.tar.gz --output trivy-image-raw.json || true
# [4/4] CycloneDX 1.6 Software Bill of Materials (SBOM)
trivy image --no-progress --cache-dir .trivy-cache --format cyclonedx --input image.tar.gz --output sbom.cdx.json || true
```

When Trivy `0.76.2` emits `specVersion` `1.7`, the script rewrites it to `1.6` via `sed` for downstream parser compatibility.

### Output

1. Observed console output for OS packages (`alpine 3.24.3`, 19 packages) and Node layers (`node-pkg`) on `demo-backend`:

```text
=== [3/4] Generating Raw JSON Report ===
INFO [vuln] Vulnerability scanning is enabled
INFO Detected OS family="alpine" version="3.24.3"
INFO [alpine] Detecting vulnerabilities... os_version="3.24" repository="3.24" pkg_num=19
INFO [node-pkg] Detecting vulnerabilities...
=== [4/4] Generating CycloneDX SBOM ===
Creating cache trivy-db-cache-protected...
```

![GitLab image_scan job scanning container image and saving CycloneDX SBOM](/img/labs/devsecops/ci-job-image-scan.png)

2. Three JSON artifacts:
   - `gl-container-scanning-report.json`: ingested as GitLab `container_scanning` report.
   - `trivy-image-raw.json`: full OS and package vulnerability inventory.
   - `sbom.cdx.json`: CycloneDX 1.6 SBOM listing every package name, version, and `purl`.

### Why It Runs

`trivy fs` inspects application source only, whereas container images ship base OS userland libraries (`alpine`, `openssl`, `musl`, `busybox`, `nginx`) that carry separate CVEs. Scanning `image.tar.gz` prior to `push-image` ensures vulnerabilities and SBOM provenance are recorded before Harbor accepts the image, while re-scanning `:main` on Git Tags catches newly disclosed CVEs between staging verification and production promotion.
