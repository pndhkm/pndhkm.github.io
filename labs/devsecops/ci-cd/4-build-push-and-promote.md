---
sidebar_position: 4
---

# Build, Push & Immutable Promote

Penjelasan file `build.yml` dan `push.yml` yang menangani kompilasi image container, penyimpanan sementara sebagai artifact `image.tar.gz`, distribusi tag per environment (`dev`, `main`, commit SHA), serta promosi immutable ke tag produksi (`vX.Y.Z`).

---

## 1. Build Image & Export Tarball (`templates/build/build.yml`)

### Maksud File

Menjalankan job `build-image` di stage `build` dengan image `harbor.lab.local/dockerhub/docker:29.10.0-cli` (`DOCKER_BUILDKIT=1`, socket Docker host dari runner). Job ini mensyaratkan (`needs:`) `sast-secretleak` dan `dependency_check` selesai terlebih dahulu.

Sebelum `docker build`, skrip melakukan:

1. `unset DOCKER_AUTH_CONFIG` lalu `echo "$HARBOR_PASSWORD" | docker login ... --password-stdin` (karena Docker CLI >= 29 menolak format nested `DOCKER_AUTH_CONFIG` yang dipakai runner saat pull image job).
2. Ekstrak versi `major.minor` dari `package.json` atau `composer.json` (default `0.1` bila tidak ada).
3. Memberi tag dan mengekspor tarball `image.tar.gz` (`expire_in: 2 hours`) dengan pembagian branch:
   - `main` / `master`: build tag `v<base>.<IID>-rc`, `:master`, `:main`, dan `:<short_sha>`.
   - `dev`: build tag `v<base>.<IID>-dev` dan `:dev`.

```bash
VERSION="v${BASE_VERSION}.${CI_PIPELINE_IID}-dev"
docker build --build-arg BUILDKIT_INLINE_CACHE=1 --cache-from $IMAGE_NAME:dev --cache-from $IMAGE_NAME:master --cache-from $IMAGE_NAME:main -t $IMAGE_NAME:$VERSION -t $IMAGE_NAME:dev .
docker save $IMAGE_NAME:$VERSION $IMAGE_NAME:dev | gzip -1 > image.tar.gz
```

Job `build-image` tidak berjalan pada Git Tag.

### Output

1. Console BuildKit tagging image dan ekspor tarball terkompresi `image.tar.gz` (`expire_in: 2 hours`) ke job `image_scan` dan `push-image`:

```text
#13 naming to [MASKED]/[MASKED]/demo-backend:v0.1.1-dev done
#13 naming to [MASKED]/[MASKED]/demo-backend:dev done
#13 DONE 0.7s
Uploading artifacts...
image.tar.gz: found 1 matching artifact files and directories
```

![GitLab build-image job tagging v0.1.1-dev and dev with BuildKit and exporting image.tar.gz](/img/labs/devsecops/ci-job-build-image.png)

### Kenapa Stage Ini Dilakukan

Menahan image dalam bentuk artifact `image.tar.gz` terlebih dahulu memungkinkan `image_scan` memeriksa layer image sebelum tag terpublikasi ke Harbor. Jika `sast-secretleak` gagal menemukan token bocor, `needs:` langsung membatalkan `build-image`. Penggunaan `set -o pipefail` memastikan pipeline langsung gagal bila `docker save` putus di tengah pipa ke `gzip`.

---

## 2. Push & Production Promote (`templates/build/push.yml`)

File ini mendefinisikan dua job terpisah di stage `push`:

### 2a. Job `push-image` (Branch `dev`, `master`, `main`)

#### Maksud File

Mengunduh artifact `image.tar.gz` dari `build-image` (serta menunggu `image_scan` selesai lewat `needs`), memuatnya ke Docker daemon runner (`docker load -i image.tar.gz`), lalu melakukan `docker push` seluruh tag yang dibuat pada tahap build ke `harbor.lab.local/$HARBOR_IMAGE_PROJECT/<app>`.

#### Output

Pada `dev`, dua tag (`v0.1.1-dev` dan `dev`) mengarah ke digest yang sama di Harbor dan siap dideteksi ArgoCD Image Updater (`v[0-9]+\.[0-9]+\.[0-9]+-dev`):

```text
v0.1.1-dev: digest: sha256:84c37f0f06f2ebe611ed33672aa880754e7323ab40cc25b56e67474a3e1cd461 size: 856
dev: digest: sha256:84c37f0f06f2ebe611ed33672aa880754e7323ab40cc25b56e67474a3e1cd461 size: 856
Job succeeded
```

![GitLab push-image job pushing v0.1.1-dev and dev digests to Harbor](/img/labs/devsecops/ci-job-push-image.jpg)

![Harbor demo-backend repository showing v0.1.1-dev and dev tags sharing sha256:84c37f0f](/img/labs/devsecops/harbor-demo-backend-tags.png)

Pada `main`/`master`, empat tag (`v<base>.<IID>-rc`, `master`, `main`, `<short_sha>`) terdorong ke Harbor.

#### Kenapa Dilakukan

Memisahkan `build` dan `push` dengan `sca-image` di antara keduanya menjamin pipeline telah menghasilkan laporan Trivy dan SBOM CycloneDX sebelum artefak tersedia di Harbor untuk ditarik oleh cluster K3s.

---

### 2b. Job `promote-image` (Git Tag `vX.Y.Z`)

#### Maksud File

Berjalan khusus ketika developer membuat Git Tag semantik (`v1.0.0` atau `1.0.0`). Alih-alih membangun ulang (`docker build`), `promote-image` menarik `$IMAGE_NAME:main` (atau `:master`) yang sudah teruji di staging, mencetak SHA digest image sumber, lalu memberi tag versi rilis dan mendorongnya ke Harbor:

```bash
docker image inspect "$SOURCE" --format 'Promoting digest: {{index .RepoDigests 0}}'
docker tag "$SOURCE" "$IMAGE_NAME:$VERSION"
docker push "$IMAGE_NAME:$VERSION"
```

#### Output

```text
Promoting latest main/master image harbor.lab.local/demo-app/demo-backend:main -> harbor.lab.local/demo-app/demo-backend:v1.0.0 (no rebuild)
Promoting digest: harbor.lab.local/demo-app/demo-backend@sha256:...
```

#### Kenapa Dilakukan

Menjamin prinsip immutable artifact ("build once, promote many"). Jika release candidate telah diuji DAST/k6/QA di `staging`, mem-build ulang saat membuat Git Tag bisa menarik versi dependency npm/apk baru yang berbeda bit-nya. Dengan retag `:main -> vX.Y.Z`, image yang jalan di production dijamin memiliki SHA-256 digest yang persis sama dengan artefak yang lulus pengujian.
