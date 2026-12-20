---
sidebar_position: 4
---

# Harbor Registry & GitLab Runner

Deploy Harbor (`harbor-01`) with credentials from Infisical, mirror required images to `harbor.lab.local`, then register the containerized GitLab Runner (`runner-01`).

---

## 1. Deploy Harbor v2.16.0 (`deploy_harbor.yml`)

Installs Harbor + Trivy on `127.0.0.1:8080`, puts Nginx TLS (`:443`) in front, and creates projects (`demo-app`, `dockerhub`, `dso-tools`, `golden-images`) + `robot$demo-ci`.

Input:

```bash
ansible-playbook -i iac/ansible/inventory/shared -i iac/ansible/inventory/nonprod iac/ansible/plays/deploy_harbor.yml
```

Output:

```text
TASK [Harbor | Run deploy.sh (v2.16.0 + Trivy + Nginx TLS)] ********************
changed: [harbor-01]

TASK [Harbor | Bootstrap projects and robot account from Infisical] ************
changed: [harbor-01]

TASK [Harbor | Summary] ********************************************************
ok: [harbor-01] => {
    "msg": "Harbor ready at https://harbor.lab.local (HTTP 200)"
}

PLAY RECAP *********************************************************************
harbor-01                  : ok=17   changed=4    unreachable=0    failed=0    skipped=6    rescued=0    ignored=0
```

### Nginx TLS, `external_url`, and Security Headers

`deploy.sh` enables `external_url: https://harbor.lab.local` in `harbor.yml` so Harbor advertises HTTPS token realms instead of `http://`, and configures Nginx with `server_tokens off`, TLS 1.2/1.3 ciphers, HTTP `308` redirect (preserving `POST` bodies), and basic security headers (`Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`).

Input:

```bash
curl -sk -D - https://harbor.lab.local/v2/ -o /dev/null
```

Output:

```text
HTTP/1.1 401 Unauthorized
Server: nginx
Www-Authenticate: Bearer realm="https://harbor.lab.local/service/token",service="harbor-registry"
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: geolocation=(), microphone=(), camera=()
```

### `robot$demo-ci` Permissions per Project

`bootstrap_projects.sh` creates a least-privilege system robot account (`robot$demo-ci`, secret synced from Infisical `VAULT_HARBOR_PASSWORD`, duration `365` days) so CI pipelines and K3s nodes never pull or push as `admin`:

| Project | Visibility | Permissions | Scope |
| --- | --- | --- | --- |
| `demo-app` | `private` | `repository`: `pull`, `push`; `artifact`: `read`, `delete`; `tag`: `create`, `delete` | CI build push/cleanup + K3s pull |
| `dockerhub` | `public` | `repository`: `pull`; `artifact`: `read` | Read-only mirrored base/CI images |
| `dso-tools` | `public` | `repository`: `pull`; `artifact`: `read` | Read-only ArgoCD & Image Updater images |
| `golden-images` | `public` | `repository`: `pull`; `artifact`: `read` | Read-only MetalLB, Redis, and `ci-helper` images |

![Harbor robot$demo-ci project permissions](/img/labs/devsecops/harbor-robot-demo-ci.png)

---

## 2. Mirror Cluster & CI Images (`mirror_harbor_images.yml`)

Pulls and pushes the 14 required cluster/CI images plus builds `golden-images/ci-helper:3.22.8`.

Input:

```bash
ansible-playbook -i inventory/shared -i inventory/nonprod plays/mirror_harbor_images.yml
```

Output:

```text
TASK [Mirror | Login to Harbor as admin] ***************************************
ok: [harbor-01]

TASK [Mirror | Pull, tag, and push images to harbor.lab.local] *****************
changed: [harbor-01] => (item=dso-tools/argocd:v3.5.5)
changed: [harbor-01] => (item=dso-tools/dex:v2.46.0)
changed: [harbor-01] => (item=dso-tools/argocd-image-updater:v0.12.2)
changed: [harbor-01] => (item=golden-images/redis:8.0.4)
changed: [harbor-01] => (item=golden-images/metallb-controller:0.14.9)
changed: [harbor-01] => (item=golden-images/metallb-speaker:0.14.9)
changed: [harbor-01] => (item=dockerhub/docker:29.10.0-cli)
changed: [harbor-01] => (item=dockerhub/zricethezav/gitleaks:v8.30.1)
changed: [harbor-01] => (item=dockerhub/semgrep/semgrep:1.187.0)
changed: [harbor-01] => (item=dockerhub/aquasec/trivy:0.76.2)
changed: [harbor-01] => (item=dockerhub/alpine:3.22.6)
changed: [harbor-01] => (item=dockerhub/node:24.22.1-alpine)
changed: [harbor-01] => (item=dockerhub/nginx:1.27-alpine)

TASK [Mirror | Build and push golden-images/ci-helper:3.22.8] ******************
changed: [harbor-01]

PLAY RECAP *********************************************************************
harbor-01                  : ok=10   changed=3    unreachable=0    failed=0    skipped=4    rescued=0    ignored=0
```

