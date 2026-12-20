import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# Architecture & GitOps CI Flow

Centralized GitLab CI/CD templates (`dso/ci-templates`) paired with Harbor Registry and GitOps Continuous Delivery (`helm-devsecops`, Argo CD Image Updater, Argo CD, and Kubernetes).

Container images are built and scanned once on `main` or `master`, then promoted to Production via a Git Tag (`vX.Y.Z`) without rebuilding.

## End-to-End Architecture

<ThemedImage
  alt="End-to-End CI/CD and GitOps Architecture"
  sources={{
    light: useBaseUrl('/img/automations/gitops-ci-pipeline/architecture-and-flow-light.svg'),
    dark: useBaseUrl('/img/automations/gitops-ci-pipeline/architecture-and-flow-dark.svg'),
  }}
/>

- CI (`GitLab CI`): Executed centrally from presets in `dso/ci-templates`. Application repositories do not duplicate pipeline definitions.
- Container Registry (`Harbor`): Stores built images with environment tags (`:dev`, `:main`, `:vX.Y.Z`) and commit SHAs.
- CD (`GitOps`): The `helm-devsecops` repository holds the Kubernetes source of truth, reconciled by Argo CD and Argo CD Image Updater.

## Stages in the DevSecOps Preset

The standard preset (`templates/presets/devsecops.yml`) defines 11 active stages in sequence (plus 2 opt-in stages, `verify` and `appsec`, disabled by default):

| Order | Stage | Primary Purpose |
| :---: | :--- | :--- |
| 1 | `code-lint` | Code style validation and linters (`lint.yml`; `commitlint.yml` is available and disabled temporarily). |
| 2 | `sast` | Secret scanning (`secretleak.yml` / Gitleaks) and SAST (`semgrep.yml` / Semgrep). |
| 3 | `sonarqube` | Code quality analysis and Quality Gate (`sonarqube.yml`). |
| 4 | `sca` | Application dependency scanning (`trivy-dependency.yml`). |
| 5 | `build` | Docker image build and `image.tar.gz` artifact export (`build.yml`). |
| 6 | `sca-image` | Container image vulnerability scanning (`trivy-image.yml`). |
| 7 | `notify` | Report publishing to GitLab Wiki, SBOM generation, and GitLab Issues sync. |
| 8 | `push` | Push image to Harbor (`push-image`) or promote production tag (`promote-image`). |
| 9 | `dast-scan` | Dynamic Application Security Testing using OWASP ZAP (`zap.yml`, manual). |
| 10 | `performance` | Load testing using k6 (`k6-load.yml`). |
| 11 | `va` | Vulnerability Assessment using OpenVAS/Greenbone (`openvas.yml` and `report.yml`, manual). |
