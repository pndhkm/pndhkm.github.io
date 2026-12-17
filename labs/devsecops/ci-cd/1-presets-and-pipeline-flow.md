---
sidebar_position: 1
---

# Presets & Pipeline Architecture

Application repositories (`demo-backend`, `demo-frontend`) store zero `.gitlab-ci.yml` files locally. GitLab loads a centralized project entry file (`project/example-tribe/demo-app/demo-app.yml`) from `devsecops-paha/ci-templates`, which includes the standard pipeline preset (`templates/presets/devsecops.yml`) across 10 stages.

---

## 1. Entry Point (`project/example-tribe/demo-app/demo-app.yml`)

### Maksud File

Menjadi titik masuk tunggal (single entry point) untuk seluruh service dalam grup aplikasi `demo-app` (`demo-backend`, `demo-frontend`). Developer cukup mengarahkan `Settings -> CI/CD -> General pipelines -> CI/CD configuration file` ke file ini tanpa menyalin YAML pipeline ke masing-masing repo aplikasi:

```yaml
# Application : demo-app (Tribe: example-tribe)
# Shared by   : demo-app services
include:
  - local: '/templates/presets/devsecops.yml'
```

### Output

GitLab menggabungkan seluruh `stages`, `include` modular, dan `rules` dari `templates/presets/devsecops.yml` ke setiap push atau Merge Request pada `demo-backend` dan `demo-frontend`.

### Kenapa Dilakukan

Memisahkan kode aplikasi dari logika CI/CD mencegah developer memodifikasi atau mematikan security gate (`sast-secretleak`, `trivy-dependency`, `trivy-image`) melalui commit di repo aplikasi sendiri. Setiap pembaruan versi scanner atau hardening CI cukup diubah satu kali di repo `ci-templates`.

---

## 2. Preset Utama (`templates/presets/devsecops.yml`)

### Maksud File

Mendefinisikan urutan eksekusi 10 stage standar pipeline DevSecOps serta meng-include seluruh template modular per kategori (`code-lint`, `sast`, `sca`, `build`, `push`, `dast`, `perf`, `va`, `notify`):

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

:::info Switch Job Melalui CI/CD Variables (`ENABLE_*`)

Setiap job opsional memiliki rule `ENABLE_* == "false"` (misalnya `ENABLE_DAST`, `ENABLE_SONARQUBE`, `ENABLE_OPENVAS`, `ENABLE_PERF`, `ENABLE_JIRA_NOTIFY`, `ENABLE_PLANNER_NOTIFY`). Jika bernilai `"false"`, GitLab tidak sekadar me-skip job, melainkan tidak membuat job tersebut pada pipeline. Job `build-image`, `push-image`, dan `promote-image` tidak memiliki switch karena merupakan alur inti pengiriman artefak.

:::

### Output

Saat `demo-backend` di-push ke branch `dev` (dengan `ENABLE_DAST`, `ENABLE_SONARQUBE`, `ENABLE_OPENVAS`, `ENABLE_PERF` = `"false"`), pipeline otomatis merangkai 6 stage aktif:

```text
sast (sast-secretleak) -> sca (dependency_check) -> build (build-image) -> sca-image (image_scan) -> notify (wiki-*-notify) -> push (push-image)
```

![Passed 6-stage pipeline on demo-backend dev branch](/img/labs/devsecops/ci-pipeline-stages-dev.png)

### Kenapa Dilakukan

Urutan stage menegakkan prinsip shift-left dan defense in depth: kebocoran kredensial (`sast`) dan CVE library (`sca`) diperiksa sebelum Docker image dibangun (`build`), lalu tarball image dipindai (`sca-image`) sebelum di-push ke Harbor (`push`). Stage pasca-deploy (`dast-scan`, `performance`, `va`) baru berjalan sesudah image rilis.

---

## 3. Preset Spesifik & Builder Golden Images

| File Template | Target Penggunaan | Job yang Aktif | Kenapa Dipisahkan |
| --- | --- | --- | --- |
| `templates/presets/secretleak.yml` | Repo non-aplikasi (`iac`, config) | Hanya `sast-secretleak` (`sast`) | Mencegah commit token/private key di repo IaC tanpa butuh stage Docker build |
| `templates/presets/sonarqube.yml` | Repo legacy sebelum full pipeline | Hanya `sonarqube-check` (`dev`, `develop`, `dev-9.x`) | Mengukur utang teknis kode lebih awal tanpa memblokir deploy existing |
| `templates/presets/devsecops-fortify.yml` | Aplikasi enterprise dengan Fortify SSC + Nexus IQ | `verify`, `appsec`, `code-lint`, `build`, `sca-image`, `push`, `perf`, `va` | Mengintegrasikan AppSec gate terpusat tanpa menyentuh repo standar |
| `.gitlab-ci.yml` (`ci-templates`) | Repo `ci-templates` sendiri | `sast-secretleak` + `build-golden-images` (`parallel:matrix`) | Membangun 16 golden base image hardened ke `harbor.lab.local/golden-images/*` |
