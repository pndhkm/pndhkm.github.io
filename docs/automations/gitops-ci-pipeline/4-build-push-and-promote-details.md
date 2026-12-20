# Build, Push & Promote Technical Details

The `build` and `push` stages in `dso/ci-templates` live in `templates/build/build.yml` and `templates/build/push.yml`, running on the configured GitLab Runner tag with `<HARBOR_HOST>/dockerhub/docker:29.10.0-cli`.

## 1. Resolving `BASE_VERSION`

Both `build-image` and `push-image` resolve `BASE_VERSION` (`major.minor`) from the application repository:

1. Read `package.json` (`"version"` field).
2. If absent or empty, read `composer.json` (`"version"` field).
3. Strip any leading `v` and extract `major.minor` (`cut -d '.' -f 1,2`).
4. If neither file defines a version, fall back to `0.1`.

Generated image version formats:

- `main`/`master` branch: `v<BASE_VERSION>.<CI_PIPELINE_IID>-rc`
- `dev` branch: `v<BASE_VERSION>.<CI_PIPELINE_IID>-dev`

## 2. Docker CLI 29+ Authentication (`DOCKER_AUTH_CONFIG`)

In `build.yml` and `push.yml`, GitLab Runner uses `DOCKER_AUTH_CONFIG` to pull the job image (`docker:29.10.0-cli`). However, Docker CLI `>= 29` reads `DOCKER_AUTH_CONFIG` inside the job container and rejects inline `username`/`password` entries.

`before_script` clears the inherited variable and authenticates explicitly:

```bash
unset DOCKER_AUTH_CONFIG
echo "$HARBOR_PASSWORD" | docker login $HARBOR_HOST -u "$HARBOR_USERNAME" --password-stdin
```

## 3. Build & Artifact Transfer (`build-image` -> `push-image`)

- `build-image` enables `DOCKER_BUILDKIT=1` with `--build-arg BUILDKIT_INLINE_CACHE=1` and `--cache-from` referencing `:master` / `:main` (plus `:dev` on dev builds).
- The image is exported to `image.tar.gz` (`docker save ... | gzip -1 > image.tar.gz`) with `set -o pipefail` so any `docker save` failure aborts the job.
- `image.tar.gz` expires after 2 hours and is passed as an artifact to `image_scan` (Trivy) and `push-image`.
- `push-image` pushes to Harbor only after `build-image` and `image_scan` (when Trivy is enabled) succeed.

## 4. Immutable Promote (`promote-image`)

The `promote-image` job triggers on Git Tags matching `^v?[0-9]+\.[0-9]+\.[0-9]+$` (`v1.4.0` or `1.4.0` normalizes to `v1.4.0`):

1. Waits for `image_scan` to pass without downloading `image.tar.gz`.
2. Pulls `$IMAGE_NAME:main` directly from Harbor (falls back to `:master` if `:main` is absent).
3. Prints the promoted image digest (`RepoDigests`).
4. Tags the image as `$IMAGE_NAME:$VERSION` and pushes to Harbor without running `docker build` again.
