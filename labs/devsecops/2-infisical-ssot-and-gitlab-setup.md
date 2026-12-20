---
sidebar_position: 2
---

# Infisical SSOT & Ansible Vault

Infisical stores all infrastructure credentials centrally. Ansible only holds the bootstrap Universal Auth credentials inside an encrypted `vault.yml`, then fetches runtime secrets via `infisical_fetch`.

---

## Infisical Environments

Populate these environments in the existing Infisical project before running any deployment playbook:

### `iac` environment

Used by `deploy_harbor.yml`, `mirror_harbor_images.yml`, `k3s_install.yml`, and the `argocd` role.

Input:

```env
HARBOR_ADMIN_PASSWORD=<CHANGE_ME>
HARBOR_DB_PASSWORD=<CHANGE_ME>
VAULT_HARBOR_USERNAME=robot$demo-ci
VAULT_HARBOR_PASSWORD=<CHANGE_ME>
VAULT_ARGOCD_GITOPS_REPO_USERNAME=<DEPLOY_TOKEN_USER>
VAULT_ARGOCD_GITOPS_REPO_PASSWORD=<DEPLOY_TOKEN_PASS>
VAULT_INFISICAL_OPERATOR_CLIENT_ID=<UNIVERSAL_AUTH_CLIENT_ID>
VAULT_INFISICAL_OPERATOR_CLIENT_SECRET=<UNIVERSAL_AUTH_CLIENT_SECRET>
VAULT_INFISICAL_DEMO_APP_CLIENT_ID=<DEMO_APP_CLIENT_ID>
VAULT_INFISICAL_DEMO_APP_CLIENT_SECRET=<DEMO_APP_CLIENT_SECRET>
VAULT_GITLAB_RUNNER_TOKEN=<GLRT_RUNNER_TOKEN>
VAULT_GITLAB_DEMO_APP_RUNNER_TOKEN=<GLRT_DEMO_APP_RUNNER_TOKEN>
```

### `helm` environment

Synced into K3s secrets by the Infisical Secrets Operator (`harbor-registry-secret`).

Input:

```env
VAULT_HARBOR_USERNAME=robot$demo-ci
VAULT_HARBOR_PASSWORD=<CHANGE_ME>
```

---

## Why Separate Infisical Projects per App?

Keeping infrastructure secrets (`devsecops-lab`) separate from application secrets (`demo-app`, plus one project per app) limits credential scope between infrastructure and workloads:

- Credential Scoping: An `InfisicalSecret` in namespace `demo-app-dev` uses its own `infisical-auth-credentials` secret (`Viewer` role) bound only to the `demo-app` project (`e9b4c5ad-26a9-4051-9b52-afd0fe5cdbce`). Even if an application pod or namespace is compromised, that identity cannot read Harbor admin passwords, GitOps deploy tokens, or another app's secrets.
- Independent Lifecycle: App teams manage `dev`, `staging`, and `prod` secret rotations without needing access to infrastructure environments (`iac`, `helm`).
- Auditability: Secret reads and rotations remain isolated in per-project audit logs.

---

## Create Infrastructure Credentials & GitLab Tokens

Before running `test_infisical_fetch.yml`, generate the infrastructure Machine Identity and GitLab tokens referenced in the `iac` environment:

1. `devsecops-lab` Infisical Machine Identity (`VAULT_INFISICAL_OPERATOR_CLIENT_ID`, `VAULT_INFISICAL_OPERATOR_CLIENT_SECRET`):
   - Open the `devsecops-lab` project -> `Project Access Control -> Machine Identities -> + Add Machine Identity to Project`.
   - Select `Create New`, choose role `Viewer`, copy the Universal Auth `Client ID` and generated `Client Secret`, and store both in `devsecops-lab` env `iac`.
2. GitLab `helm` Deploy Token (`VAULT_ARGOCD_GITOPS_REPO_USERNAME`, `VAULT_ARGOCD_GITOPS_REPO_PASSWORD`):
   - Open `devsecops-paha/helm` -> `Settings -> Repository -> Deploy tokens -> Add token`.
   - Enable scopes `read_repository` and `write_repository` (needed by ArgoCD and ArgoCD Image Updater git write-back), then store the username and `gldt-...` token in `devsecops-lab` env `iac`.
3. Infrastructure Group Runner (`VAULT_GITLAB_RUNNER_TOKEN`):
   - Open `devsecops-paha` group -> `Build -> Runners -> Create group runner`, set tag `deploy-lab` (leave `Protected` unchecked), and save the `glrt-...` token in `devsecops-lab` env `iac`.

---

## Create Project-Scoped Machine Identity (`demo-app`)

1. Upload application environment variables (`dev`, `staging`, `prod`) into the dedicated `demo-app` Infisical project (`APP_ENV`, `APP_GREETING`, `BACKEND_URL`, `PORT`, `VAULT_HARBOR_USERNAME`, `VAULT_HARBOR_PASSWORD`).

![Review and upload secrets into demo-app Infisical project](/img/labs/devsecops/infisical-demo-app-upload-secrets.png)

2. Open Project Access Control -> Machine Identities inside the `demo-app` project and click `+ Add Machine Identity to Project`.

