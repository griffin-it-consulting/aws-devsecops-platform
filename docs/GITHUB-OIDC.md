# Deploy and roll back from GitHub Actions

Everything here is prepared and tested locally. **No workflow has run against AWS yet**: the role trust, the permissions and the rollback still need one authorized run. [Versión en español](GITHUB-OIDC.es.md)

## Why the subject matters

GitHub now adds permanent owner and repository IDs to the OIDC `sub` claim of newer repositories, for example `repo:owner@123/platform@456:environment:staging`. A role that trusts the old text (`repo:owner/platform:…`) rejects those tokens. Ask GitHub which prefix your repository uses instead of writing it by hand:

```sh
gh api repos/OWNER/REPO/actions/oidc/customization/sub --jq .sub_claim_prefix
```

If the answer is empty, use `repo:OWNER/REPO`. Sources: [GitHub announcement](https://github.blog/changelog/2026-04-23-immutable-subject-claims-for-github-actions-oidc-tokens) · [OIDC reference](https://docs.github.com/en/actions/reference/security/oidc).

## 1. Prepare the roles

Write your configuration from [the example](../config/platform.example.yaml) in deployment mode, with an existing VPC. Then render the inputs. This command does not call AWS:

```sh
python -m devsecops bootstrap-inputs --config platform.yaml \
  --subject-prefix "PREFIX" \
  --permissions-boundary-arn arn:aws:iam::ACCOUNT:policy/BOUNDARY \
  --access-logs-bucket LOG_BUCKET
```

It writes three files to `.platform/bootstrap/`: the Terraform inputs and the plan and deploy policies. Review both policies in IAM Access Analyzer. They cover ECR, ECS, the load balancer and WAF. They do not allow deleting resources or creating a VPC.

An account administrator reviews and applies the bootstrap once:

```sh
cd terraform/bootstrap
terraform init
terraform plan -var-file=../../.platform/bootstrap/bootstrap.tfvars.json -out=bootstrap.tfplan
terraform apply bootstrap.tfplan
```

If the account already has the GitHub provider, add `--existing-provider-arn` in the previous command.

## 2. Configure GitHub

Create the environment named in `aws.environment`, with required reviewers and only the deployment branch allowed.

| Name | Type | Value |
| --- | --- | --- |
| `AWS_PLAN_ROLE_ARN`, `AWS_DEPLOY_ROLE_ARN`, `AWS_PUBLISH_ROLE_ARN` | Variable | `github_role_arns` output |
| `PLATFORM_CONFIGURATION_YAML` | Variable | Content of `platform.yaml` |
| `PLATFORM_PLAN_KEY` | Secret | Random text of 32 characters or more. It encrypts the saved plan |
| `PLATFORM_DEPLOY_ENABLED` | Variable | `true`, last. Until then every AWS job is skipped |

## 3. First delivery

1. Run **Review and apply a saved AWS plan** with ECR enabled and ECS disabled. A reviewer approves the environment before the apply job starts.
2. Run the image publication workflow. It builds, scans, signs and pushes the image.
3. Set `infrastructure.image_digest` to the published digest, enable ECS and run the plan workflow again.

## 4. Roll back

Run **Restore a signed ECS revision**. The default value, `previous`, picks the newest active revision older than the one in service. You can also give an exact ARN. Before changing the service, the job checks that the revision belongs to this workload and verifies the image signature. Then it waits until ECS is stable.

The job summary shows `set_image_digest`. Copy it to `infrastructure.image_digest` before the next plan. Otherwise Terraform deploys the newer image again.

Terraform changes other than the image are not undone by this workflow. Revert the commit and review a new plan.

## Acceptance still pending in AWS

- [ ] The plan role is assumed from the branch and rejected from another one.
- [ ] The deploy role is assumed only after approval.
- [ ] The rendered permissions are enough for a complete create and update.
- [ ] An image is published and its signature verified.
- [ ] `previous` restores the last revision and the service becomes stable.
