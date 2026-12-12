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
```

### `helm` environment

Synced into K3s secrets by the Infisical Secrets Operator (`harbor-registry-secret`).

Input:

```env
VAULT_HARBOR_USERNAME=robot$demo-ci
VAULT_HARBOR_PASSWORD=<CHANGE_ME>
```

---

## Encrypt Local Bootstrap Secrets (`vault.yml`)

Create `iac/ansible/inventory/nonprod/group_vars/all/vault.yml` (gitignored) with only the Infisical connection info and SSH public key.

Input:

```yaml
vault_infisical_host: "http://10.8.0.1:8080"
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
        "SUCCESS: Berhasil menarik 14 secret dari Infisical (Workspace: a175c5bb-97c1-45c7-878c-599908385126, Env: iac)",
        "Daftar keys: ['ARGOCD_GITOPS_REPO_PASSWORD', 'ARGOCD_GITOPS_REPO_USERNAME', 'HARBOR_ADMIN_PASSWORD', 'HARBOR_DB_PASSWORD', 'HARBOR_PASSWORD', 'HARBOR_USERNAME', 'INFISICAL_OPERATOR_CLIENT_ID', 'INFISICAL_OPERATOR_CLIENT_SECRET', 'VAULT_ARGOCD_GITOPS_REPO_PASSWORD', 'VAULT_ARGOCD_GITOPS_REPO_USERNAME', 'VAULT_HARBOR_PASSWORD', 'VAULT_HARBOR_USERNAME', 'VAULT_INFISICAL_OPERATOR_CLIENT_ID', 'VAULT_INFISICAL_OPERATOR_CLIENT_SECRET']"
    ]
}
```
