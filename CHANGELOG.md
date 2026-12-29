# Change log

## Unreleased

- OIDC roles accept GitHub's immutable subject format. The previous trust policy would have rejected tokens from this repository.
- `bootstrap-inputs` renders least-privilege plan and deploy policies without calling AWS.
- `rollback` accepts `previous` and reports the digest to restore in the configuration.

## 1.0.0

- Introduced three commercial profiles, a central YAML schema and an installable Python CLI.
- Added credential-isolated Terraform validation, AWS OIDC bootstrap, S3 state, ECR and optional private ECS.
- Added reusable CI and security, manual plan and deployment, image publication, and deterministic candidate packaging.
- Added an executable reference application, architecture sources, cost scenarios and bilingual onboarding.