---

## 3. Deploy GitLab Runner Container (`deploy_runner.yml`)

Starts `gitlab/gitlab-runner:v19.5.5` with Docker socket access, `lab-ca.crt` mounted, `extra_hosts` for `harbor.lab.local`, and verifies registration (`deploy-lab`).

Input:

```bash
ansible-playbook -i inventory/shared -i inventory/nonprod plays/deploy_runner.yml
```

Output:

```text
TASK [Runner | Show verification result] ***************************************
ok: [runner-01] => {
    "msg": [
        "Runtime platform  arch=amd64 os=linux pid=42 revision=ac67aaa2 version=19.5.5",
        "Running in system-mode.",
        "Verifying runner... is valid  correlation_id=a68d786a8983fa6d-SIN runner=xZLg637cW runner_name=multipass-runner-01"
    ]
}

PLAY RECAP *********************************************************************
runner-01                  : ok=20   changed=11   unreachable=0    failed=0    skipped=1    rescued=0    ignored=0
```

---

## 4. Separate Developer Group Setup (`demo-app`)

Keep infrastructure automation (`devsecops-paha`) isolated from application developer repositories (`demo-backend`, `demo-frontend` in a separate GitLab group):

1. Invite the app group as `Reporter` on `devsecops-paha/ci-templates` and configure `Settings -> CI/CD -> General pipelines -> CI/CD configuration file` on each app repo (`demo-backend`, `demo-frontend`) to `project/example-tribe/demo-app/demo-app.yml@devsecops-paha/ci-templates` (no `.gitlab-ci.yml` needed inside app repos).

![External CI/CD configuration file in demo-backend](/img/labs/devsecops/gitlab-demo-app-ci-config.jpg)

2. Under the app group's `Build -> Runners -> Create group runner` (available on GitLab Free, unlike Group Access Tokens under `Settings -> Access tokens` which requires Premium), create a runner tagged `deploy-lab` (leave `Protected` unchecked) and save its `glrt-...` token as `VAULT_GITLAB_DEMO_APP_RUNNER_TOKEN` in Infisical env `iac`; `deploy_runner.yml` registers a second `[[runners]]` entry (`multipass-runner-demo-app`) inside `gitlab-runner-lab`.

![Create GitLab Free group runner with deploy-lab tag](/img/labs/devsecops/gitlab-demo-app-create-runner.png)

![Store VAULT_GITLAB_DEMO_APP_RUNNER_TOKEN in Infisical iac env](/img/labs/devsecops/infisical-demo-app-runner-token.jpg)
3. Configure Group CI/CD Variables on the app group (`Settings -> CI/CD -> Variables`):

| Key | Value | Masked | Protect | Expand |
| --- | --- | --- | --- | --- |
| `HARBOR_HOST` | `harbor.lab.local` | Yes | Uncheck | Uncheck |
| `HARBOR_IMAGE_PROJECT` | `demo-app` | Yes | Uncheck | Uncheck |
| `HARBOR_USERNAME` | `robot$demo-ci` | Yes | Uncheck | Uncheck |
| `HARBOR_PASSWORD` | `<ROBOT_SECRET>` | Yes | Uncheck | Uncheck |
| `ENABLE_DAST` | `false` | Optional | Uncheck | Check |
| `ENABLE_JIRA_NOTIFY` | `false` | Optional | Uncheck | Check |
| `ENABLE_OPENVAS` | `false` | Optional | Uncheck | Check |
| `ENABLE_PERF` | `false` | Optional | Uncheck | Check |
| `ENABLE_PLANNER_NOTIFY` | `false` | Optional | Uncheck | Check |
| `ENABLE_SONARQUBE` | `false` | Optional | Uncheck | Check |

:::warning Group CI/CD Variable Flags

- Uncheck `Protect variable` if feature/dev branches (`dev`) or Merge Request pipelines need access to push dev images (`v*-dev`).
- Uncheck `Expand variable reference` on `HARBOR_USERNAME` (`robot$demo-ci`) and `HARBOR_PASSWORD` so literal `$` characters are not expanded into empty strings (for example `$demo` turning `robot$demo-ci` into `robot-ci`).

If `build-image` still fails with `unauthorized:`, follow [Troubleshoot #7](./99-troubleshoot.md#7-harbor-robot-unauthorized-in-docker-login-and-k3s-pull).

:::

![GitLab demo-app group CI/CD variables](/img/labs/devsecops/gitlab-demo-app-cicd-vars.png)

For a file-by-file breakdown of every pipeline stage, scanner rule, and output artifact referenced by `demo-app.yml`, continue to [CI/CD](./ci-cd/1-presets-and-pipeline-flow.md).
