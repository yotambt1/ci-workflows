# ci-workflows

[![self-test](https://github.com/yotambt1/ci-workflows/actions/workflows/self-test.yml/badge.svg)](https://github.com/yotambt1/ci-workflows/actions/workflows/self-test.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-blue)

Reusable GitHub Actions workflows, so every repo gets the same CI and supply-chain security without copy-pasting YAML. They're tested on every push: `self-test.yml` runs each workflow against a small example app in [`example/`](example/), and actionlint checks them all.

| Workflow | What it does |
|---|---|
| [`python-ci.yml`](.github/workflows/python-ci.yml) | ruff (inline PR annotations), pytest with a coverage gate, coverage artifact |
| [`docker.yml`](.github/workflows/docker.yml) | Build with layer cache → **Trivy** scan (fails on HIGH/CRITICAL with a fix available) → **SBOM** (SPDX). On the default branch it also pushes to GHCR, **signs with cosign** (keyless, via GitHub OIDC, so there are no keys to manage), attaches **build provenance** and uploads the scan to the Security tab |
| [`terraform.yml`](.github/workflows/terraform.yml) | fmt, validate, `terraform test`, TFLint, Checkov |
| [`helm.yml`](.github/workflows/helm.yml) | helm lint, render with each values file, kubeconform against a chosen Kubernetes version |

## Use it from another repo

```yaml
# .github/workflows/ci.yml in your repo
on: [push, pull_request]

jobs:
  test:
    uses: yotambt1/ci-workflows/.github/workflows/python-ci.yml@main
    with:
      working-directory: app
      min-coverage: 80

  image:
    needs: test
    uses: yotambt1/ci-workflows/.github/workflows/docker.yml@main
    permissions: { contents: read, packages: write, id-token: write, attestations: write, security-events: write }
    with:
      context: app
      push: ${{ github.ref == 'refs/heads/main' }}
```

Pin to a tag or commit SHA instead of `@main` for anything important.

## Verify a published image

```bash
cosign verify ghcr.io/yotambt1/ci-workflows-example:main \
  --certificate-identity-regexp 'https://github.com/yotambt1/ci-workflows/' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com

gh attestation verify oci://ghcr.io/yotambt1/ci-workflows-example:main --owner yotambt1
```

## Design choices
- **Least privilege:** every workflow defaults to `contents: read`. Only the docker job asks for package, OIDC and attestation rights, and the caller has to grant them explicitly.
- **Scan before push:** the image is built and scanned locally, and it's pushed only if the scan passes, so a vulnerable image never reaches the registry.
- **Same checks everywhere:** a team that fixes a check here fixes it for every repo using the workflow.

## Layout
```
.github/workflows/   the reusable workflows + self-test.yml
example/app/         Python service + tests + Dockerfile
example/chart/       Helm chart with two values files
example/terraform/   provider-free Terraform with tests
```
