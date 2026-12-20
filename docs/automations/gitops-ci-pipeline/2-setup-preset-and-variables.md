# Preset Setup & CI/CD Variables

Application repositories do not store a `.gitlab-ci.yml` file. Pipelines reference a preset in `dso/ci-templates` directly, while per-application settings live in CI/CD Variables.

## 1. Pointing the Pipeline to a Preset

In the application GitLab project, open `Settings -> CI/CD -> General pipelines -> CI/CD configuration file`, and set it using this pattern:

```text
project/<tribe>/<app>/<app>.yml@dso/ci-templates
```

Example for `example-app`:

```text
project/example-tribe/example-app/example-app.yml@dso/ci-templates
```

:::note Preset References

- Without a ref suffix (`:<ref>`), GitLab resolves the default `main` branch of `dso/ci-templates`.
- The user triggering the pipeline must have read access to `dso/ci-templates`.
- Any existing `.gitlab-ci.yml` in the application repo is ignored while `CI/CD configuration file` points to the preset.

:::

### Alternative: Include from `.gitlab-ci.yml`

If an application repository needs custom jobs, leave `CI/CD configuration file` empty and use `include:` in `.gitlab-ci.yml`:

```yaml
include:
  - project: 'dso/ci-templates'
    ref: 'main'
    file: '/project/example-tribe/example-app/example-app.yml'

variables:
  APP_NAME: "example-app-backend"
```

## 2. Required CI/CD Variables

Configure shared credentials at the Group level and application-specific values at the Project level (`Settings -> CI/CD -> Variables`). Mark sensitive variables (`*_PASSWORD`, `*_TOKEN`) as Masked.

| Variable | Scope | Description |
| :--- | :--- | :--- |
| `HARBOR_HOST` | Group | Harbor Registry hostname (e.g. `harbor.example.com`). |
| `HARBOR_IMAGE_PROJECT` | Group | Project/tenant name in Harbor (e.g. `example-app`). |
| `HARBOR_USERNAME` | Group | Harbor robot or account username. |
| `HARBOR_PASSWORD` | Group (Masked) | Harbor secret for `docker login` and `DOCKER_AUTH_CONFIG`. |
| `GITLAB_WIKI_TOKEN` | Group (Masked) | Group access token (`api` scope) to write Wiki reports and GitLab Issues. |
| `GITLAB_DSO_TOKEN` | Group (Masked) | Group access token for group `dso` (`read_repository` scope) to fetch `k6/` scripts and rules from `dso/ci-templates`. |
| `SONAR_HOST_URL` | Group | SonarQube server URL. |
| `SONAR_TOKEN` | Group (Masked) | User token (Admin) for Quality Gate creation, or Analysis token for scanning. |
| `APP_NAME` | Project | Application name for Harbor image tags, SonarQube project key, Wiki, and tickets (defaults to `CI_PROJECT_NAME`). |
| `BASE_DOMAIN` | Project | Base domain for DAST targets (k6 uses `TARGET_URL` separately). |

## 3. Enabling or Disabling Stages (`ENABLE_*`)

All preset stages are enabled by default. To skip a job completely so it is not created in the pipeline, set its `ENABLE_*` variable to `"false"`:

- Master switches: `ENABLE_SECURITY`, `ENABLE_WIKI_NOTIFY`
- Per scanner/tool: `ENABLE_GITLEAKS`, `ENABLE_SEMGREP`, `ENABLE_SONARQUBE`, `ENABLE_TRIVY`, `ENABLE_DAST`, `ENABLE_OPENVAS`, `ENABLE_LINT`, `ENABLE_PERF`, `ENABLE_PERF_LOAD`
- Opt-in (disabled by default, enabled when `"true"`): `ENABLE_SCAN_TOOLS_VERIFY`, `ENABLE_APPSEC`

Variable precedence in GitLab CI:

```text
"Run pipeline" form > Project CI/CD Variables > Group CI/CD Variables > YAML variables
```
