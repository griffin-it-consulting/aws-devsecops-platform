# Validation procedure

Run `python -m devsecops validate --config profiles/enterprise.yaml --full --strict` with Terraform, Ruff, actionlint, Git Bash or Bash, Conftest and PowerShell 7 installed. This coverage includes the common features and policy checks. Terraform receives a scratch environment and runs init with backend disabled. Each test uses a mock AWS provider and a plan-only test run. Scanner gates are independent and strict mode fails on unavailable or failed gates.

Run `python -m devsecops scan --config profiles/enterprise.yaml --image platform-reference:test --strict` after building the example Docker image. For a cross-host check, use `--image-archive PATH` with a Docker-format archive of the candidate image. Run `python -m devsecops report --config profiles/enterprise.yaml` to create consolidated evidence. The exception register records dated decisions. It does not disable findings or change exit codes.

## Recorded results

| Date | Where | Result |
|---|---|---|
| 25 December 2026 | GitHub Actions, Linux and Windows | [Checks](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51781388035) passed: the same as on 24 December. `scripts/install.sh` also completed on a clean Ubuntu runner |
| 25 December 2026 | GitHub Actions, Linux | [Security gates](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51781388033) passed: the same as on 24 December. The sample container also started with a read-only filesystem, answered `/health` and stopped |
| 24 December 2026 | GitHub Actions, Linux and Windows | [Checks](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51613916069) passed: 12 Python tests, configuration, linting, Terraform mock tests and policy tests |
| 24 December 2026 | GitHub Actions, Linux | [Security gates](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51613916010) passed: the sample image was built and scanned, along with code, dependencies, secrets, Terraform and policies |
| 4 December 2026 | Windows, local | 26 checks passed, including 11 Python tests and six Terraform mock plans. Checkov recorded 131 passes, no failures and no skips |

## Not verified

- The plan, deployment, supply-chain, rollback, release and Scorecard workflows have no recorded runs. Keyless signing, provenance and ECR publication are therefore untested.
- Nothing has been deployed to AWS. Account permissions, ECS behavior and rollback need authorized acceptance.
- Scanner versions are pinned, but not their transitive Python dependencies. Vulnerability databases change, so results can vary over time.
