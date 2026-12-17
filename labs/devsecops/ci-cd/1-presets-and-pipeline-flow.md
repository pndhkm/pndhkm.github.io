---
sidebar_position: 1
---

import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# Presets & Pipeline Architecture

Application repositories (`demo-backend`, `demo-frontend`) store no `.gitlab-ci.yml` files locally. GitLab loads a centralized project entry file (`project/example-tribe/demo-app/demo-app.yml`) from `devsecops-paha/ci-templates`, which includes the standard `templates/presets/devsecops.yml` pipeline across 10 stages.

<ThemedImage
  alt="End-to-end DevSecOps CI/CD and GitOps flow"
  sources={{
    light: useBaseUrl('/img/labs/devsecops/cicd-flow-light.svg'),
    dark: useBaseUrl('/img/labs/devsecops/cicd-flow-dark.svg'),
  }}
/>

---

## 1. Project Entry Point (`project/example-tribe/demo-app/demo-app.yml`)

### Purpose

Acts as the shared entry point for all services under the `demo-app` group (`demo-backend`, `demo-frontend`). Each repository points `Settings -> CI/CD -> General pipelines -> CI/CD configuration file` to this remote path without duplicating pipeline YAML per repository:

```yaml
# Application : demo-app (Tribe: example-tribe)
# Shared by   : demo-app services
include:
  - local: '/templates/presets/devsecops.yml'
```

### Output

GitLab injects all `stages`, modular `include` definitions, and `rules` from `templates/presets/devsecops.yml` into every branch push or Merge Request in `demo-backend` and `demo-frontend`.

### Why It Exists

Keeping pipeline definitions outside application repositories prevents developers from editing or disabling mandatory gates (`sast-secretleak`, `dependency_check`, `image_scan`) through app commits. Security scanner version bumps and hardening updates propagate to every service from a single change in `ci-templates`.

---

## 2. Standard DevSecOps Preset (`templates/presets/devsecops.yml`)

### Purpose

Defines the 10-stage pipeline execution order and imports modular templates per domain (`code-lint`, `sast`, `sca`, `build`, `push`, `dast`, `perf`, `va`, `notify`):

```yaml
stages:
  - code-lint
  - sast
  - sonarqube
  - sca
  - build
  - sca-image
  - notify
  - push
  - dast-scan
  - performance
  - va

include:
  - local: '/templates/code-lint/lint.yml'
  - local: '/templates/sast/secretleak.yml'
  - local: '/templates/sast/sonarqube.yml'
  - local: '/templates/sast/semgrep.yml'
  - local: '/templates/sca/trivy-dependency.yml'
  - local: '/templates/sca/trivy-image.yml'
  - local: '/templates/build/build.yml'
  - local: '/templates/build/push.yml'
  - local: '/templates/dast/zap.yml'
  - local: '/templates/perf/k6-load.yml'
  - local: '/templates/va/openvas.yml'
  - local: '/templates/va/report.yml'
  - local: '/templates/notify/wiki-critical.yml'
  - local: '/templates/notify/wiki-sbom.yml'
```

:::info Toggling Stages with `ENABLE_*` Variables

Optional jobs check `ENABLE_* == "false"` (such as `ENABLE_DAST`, `ENABLE_SONARQUBE`, `ENABLE_OPENVAS`, `ENABLE_PERF`, `ENABLE_JIRA_NOTIFY`, `ENABLE_PLANNER_NOTIFY`). Setting `"false"` removes those jobs from the generated pipeline instead of leaving skipped placeholders. Core delivery jobs (`build-image`, `push-image`, `promote-image`) have no opt-out switch.

:::

### Output

Pushing `demo-backend` to `dev` (with `ENABLE_DAST`, `ENABLE_SONARQUBE`, `ENABLE_OPENVAS`, `ENABLE_PERF` set to `"false"`) executes 6 active stages:

```text
sast (sast-secretleak) -> sca (dependency_check) -> build (build-image) -> sca-image (image_scan) -> notify (wiki-*-notify) -> push (push-image)
```

![Passed 6-stage pipeline on demo-backend dev branch](/img/labs/devsecops/ci-pipeline-stages-dev.png)

### Why It Exists

Stage ordering enforces shift-left security: leaked credentials (`sast`) and source dependency CVEs (`sca`) are caught before `docker build` (`build`), and the compiled container tarball is scanned (`sca-image`) before publishing to Harbor (`push`). Runtime scans (`dast-scan`, `performance`, `va`) run only after the image pushes.

---

## 3. Additional Presets & Golden Image Matrix

| File | Target Scope | Active Jobs | Why It Exists |
| --- | --- | --- | --- |
| `templates/presets/secretleak.yml` | Non-application repos (`iac`, config) | `sast-secretleak` only | Blocks leaked tokens or SSH keys without running Docker build/SCA stages |
| `templates/presets/sonarqube.yml` | Legacy repos before full CI onboarding | `sonarqube-check` (`dev`, `develop`, `dev-9.x`) | Tracks code quality and hotspots without blocking existing deployments |
| `templates/presets/devsecops-fortify.yml` | Apps wired to Fortify SSC + Nexus IQ | `verify`, `appsec`, `code-lint`, `build`, `sca-image`, `push`, `perf`, `va` | Plugs enterprise AppSec gates into standard delivery pipelines |
| `.gitlab-ci.yml` (`ci-templates`) | `ci-templates` repository itself | `sast-secretleak` + `build-golden-images` (`parallel:matrix`) | Builds 16 hardened base images to `harbor.lab.local/golden-images/*` |
