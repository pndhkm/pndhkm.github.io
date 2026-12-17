---
sidebar_position: 3
---

# SCA & Container Image Scanning

Penjelasan satu per satu dua template Software Composition Analysis (SCA) menggunakan Trivy `0.76.2`: pemindaian dependensi source (`trivy-dependency.yml`) sebelum build, serta pemindaian image container & generasi SBOM (`trivy-image.yml`) sebelum push ke Harbor.

---

## 1. Dependency Vulnerability Scan (`templates/sca/trivy-dependency.yml`)

### Maksud File

Menjalankan job `dependency_check` di stage `sca` dengan image `harbor.lab.local/dockerhub/aquasec/trivy:0.76.2`. Memakai `.trivy-cache/` sebagai cache database CVE, Trivy memindai seluruh workspace source repository (`trivy fs ... .`) dalam 3 format sekaligus pada branch `dev`, `master`, dan `main`:

```yaml
dependency_check:
  stage: sca
  image:
    name: harbor.lab.local/dockerhub/aquasec/trivy:0.76.2
    entrypoint: [""]
  cache:
    key: "trivy-db-cache"
    paths:
      - .trivy-cache/
  script:
    - trivy fs --no-progress --cache-dir .trivy-cache --severity HIGH,CRITICAL . || true
    - trivy fs --no-progress --cache-dir .trivy-cache --format template --template "@/contrib/gitlab.tpl" --output gl-dependency-scanning-report.json . || true
    - trivy fs --no-progress --cache-dir .trivy-cache --format json --output trivy-dependency-raw.json . || true
  artifacts:
    when: always
    paths:
      - gl-dependency-scanning-report.json
      - trivy-dependency-raw.json
    reports:
      dependency_scanning: gl-dependency-scanning-report.json
  allow_failure: true
```

### Output

1. Tabel console log runner (hanya severity `HIGH` dan `CRITICAL` pada lockfile/manifest seperti `package-lock.json` atau `composer.lock`):

```text
$ trivy fs --no-progress --cache-dir .trivy-cache --severity HIGH,CRITICAL . || true
INFO [vulndb] Downloading vulnerability DB...
INFO [vulndb] Artifact successfully downloaded repo="mirror.gcr.io/aquasec/trivy-db:2"
INFO [report] No issues detected with scanner(s). scanners=[secret]
Report Summary: Target=- Type=- Vulnerabilities=- Secrets=-
```

![GitLab dependency_check job downloading Trivy DB and scanning filesystem](/img/labs/devsecops/ci-job-dependency-check.jpg)

2. Dua file artifact JSON:
   - `gl-dependency-scanning-report.json`: dirender ke tab `Security` pada UI GitLab Pipeline/Vulnerability Report.
   - `trivy-dependency-raw.json`: diparsing oleh `wiki-critical-notify` untuk merangkum tabel temuan ke GitLab Wiki.

### Kenapa Scan Ini Dilakukan

Aplikasi modern umumnya terdiri dari lebih banyak kode library pihak ketiga (npm/Composer/pip/Go module) dibanding kode yang ditulis sendiri. `trivy fs` menangkap CVE pada library dependensi dan file konfigurasi IaC sebelum `build-image` menyalin file-file tersebut ke dalam container. Menaruhnya sebelum `build` mempercepat feedback ke developer tanpa menunggu proses Docker build selesai.

---

## 2. Container Image Scan & SBOM (`templates/sca/trivy-image.yml`)

### Maksud File

Menjalankan job `image_scan` di stage `sca-image` menggunakan `aquasec/trivy:0.76.2` dengan dua mode eksekusi otomatis:

- Mode Branch (`dev`, `master`, `main`): mengambil artifact `image.tar.gz` langsung dari job `build-image` (`needs: [build-image]`), lalu memindai file tar lokal (`--input image.tar.gz`) sebelum `push-image` mengunggahnya ke Harbor.
- Mode Git Tag (`vX.Y.Z`): karena Git Tag tidak melakukan rebuild, `image_scan` menarik dan memindai langsung image `$IMAGE_NAME:main` di Harbor dengan CVE DB Trivy terbaru.

Pada setiap eksekusi, skrip menjalankan 4 langkah:

```bash
# [1/4] Ringkasan CVE HIGH & CRITICAL ke console log
trivy image --no-progress --cache-dir .trivy-cache --severity HIGH,CRITICAL --input image.tar.gz || true
# [2/4] Format laporan GitLab Container Scanning UI
trivy image --no-progress --cache-dir .trivy-cache --format template --template "@/contrib/gitlab.tpl" --input image.tar.gz --output gl-container-scanning-report.json || true
# [3/4] Format JSON native untuk Wiki, Issues, Jira, dan Planner
trivy image --no-progress --cache-dir .trivy-cache --format json --input image.tar.gz --output trivy-image-raw.json || true
# [4/4] Software Bill of Materials format CycloneDX 1.6
trivy image --no-progress --cache-dir .trivy-cache --format cyclonedx --input image.tar.gz --output sbom.cdx.json || true
```

(Jika Trivy `0.76.2` menghasilkan CycloneDX `specVersion` `1.7`, skrip menurunkannya ke `1.6` via `sed` agar kompatibel dengan parser/dashboard hilir).

### Output

1. Ringkasan paket rentan pada OS layer (`alpine 3.24.3`, 19 paket) dan runtime binary (`node-pkg`) ke log console:

```text
=== [3/4] Generating Raw JSON Report ===
INFO [vuln] Vulnerability scanning is enabled
INFO Detected OS family="alpine" version="3.24.3"
INFO [alpine] Detecting vulnerabilities... os_version="3.24" repository="3.24" pkg_num=19
INFO [node-pkg] Detecting vulnerabilities...
=== [4/4] Generating CycloneDX SBOM ===
Creating cache trivy-db-cache-protected...
```

![GitLab image_scan job scanning container image and saving CycloneDX SBOM](/img/labs/devsecops/ci-job-image-scan.png)

2. Tiga file artifact JSON:
   - `gl-container-scanning-report.json`: ditampilkan sebagai laporan `container_scanning` di GitLab.
   - `trivy-image-raw.json`: sumber data untuk job notifikasi Wiki, GitLab Issues, Jira, dan Planner.
   - `sbom.cdx.json`: inventaris lengkap komponen paket/library beserta `purl` berstandar CycloneDX 1.6.

### Kenapa Scan Ini Dilakukan

`trivy fs` hanya melihat kode aplikasi, sedangkan image container membawa OS userland (`apk`, `openssl`, `musl`, `busybox`, `nginx`, binary Node/PHP) yang sering memiliki CVE tersendiri. Memindai `image.tar.gz` di stage `sca-image` memastikan setiap CVE di layer OS maupun aplikasi tercatat dan SBOM (`sbom.cdx.json`) tersedia sebelum image masuk Harbor. Sementara itu, re-scan `:main` pada Git Tag mencegah CVE yang baru dipublikasikan setelah merge lolos ke rilis production tanpa peringatan.
