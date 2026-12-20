import ThemedImage from '@theme/ThemedImage';
import useBaseUrl from '@docusaurus/useBaseUrl';

# Branching & GitOps Tagging Matrix

The pipeline selects which jobs to execute from the Git trigger (Merge Request, `dev` branch, `main`/`master` branch, or Git Tag `vX.Y.Z`) so developers get fast MR feedback without running full builds unnecessarily.

## Pipeline Trigger Summary

| Trigger Event | Jobs Executed |
| :--- | :--- |
| Push `feature/*`, `bugfix/*`, `hotfix/*` | No direct pipeline; checked via Merge Request. |
| Merge Request | `Gitleaks` + `Semgrep` (fast feedback in 1-2 minutes). |
| Push `dev` | `Gitleaks`, `SonarQube`, `Trivy Dependency & Image Scan`, `Docker Build`, `Push Harbor :dev`, and Wiki report (no issue creation). |
| Push `main` / `master` (Staging) | `Lint`, `Gitleaks`, `Semgrep`, `Trivy Dependency`, `SonarQube`, `Docker Build`, `Trivy Image`, `Push Harbor :main` / `:<sha>`, `k6` load test, `DAST ZAP` & `OpenVAS` (manual), Wiki report, and GitLab Issue sync. |
| Git Tag `vX.Y.Z` (Production) | `Trivy Image` (re-scans `:main`), `promote-image` (`:main` -> `:vX.Y.Z` without rebuilding), and production `DAST ZAP` (manual after GitOps deploy). |

## Harbor Docker Image Tagging Matrix

| Git Ref / Tag | Docker Image Tags in Harbor | Target Environment |
| :--- | :--- | :--- |
| `dev` branch | `:<APP_NAME>:v<BASE_VERSION>.<IID>-dev`, `:<APP_NAME>:dev` | Development |
| `main` / `master` branch | `:<APP_NAME>:v<BASE_VERSION>.<IID>-rc`, `:<APP_NAME>:main` / `:master`, `:<APP_NAME>:<CI_COMMIT_SHORT_SHA>` | Staging / Nonprod |
| Git Tag `v1.4.0` | Promote `:main` -> `:<APP_NAME>:v1.4.0` (Immutable) | Production |

## GitOps Release Workflow

<ThemedImage
  alt="GitOps Release Workflow Branching and Tagging Matrix"
  sources={{
    light: useBaseUrl('/img/automations/gitops-ci-pipeline/branching-and-tagging-matrix-light.svg'),
    dark: useBaseUrl('/img/automations/gitops-ci-pipeline/branching-and-tagging-matrix-dark.svg'),
  }}
/>

:::warning Tag Creation Order

Create the Git Tag (`vX.Y.Z`) after the `main` branch pipeline finishes pushing to Harbor. The `promote-image` job always promotes the latest digest currently tagged `:main` (or `:master`).

:::
