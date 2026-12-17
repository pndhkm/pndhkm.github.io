---
sidebar_position: 2
---

# Code Lint, Secret Scan & SAST

Penjelasan satu per satu seluruh file pada stage `code-lint`, `sast`, dan `sonarqube`, lengkap dengan aturan kustom (`rules/`), output artefak laporan, dan alasan keamanannya.

---

## 1. Secret Detection (`templates/sast/secretleak.yml`)

### Maksud File

Menjalankan job `sast-secretleak` di stage `sast` menggunakan container `harbor.lab.local/dockerhub/zricethezav/gitleaks:v8.30.1`. Gitleaks memindai langsung direktori checkout GitLab (`$CI_PROJECT_DIR`, `GIT_DEPTH: "1"`) memakai flag `--verbose --redact` pada branch `dev`, `master`, `main`, serta setiap Merge Request:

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

Aturan deteksi tambahan di `rules/gitleaks/gitleaks.toml` (`useDefault = true`) melengkapi rule bawaan Gitleaks dengan pola khusus lab dan aplikasi:

| Rule ID | Severity | Pola yang Dideteksi |
| --- | --- | --- |
| `org-internal-secret-token` | `CRITICAL` | Prefix key internal `lab_*`, `demo-app_*`, `aclc_*`, `auth_*` |
| `harbor-robot-account-secret` | `CRITICAL` | Kredensial literal `robot$<name>:<secret>` |
| `database-connection-uri-credentials` | `HIGH` | URI DB dengan password plaintext (`postgres://user:pass@host`) |
| `hardcoded-jwt-signing-secret` | `HIGH` | Konstanta `JWT_SECRET` / `jwt_key` |
| `argocd-auth-token-leak` | `CRITICAL` | Token JWT ArgoCD (`eyJ...`) yang di-hardcode |
| `unencrypted-private-key-block` | `CRITICAL` | Header `BEGIN RSA/OPENSSH/EC/PGP PRIVATE KEY` |

### Output

Job menghasilkan file artifact `gl-secret-detection-report.json` (`reports: secret_detection`) yang dibaca oleh GitLab. Nilai secret disamarkan oleh `--redact` agar tidak tampil di log runner CI. Jika bersih, exit code `0`; jika ada satu temuan, exit code `1` dan job gagal.

Contoh output job `sast-secretleak` pada `demo-backend` (`dev`):

```text
$ gitleaks dir "$CI_PROJECT_DIR" --verbose --redact --report-format=json --report-path=gl-secret-detection-report.json
9:57AM INF scanned ~7180 bytes (7.18 KB) in 104ms
9:57AM INF no leaks found
gl-secret-detection-report.json: found 1 matching artifact files and directories
Job succeeded
```

![GitLab sast-secretleak job log passing Gitleaks check and uploading gl-secret-detection-report.json](/img/labs/devsecops/ci-job-sast-secretleak.jpg)

### Kenapa Scan Ini Dilakukan

`sast-secretleak` diset `allow_failure: false` dan direferensikan oleh `needs:` pada job `build-image`. Jika pengembang tanpa sengaja melakukan commit API key, password Infisical, token robot Harbor, atau SSH private key, pipeline langsung berhenti sebelum `docker build`. Sekali secret masuk ke layer image container, menghapusnya pada layer Dockerfile berikutnya tidak menghilangkan secret tersebut dari history layer registry.

---

## 2. SAST Code Security (`templates/sast/semgrep.yml`)

### Maksud File

Menjalankan job `sast-semgrep-scan` menggunakan `harbor.lab.local/dockerhub/semgrep/semgrep:1.187.0` pada MR serta branch `master`/`main` (dengan caching ruleset di `.semgrep-cache/`), lalu merangkum temuan JSON langsung ke console runner via Python:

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

Selain ruleset standar `--config=auto`, repo `ci-templates` menyediakan custom ruleset di `rules/semgrep/`:

- `docker/dockerfile-security.yml`: mendeteksi `Dockerfile` tanpa `USER <non-root>` (`CWE-250`) dan penggunaan base tag `:latest` (`CWE-1035`).
- `javascript/nodejs-security.yml`: mendeteksi concatenation raw SQL (`CWE-89`), penggunaan `eval()`/`child_process.exec` (`CWE-94`), CORS `origin: "*"` + `credentials: true` (`CWE-942`), dan hash lemah `md5`/`sha1` (`CWE-328`).
- `javascript/frontend-security.yml`: mendeteksi `dangerouslySetInnerHTML`/`innerHTML` (`CWE-79`), token di `localStorage` (`CWE-922`), link `target="_blank"` tanpa `rel="noopener noreferrer"` (`CWE-1022`), serta endpoint API `http://` cleartext (`CWE-319`).

### Output

