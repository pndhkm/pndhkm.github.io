---
sidebar_position: 2
---

# Code Lint, Secret Scan & SAST

File-by-file breakdown of every template in `code-lint`, `sast`, and `sonarqube`, including custom rules under `rules/`, generated artifacts, and security rationale.

---

## 1. Secret Detection (`templates/sast/secretleak.yml`)

### Purpose

Runs `sast-secretleak` in stage `sast` using `harbor.lab.local/dockerhub/zricethezav/gitleaks:v8.30.1`. Gitleaks scans the checked-out repository (`$CI_PROJECT_DIR`, `GIT_DEPTH: "1"`) with `--verbose --redact` on `dev`, `master`, `main`, and Merge Request pipelines:

```yaml
sast-secretleak:
  stage: sast
  image:
    name: harbor.lab.local/dockerhub/zricethezav/gitleaks:v8.30.1
    entrypoint: [""]
  needs: []
  script:
    - gitleaks dir "$CI_PROJECT_DIR" --verbose --redact --report-format=json --report-path=gl-secret-detection-report.json
  artifacts:
    when: always
    paths:
      - gl-secret-detection-report.json
    reports:
      secret_detection: gl-secret-detection-report.json
  allow_failure: false
```

Custom detection patterns in `rules/gitleaks/gitleaks.toml` (`useDefault = true`) extend Gitleaks defaults with lab-specific rules:

| Rule ID | Severity | Pattern Matched |
| --- | --- | --- |
| `org-internal-secret-token` | `CRITICAL` | Internal key prefixes `lab_*`, `demo-app_*`, `aclc_*`, `auth_*` |
| `harbor-robot-account-secret` | `CRITICAL` | Literal `robot$<name>:<secret>` credentials |
| `database-connection-uri-credentials` | `HIGH` | Database URIs containing plaintext passwords (`postgres://user:pass@host`) |
| `hardcoded-jwt-signing-secret` | `HIGH` | Hardcoded `JWT_SECRET` / `jwt_key` assignments |
| `argocd-auth-token-leak` | `CRITICAL` | Embedded ArgoCD JWT tokens (`eyJ...`) |
| `unencrypted-private-key-block` | `CRITICAL` | `BEGIN RSA/OPENSSH/EC/PGP PRIVATE KEY` headers |

### Output

Produces `gl-secret-detection-report.json` (`reports: secret_detection`) for GitLab while redacting matched secret values in runner console logs via `--redact`. Exits `0` when clean or `1` on any finding.

Observed job output on `demo-backend` (`dev`):

```text
$ gitleaks dir "$CI_PROJECT_DIR" --verbose --redact --report-format=json --report-path=gl-secret-detection-report.json
9:57AM INF scanned ~7180 bytes (7.18 KB) in 104ms
9:57AM INF no leaks found
gl-secret-detection-report.json: found 1 matching artifact files and directories
Job succeeded
```

![GitLab sast-secretleak job log passing Gitleaks check and uploading gl-secret-detection-report.json](/img/labs/devsecops/ci-job-sast-secretleak.jpg)

### Why It Runs

`sast-secretleak` sets `allow_failure: false` and blocks `build-image` via `needs:`. If a developer commits an API key, Infisical secret, Harbor robot credential, or private key, the pipeline stops before Docker layers are assembled. Once a secret is baked into a container layer, removing it in a later `RUN` or `COPY` instruction leaves it readable in earlier registry layers.

---

## 2. SAST Code Security (`templates/sast/semgrep.yml`)

### Purpose

Runs `sast-semgrep-scan` using `harbor.lab.local/dockerhub/semgrep/semgrep:1.187.0` on Merge Requests and `master`/`main` (caching rules in `.semgrep-cache/`), then prints a Python summary of JSON findings to job logs:

```yaml
sast-semgrep-scan:
  stage: sast
  image:
    name: harbor.lab.local/dockerhub/semgrep/semgrep:1.187.0
    entrypoint: [""]
  script:
    - rm -rf /src && ln -s $PWD /src
    - semgrep scan --config=auto --gitlab-sast --output=gl-sast-report.json || true
  artifacts:
    when: always
    paths:
      - gl-sast-report.json
    reports:
      sast: gl-sast-report.json
  allow_failure: true
```

