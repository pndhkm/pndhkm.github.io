---
sidebar_position: 4
---

# Build, Push & Immutable Promote

File-by-file breakdown of `build.yml` and `push.yml` covering container image compilation, temporary `image.tar.gz` export, branch tag distribution (`dev`, `main`, commit SHA), and immutable digest promotion (`vX.Y.Z`).

---

## 1. Build Image & Export Tarball (`templates/build/build.yml`)

### Purpose

Runs `build-image` in stage `build` with `harbor.lab.local/dockerhub/docker:29.10.0-cli` (`DOCKER_BUILDKIT=1` backed by the runner Docker socket). It declares `needs:` on `sast-secretleak` and `dependency_check`.

Before running `docker build`, the job executes:

1. `unset DOCKER_AUTH_CONFIG` followed by `echo "$HARBOR_PASSWORD" | docker login $HARBOR_HOST -u "$HARBOR_USERNAME" --password-stdin` (Docker CLI >= 29 rejects runner-injected `username`/`password` auth JSON directly).
2. Reads `major.minor` from `package.json` or `composer.json` (defaults to `0.1`).
3. Tags and compresses the built image into `image.tar.gz` (`expire_in: 2 hours`):
   - `main` / `master`: tags `v<base>.<IID>-rc`, `:master`, `:main`, and `:<short_sha>`.
   - `dev`: tags `v<base>.<IID>-dev` and `:dev`.

```bash
VERSION="v${BASE_VERSION}.${CI_PIPELINE_IID}-dev"
docker build --build-arg BUILDKIT_INLINE_CACHE=1 --cache-from $IMAGE_NAME:dev --cache-from $IMAGE_NAME:master --cache-from $IMAGE_NAME:main -t $IMAGE_NAME:$VERSION -t $IMAGE_NAME:dev .
docker save $IMAGE_NAME:$VERSION $IMAGE_NAME:dev | gzip -1 > image.tar.gz
```

`build-image` is skipped on Git Tag pipelines.

### Output

Observed BuildKit output on `demo-backend` (`dev`):

```text
#13 naming to [MASKED]/[MASKED]/demo-backend:v0.1.1-dev done
#13 naming to [MASKED]/[MASKED]/demo-backend:dev done
#13 DONE 0.7s
Uploading artifacts...
image.tar.gz: found 1 matching artifact files and directories
```

![GitLab build-image job tagging v0.1.1-dev and dev with BuildKit and exporting image.tar.gz](/img/labs/devsecops/ci-job-build-image.png)

### Why It Runs

Exporting `image.tar.gz` holds the compiled image inside GitLab CI until `image_scan` inspects its OS and package layers. Because `sast-secretleak` (`allow_failure: false`) sits in `needs:`, leaked credentials abort the pipeline before any image build executes. `set -o pipefail` guarantees build failure if `docker save` errors before `gzip` finishes.

---

## 2. Push & Production Promote (`templates/build/push.yml`)

Defines two separate jobs in stage `push`:

### 2a. `push-image` (Branches `dev`, `master`, `main`)

#### Purpose

Downloads `image.tar.gz` from `build-image` (waiting for `image_scan` via `needs:`), loads the tarball with `docker load -i image.tar.gz`, and pushes all branch tags to `harbor.lab.local/$HARBOR_IMAGE_PROJECT/<app>`.

#### Output

On `dev`, Harbor receives both `v0.1.1-dev` and `dev` pointing to the same manifest digest (picked up automatically by ArgoCD Image Updater `^v.*-dev`):

```text
v0.1.1-dev: digest: sha256:84c37f0f06f2ebe611ed33672aa880754e7323ab40cc25b56e67474a3e1cd461 size: 856
dev: digest: sha256:84c37f0f06f2ebe611ed33672aa880754e7323ab40cc25b56e67474a3e1cd461 size: 856
Job succeeded
```

![GitLab push-image job pushing v0.1.1-dev and dev digests to Harbor](/img/labs/devsecops/ci-job-push-image.jpg)

![Harbor demo-backend repository showing v0.1.1-dev and dev tags sharing sha256:84c37f0f](/img/labs/devsecops/harbor-demo-backend-tags.png)

On `main`/`master`, `push-image` publishes four tags: `v<base>.<IID>-rc`, `master`, `main`, and `<short_sha>`.

#### Why It Runs

Placing `sca-image` between `build-image` and `push-image` guarantees vulnerability reports and CycloneDX SBOM artifacts exist before any K3s workload can pull the tag from Harbor.

---

### 2b. `promote-image` (Git Tags `vX.Y.Z`)

#### Purpose

Runs only on semantic version Git Tags (`v1.0.0` or `1.0.0`). Instead of rebuilding the `Dockerfile`, `promote-image` pulls `$IMAGE_NAME:main` (falling back to `:master`), logs its SHA-256 repo digest, re-tags it as `$IMAGE_NAME:$VERSION`, and pushes to Harbor:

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

#### Why It Runs

Enforces immutable artifact promotion ("build once, promote many"). Re-running `docker build` during release tagging risks pulling newer upstream npm or Alpine packages that were never tested in staging. Retagging `:main` guarantees production runs the bit-identical digest already verified on staging.
