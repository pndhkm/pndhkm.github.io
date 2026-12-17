---
sidebar_position: 5
---

# DAST, Performance, VA & Notifications

Penjelasan template tahap lanjut (aktif saat `ENABLE_DAST`, `ENABLE_PERF`, `ENABLE_OPENVAS`, atau `ENABLE_*_NOTIFY` diaktifkan pada group/project Variables), mencakup Dynamic Security Testing, Load Testing, Infrastructure VA, dan sinkronisasi laporan otomatis.

---

## 1. DAST Web & API Scan (`templates/dast/zap.yml`)

### Maksud File

Menjalankan job `dast-scan` secara manual pada branch `master`/`main` dan Git Tag setelah `push-image` selesai (`needs: [push-image]`) memakai `harbor.lab.local/dockerhub/zaproxy/zap-stable:2.16.0`. Skrip merakit URL target dari `DAST_TARGET_URL` (atau `BASE_DOMAIN`), menginjeksi Bearer token otomatis jika `DAST_AUTH_TOKEN` / `DAST_AUTH_USER` diset, lalu menjalankan `zap-baseline.py -m 10`.

### Output

Artifact HTML (`zap-report.html`) dan laporan GitLab DAST JSON (`gl-dast-report.json`) dengan masa simpan 7 hari.

### Kenapa Dilakukan

SAST (Semgrep/SonarQube) hanya membaca kode statis dan tidak melihat header HTTP Nginx, cookie flags (`HttpOnly`, `Secure`), CSP, redirect TLS, atau perilaku otorisasi saat runtime. OWASP ZAP menguji endpoint aplikasi yang sudah hidup di environment staging/production layaknya penyerang eksternal.

---

## 2. Performance Load Testing (`templates/perf/k6-load.yml`)

### Maksud File

Menjalankan job `perf-k6-load` di stage `performance` memakai Golden Base Image `harbor.lab.local/golden-images/k6:0.54.0` pada `TARGET_URL` (default `http://staging.demo.lab.local`). Skrip mengunduh skenario `k6/` dari repo `ci-templates`, menembak beban ke target, lalu mengkueri Prometheus (`PROM_URL`) untuk mencatat penggunaan CPU/RAM/replikasi pod selama tes beban.

### Output

Folder hasil `results/` dan laporan HTML `load-report.html` yang berisi metrik latensi p95, error rate, throughput, serta korelasi scaling pod dari Prometheus.

### Kenapa Dilakukan

Perubahan kode atau query database baru bisa lolos seluruh uji keamanan namun membuat latensi melonjak atau pod OOM saat beban tinggi. Menguji performa otomatis pasca-push ke staging memvalidasi batas `resources.limits` dan threshold HPA sebelum rilis ke production.

---

## 3. Vulnerability Assessment (`templates/va/openvas.yml` & `report.yml`)

### Maksud File

- `templates/va/openvas.yml` (`va_openvas`): menggunakan `harbor.lab.local/golden-images/python:3.11-paramiko`, masuk lewat SSH ke host OpenVAS dan memicu task scan Greenbone (`OPENVAS_TASK_ID`) via socket `/var/lib/docker/volumes/greenbone_gvmd_socket_vol/_data/gvmd.sock`.
- `templates/va/report.yml` (`va_openvas_report`): mengekstrak laporan hasil task OpenVAS terakhir dalam format XML, PDF, TXT, serta `openvas-report.json`.

### Output

Artifact laporan VA infrastruktur (`openvas-report.json`, `openvas_scan_report.xml`, `.pdf`, `.txt`).

### Kenapa Dilakukan

Melengkapi pemindaian layer container (`trivy-image`) dengan asesmen level jaringan/host: mendeteksi port terbuka tidak perlu, cipher TLS lemah di load balancer, serta celah service sistem pada target VM.

---

## 4. Reporting & Issue Sync (`templates/notify/*.yml`)

Kelompok template di stage `notify` membaca artifact JSON mentah (`trivy-image-raw.json`, `trivy-dependency-raw.json`, `sbom.cdx.json`, hasil SonarQube, k6, OpenVAS, ZAP) menggunakan `harbor.lab.local/golden-images/ci-helper:3.22.8` (Alpine + `curl` + `jq`) dan menyalurkannya ke sistem kolaborasi:

| Template | Sumber Data | Tujuan Output | Kenapa Dilakukan |
| --- | --- | --- | --- |
| `wiki-critical.yml` | `trivy-image-raw.json`, `trivy-dependency-raw.json` | GitLab Wiki `Critical-Vulnerabilities` | Menyediakan daftar tabel CVE lintas pipeline yang mudah dibaca tanpa mengunduh artifact JSON tiap run |
| `wiki-sbom.yml` | `sbom.cdx.json` | GitLab Wiki `SBOM-<APP_NAME>` | Mencatat tabel inventaris paket, versi, dan `purl` per aplikasi untuk audit lisensi & supply-chain |
| `wiki-sonar.yml`, `wiki-dast.yml`, `wiki-k6.yml`, `wiki-openvas.yml` | Laporan tool terkait | Halaman Wiki per domain | Memusatkan hasil QA, DAST, performa, dan VA di satu portal proyek |
| `wiki-issue-creation.yml` | Trivy, SonarQube, OpenVAS | GitLab Issues | Auto-create, deduplikasi, dan auto-close issue saat kerentanan tertambal |
| `jira-*-issue-creation.yml` | Trivy, SonarQube, k6 | Jira Cloud (Epic -> Task) | Membuat task tindak lanjut satu kali (`create once`) agar status manual tim di Jira tidak tertimpa run berikutnya |
| `planner-*-issue-creation.yml` | Trivy, SonarQube, k6 | Microsoft Planner (webhook) | Mengirim task remediasi ke bucket `Container Scan`, `SonarQube`, dan `Performance` |

Contoh output job `wiki-critical-notify` yang membaca artifact dari `dependency_check` (`0` temuan) dan `image_scan` (`74` temuan container layer pada image `demo-backend`):

```text
Checking for CRITICAL & HIGH vulnerabilities to publish to GitLab Wiki...
Found report: trivy-image-raw.json
Found report: trivy-dependency-raw.json
Processing trivy-image-raw.json (total vulnerabilities: 74)
Found 74 vulnerabilities (Critical/High/Medium/Low) in trivy-image-raw.json
Processing trivy-dependency-raw.json (total vulnerabilities: 0)
No vulnerabilities found in trivy-dependency-raw.json
Vulnerabilities detected! Publishing to GitLab Wiki...
GITLAB_WIKI_TOKEN variable is not set. Skipping Wiki API push.
Job succeeded
```

![GitLab wiki-critical-notify job summarizing 74 Trivy image vulnerabilities](/img/labs/devsecops/ci-job-wiki-critical-notify.jpg)