Alongside `--config=auto`, `ci-templates` ships custom rulesets under `rules/semgrep/`:

- `docker/dockerfile-security.yml`: flags missing non-root `USER` instructions (`CWE-250`) and `:latest` base tags (`CWE-1035`).
- `javascript/nodejs-security.yml`: flags concatenated raw SQL queries (`CWE-89`), `eval()` / `child_process.exec` (`CWE-94`), wildcard CORS with `credentials: true` (`CWE-942`), and `md5`/`sha1` hashing (`CWE-328`).
- `javascript/frontend-security.yml`: flags `dangerouslySetInnerHTML`/`innerHTML` (`CWE-79`), tokens saved in `localStorage` (`CWE-922`), `target="_blank"` missing `rel="noopener noreferrer"` (`CWE-1022`), and unencrypted `http://` API calls (`CWE-319`).

### Output

Produces `gl-sast-report.json` (`reports: sast`) and prints a formatted summary to console logs:

```text
 Semgrep SAST scan passed clean! No vulnerabilities found.
```

When findings exist, the Python block lists `[SEVERITY] file:line -> rule-name`.

### Why It Runs

Gitleaks only spots exposed secrets, not insecure application logic. Semgrep performs AST pattern analysis without booting the app, catching SQL injection, RCE, XSS, permissive CORS, and privileged `Dockerfile` configs early in the pipeline.

---

## 3. Code & Syntax Linting (`templates/code-lint/lint.yml`)

### Purpose

Provides four ecosystem-aware linting jobs in `code-lint` (active on `master`/`main` when matching project files exist):

- `lint-nodejs`: uses `harbor.lab.local/dockerhub/node:24.22.1-alpine` to run `npm ci --prefer-offline && npm run lint` when `package.json` defines `"lint"` alongside an ESLint config.
- `lint-composer`: uses `harbor.lab.local/dockerhub/composer:2` to run `composer validate --no-check-all --strict` (`allow_failure: false`) when `composer.json` exists.
- `lint-php`: uses `harbor.lab.local/dockerhub/php:8.3-cli-alpine` to run `php -l` across all `.php` files.
- `pint-php`: uses `harbor.lab.local/golden-images/php-pint:1.25.1` to check Laravel code style (`pint --test`) and `phpcs` if present.

### Output

`lint-php` prints `Files checked` and `Files with errors` counts; Node/Composer/Pint exit `0` when syntax and manifests validate cleanly.

### Why It Runs

Catches broken manifests and syntax typos in the fastest stage before heavier SAST and container build jobs spend runner CPU time.

---

## 4. Commit Message Lint (`templates/code-lint/commitlint.yml`)

### Purpose

Runs `lint-commit` on `merge_request_event` pipelines using `node:24.22.1-alpine` and `rules/commitlint/.commitlintrc.yaml` (`feat:`, `fix:`, `sec:`, `docs:`, `ci:`) across `$CI_MERGE_REQUEST_DIFF_BASE_SHA..$CI_COMMIT_SHA` (`allow_failure: false`).

### Output

Prints checked commit hashes and validation results from `@commitlint/cli`; non-zero exit blocks merging.

### Why It Runs

Keeps Git history structured for automated release notes and security commit auditing (`sec:`). If `deploy-lab` lacks direct `registry.npmjs.org` access, it can be toggled off via `ENABLE_COMMITLINT: "false"`.

---

## 5. Static Code Quality (`templates/sast/sonarqube.yml`)

### Purpose

Runs `sonarqube-check` with `harbor.lab.local/dockerhub/sonarsource/sonar-scanner-cli:5`. Installs Node.js 20 musl for JS/TS parsing, creates/selects quality gate `qg-<APP_NAME>` over the SonarQube API, excludes vendored/cache paths (`vendor/**`, `node_modules/**`, `.trivy-cache/**`, `.sonar/**`), and runs `sonar-scanner -Dsonar.qualitygate.wait=true`.

### Output

Prints `ANALYSIS SUCCESSFUL` with dashboard URL and `QUALITY GATE STATUS: PASSED` (or gate failure details).

### Why It Runs

Complements Semgrep with cross-file dataflow, duplication tracking, cognitive complexity metrics, and persistent Quality Gate tracking per branch.