Menghasilkan `gl-sast-report.json` (`reports: sast`) serta ringkasan console yang dicetak blok Python di `semgrep.yml`:

```text
 Semgrep SAST scan passed clean! No vulnerabilities found.
```

Jika ditemukan celah keamanan, skrip mencetak daftar terformat:

```text
 Semgrep detected <N> vulnerability finding(s):
  - [ERROR] server.js:42 -> nodejs-raw-sql-concatenation
```

### Kenapa Scan Ini Dilakukan

Gitleaks hanya mencari kredensial bocor, bukan bug logika keamanan. Semgrep memindai AST (Abstract Syntax Tree) kode sumber tanpa perlu menjalankan aplikasi, sehingga celah injeksi (SQLi, RCE, XSS), konfigurasi CORS permisif, dan Dockerfile yang masih berjalan sebagai `root` tertangkap sebelum aplikasi masuk tahap build dan deploy.

---

## 3. Code & Syntax Linting (`templates/code-lint/lint.yml`)

### Maksud File

Berisi empat job berdasar deteksi file proyek di stage `code-lint` (aktif di `master`/`main` bila file konfigurasi/ekosistem terkait ada):

- `lint-nodejs`: menggunakan `harbor.lab.local/dockerhub/node:24.22.1-alpine`, menjalankan `npm ci --prefer-offline && npm run lint` jika `package.json` memiliki script `"lint"` serta file ESLint.
- `lint-composer`: menggunakan `harbor.lab.local/dockerhub/composer:2`, menjalankan `composer validate --no-check-all --strict` (`allow_failure: false`) jika `composer.json` ada.
- `lint-php`: menggunakan `harbor.lab.local/dockerhub/php:8.3-cli-alpine`, melakukan loop `php -l` untuk setiap file `.php`.
- `pint-php`: menggunakan `harbor.lab.local/golden-images/php-pint:1.25.1`, memeriksa gaya kode Laravel dengan `pint --test` (dan `./vendor/bin/phpcs` bila tersedia).

### Output

Untuk `lint-php`, runner mencetak ringkasan file yang diperiksa:

```text
========================================
PHP syntax check summary
========================================
Files checked : 24
Files with errors : 0
========================================
PHP syntax check passed clean!
```

### Kenapa Dilakukan

Menangkap error sintaks (`php -l`, `node --check`), manifest `composer.json` korup, dan pelanggaran standar penulisan di stage paling awal agar runner tidak membuang resource dan waktu menjalankan SAST/Docker build terhadap kode yang gagal parse.

---

## 4. Commit Message Lint (`templates/code-lint/commitlint.yml`)

### Maksud File

Menjalankan job `lint-commit` khusus pada `merge_request_event` menggunakan `node:24.22.1-alpine` dan aturan Conventional Commits dari `rules/commitlint/.commitlintrc.yaml` (`feat:`, `fix:`, `sec:`, `docs:`, `ci:`, dll.) pada rentang `$CI_MERGE_REQUEST_DIFF_BASE_SHA..$CI_COMMIT_SHA` (`allow_failure: false`).

### Output

Daftar commit MR beserta hasil validasi header dan length dari `@commitlint/cli`; exit code non-zero memblokir tombol Merge jika ada pesan commit di luar format standar.

### Kenapa Dilakukan

Menjaga audit trail Git tetap terstruktur agar changelog rilis, korelasi commit dengan incident keamanan (`sec:`), dan otomasi versi semantik berjalan konsisten across service. (Saat akses `registry.npmjs.org` dari `deploy-lab` dibatasi/offline, template ini dapat dinonaktifkan dari preset dengan `ENABLE_COMMITLINT: "false"`).

---

## 5. Static Code Quality (`templates/sast/sonarqube.yml`)

### Maksud File

Menjalankan job `sonarqube-check` memakai `harbor.lab.local/dockerhub/sonarsource/sonar-scanner-cli:5`. Template mengunduh Node.js 20 musl (untuk analisis JS/TS), membuat/memilih Quality Gate `qg-<APP_NAME>` via SonarQube API, mengecualikan direktori build (`vendor/**`, `node_modules/**`, `.trivy-cache/**`, `.sonar/**`), lalu memanggil `sonar-scanner` dengan `-Dsonar.qualitygate.wait=true`.

### Output

```text
ANALYSIS SUCCESSFUL, you can find the results at: <SONAR_HOST_URL>/dashboard?id=<PROJECT_KEY>
QUALITY GATE STATUS: PASSED
```

### Kenapa Scan Ini Dilakukan

Melengkapi Semgrep dengan analisis antar-file jangka panjang: mendeteksi duplikasi kode, kompleksitas kognitif tinggi, code smell, bug null-dereference, dan Security Hotspots, serta menegakkan Quality Gate terukur sebelum artefak dianggap layak naik ke rilis utama.
