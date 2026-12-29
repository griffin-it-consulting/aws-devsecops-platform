mock_provider "aws" {
  override_during = plan
  mock_resource "aws_s3_bucket" {
    defaults = {
      arn = "arn:aws:s3:::platform-example-state"
    }
  }
}

variables {
  region                   = "us-east-1"
  name                     = "test-platform"
  account_id               = "111122223333"
  state_bucket             = "platform-example-state"
  access_logs_bucket       = "platform-existing-audit-logs"
  state_key                = "test-platform/terraform.tfstate"
  github_repository        = "example/platform"
  deploy_environment       = "production"
  existing_provider_arn    = "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"
  permissions_boundary_arn = "arn:aws:iam::111122223333:policy/platform-boundary"
  plan_policy_json         = "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":\"ecr:DescribeRepositories\",\"Resource\":\"arn:aws:ecr:us-east-1:111122223333:repository/test-platform\"}]}"
  deploy_policy_json       = "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":\"ecr:CreateRepository\",\"Resource\":\"arn:aws:ecr:us-east-1:111122223333:repository/test-platform\"}]}"
}

run "separate_roles_and_state" {
  command = plan
  assert {
    condition     = toset(keys(output.github_role_arns)) == toset(["deploy", "plan", "publish"])
    error_message = "Plan and deploy must use separate roles."
  }
  assert {
    condition     = output.state_bucket == "platform-example-state"
    error_message = "The bootstrap must provide the protected state bucket."
  }
}

run "older_subject_format" {
  command = plan
  assert {
    condition     = output.github_subjects.plan == "repo:example/platform:ref:refs/heads/main" && output.github_subjects.deploy == "repo:example/platform:environment:production"
    error_message = "Without a prefix the trust policy must use the older subject format."
  }
}

run "immutable_subject_format" {
  command = plan
  variables {
    github_subject_prefix = "repo:example@1234/platform@5678"
  }
  assert {
    condition     = output.github_subjects.plan == "repo:example@1234/platform@5678:ref:refs/heads/main" && output.github_subjects.deploy == "repo:example@1234/platform@5678:environment:production"
    error_message = "The trust policy must use the exact immutable subject."
  }
}

run "subject_from_another_repository_is_rejected" {
  command = plan
  module { source = "../modules/iam-oidc" }
  variables {
    github_branch         = "main"
    state_bucket_arn      = "arn:aws:s3:::platform-example-state"
    github_subject_prefix = "repo:intruder@1234/platform@5678"
  }
  expect_failures = [aws_iam_role.github]
}