![Project Access Control Machine Identities tab](/img/labs/devsecops/infisical-demo-app-access-control.jpg)

3. Select Create New, set Name to `demo-app`, set Role to `Viewer` (read-only), and click Create.

![Create new Viewer Machine Identity for demo-app](/img/labs/devsecops/infisical-demo-app-create-identity.jpg)

4. Under Universal Auth, copy the generated Client ID, then click `+ Add Client Secret`.

![Universal Auth Client ID for demo-app](/img/labs/devsecops/infisical-demo-app-universal-auth.png)

5. Enter a Description (`demo-app`) and optional TTL/use limits, then click Create.

![Create Client Secret dialog](/img/labs/devsecops/infisical-demo-app-create-secret-modal.png)

:::warning Copy Client Secret Immediately

Infisical displays the generated Universal Auth Client Secret only once. Store `VAULT_INFISICAL_DEMO_APP_CLIENT_ID` and `VAULT_INFISICAL_DEMO_APP_CLIENT_SECRET` directly inside the `devsecops-lab` (`iac`) Infisical environment rather than committing them to Git.

:::

6. Copy the generated Client Secret immediately (shown only once), store `VAULT_INFISICAL_DEMO_APP_CLIENT_ID` and `VAULT_INFISICAL_DEMO_APP_CLIENT_SECRET` in the infrastructure Infisical environment (`iac`), and map the variable in `iac` repo (`vars.yml`) so Ansible fetches them via `infisical_fetch`.

![Client Secret generated once dialog](/img/labs/devsecops/infisical-demo-app-client-secret-once.png)

Input (`iac/ansible/inventory/shared/group_vars/all/vars.yml`):

```yaml
infisical_operator_project_identities:
  - project_id: "e9b4c5ad-26a9-4051-9b52-afd0fe5cdbce"
    client_id: "{{ (infisical_secrets | default({}))['VAULT_INFISICAL_DEMO_APP_CLIENT_ID'] | default('') }}"
    client_secret: "{{ (infisical_secrets | default({}))['VAULT_INFISICAL_DEMO_APP_CLIENT_SECRET'] | default('') }}"
```

---

## Encrypt Local Bootstrap Secrets (`vault.yml`)

Create `iac/ansible/inventory/nonprod/group_vars/all/vault.yml` (gitignored) with only the Infisical connection info and SSH public key.

:::note Encrypt Before Committing

If you ever commit `vault.yml`, encrypt it with `ansible-vault encrypt`. Keep runtime application and registry credentials in Infisical rather than in `vault.yml`.

:::

Input:

```yaml
vault_infisical_host: "<INFISICAL_URL>"
vault_infisical_client_id: "<CLIENT_ID>"
vault_infisical_client_secret: "<CLIENT_SECRET>"
vault_common_admin_ssh_pubkey: "ssh-ed25519 AAAA... devsecops@lab"
```

---

## Test Infisical Connectivity & Secret Fetch

Verify Infisical API is reachable from both host and K3s node, and test `infisical_fetch`.

Input:

```bash
ansible-playbook -i inventory/shared -i inventory/nonprod plays/test_infisical_fetch.yml
```

Output:

```text
TASK [infisical_fetch : Infisical | Autentikasi via Universal Auth (Login)] ****
ok: [k3s-master-01 -> localhost]

TASK [infisical_fetch : Infisical | Ambil raw secrets dari Project Infrastructure] ***
ok: [k3s-master-01 -> localhost]

TASK [infisical_fetch : Infisical | Tampilkan ringkasan keys yang berhasil ditarik] ***
ok: [k3s-master-01] => {
    "msg": [
        "SUCCESS: Berhasil menarik 19 secret dari Infisical (Workspace: a175c5bb-97c1-45c7-878c-599908385126, Env: iac)",
        "Daftar keys: ['ARGOCD_GITOPS_REPO_PASSWORD', 'ARGOCD_GITOPS_REPO_USERNAME', 'GITLAB_DEMO_APP_RUNNER_TOKEN', 'HARBOR_ADMIN_PASSWORD', 'HARBOR_DB_PASSWORD', 'HARBOR_PASSWORD', 'HARBOR_USERNAME', 'INFISICAL_OPERATOR_CLIENT_ID', 'INFISICAL_OPERATOR_CLIENT_SECRET', 'VAULT_ARGOCD_GITOPS_REPO_PASSWORD', 'VAULT_ARGOCD_GITOPS_REPO_USERNAME', 'VAULT_GITLAB_DEMO_APP_RUNNER_TOKEN', 'vault_gitlab_runner_token', 'VAULT_HARBOR_PASSWORD', 'VAULT_HARBOR_USERNAME', 'vault_infisical_demo_app_client_id', 'vault_infisical_demo_app_client_secret', 'VAULT_INFISICAL_OPERATOR_CLIENT_ID', 'VAULT_INFISICAL_OPERATOR_CLIENT_SECRET']"
    ]
}
```

:::note Key Name Aliases

`vars.yml` reads the canonical `VAULT_*` keys first and falls back to older non-prefixed keys (`HARBOR_USERNAME`, `ARGOCD_GITOPS_REPO_USERNAME`) if your Infisical workspace still carries legacy aliases from earlier runs.

:::
