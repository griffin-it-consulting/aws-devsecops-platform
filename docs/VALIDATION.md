# Validation procedure

Run `python -m devsecops validate --config profiles/enterprise.yaml --full --strict` with Terraform, Ruff, actionlint, Git Bash or Bash, Conftest and PowerShell 7 installed. This coverage includes the common features and policy checks. Terraform receives a scratch environment and runs init with backend disabled. Each test uses a mock AWS provider and a plan-only test run. Scanner gates are independent and strict mode fails on unavailable or failed gates.

Run `python -m devsecops scan --config profiles/enterprise.yaml --image platform-reference:test --strict` after building the example Docker image. For a cross-host check, use `--image-archive PATH` with a Docker-format archive of the candidate image. Run `python -m devsecops report --config profiles/enterprise.yaml` to create consolidated evidence. The exception register records dated decisions. It does not disable findings or change exit codes.

## AWS test — 2026-12-26

Commit `9936fc5` was deployed with Terraform from AWS CloudShell in the author's own account, in us-east-1, then tested and deleted the same day. The test covered the workload component with the sample application and a temporary self-signed certificate. 43 resources were created and 43 deleted.

**Differences from the published code.** The test copy used local state and turned off the deletion protections so that everything could be removed. Auxiliary resources, such as the certificate, the log bucket, the firewall log group and the encryption key, were created by hand for the test.

| What was tested | Result |
| --- | --- |
| Service | One Fargate container running and healthy behind the load balancer |
| Encryption | HTTPS with TLS 1.3. Port 80 was closed |
| Web firewall | WAF blocked a simulated malicious request (403) and let the normal one through (200) |
| Image | The ECR scan finished with no findings |
| Removal | 43 resources created and 43 deleted, plus the auxiliary ones created by hand |

**Not tested in AWS**

- GitHub access to AWS (OIDC) and the bootstrap.
- The plan, deployment, publishing, rollback and release packaging workflows, which have no recorded runs. The test was launched by hand.
- Image signing and provenance.
- Returning to a previous version.
- A public certificate with its own domain.

Customer-managed KMS keys stayed scheduled for deletion for seven days, the minimum AWS allows. The cost of the test was not measured. [Screenshots](../README.md#tested-in-aws)

## Recorded results

| Date | Where | Result |
|---|---|---|
| 29 December 2026 | Windows, local | 17 Python tests, four Terraform mock tests of the bootstrap and the repository check passed, after changing the OIDC trust and the rollback. The other Terraform roots did not change and were not run again. No workflow was run against AWS |
| 25 December 2026 | GitHub Actions, Linux and Windows | [Checks](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51781388035) passed: the same as on 24 December. `scripts/install.sh` also completed on a clean Ubuntu runner |
| 25 December 2026 | GitHub Actions, Linux | [Security gates](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51781388033) passed: the same as on 24 December. The sample container also started with a read-only filesystem, answered `/health` and stopped |
| 24 December 2026 | GitHub Actions, Linux and Windows | [Checks](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51613916069) passed: 12 Python tests, configuration, linting, Terraform mock tests and policy tests |
| 24 December 2026 | GitHub Actions, Linux | [Security gates](https://github.com/griffin-it-consulting/aws-devsecops-platform/actions/runs/51613916010) passed: the sample image was built and scanned, along with code, dependencies, secrets, Terraform and policies |
| 4 December 2026 | Windows, local | 26 checks passed, including 11 Python tests and six Terraform mock plans. Checkov recorded 131 passes, no failures and no skips |

## Not verified

- The plan, deployment, supply-chain, rollback, release and Scorecard workflows have no recorded runs. Keyless signing, provenance and ECR publication from GitHub are therefore untested.
- AWS was used only for the short test above. Account permissions, failures and rollback need authorized acceptance.
- Scanner versions are pinned, but not their transitive Python dependencies. Vulnerability databases change, so results can vary over time.
