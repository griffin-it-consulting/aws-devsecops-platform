"""Render the least-privilege inputs for the GitHub OIDC bootstrap. No AWS calls."""
from __future__ import annotations

import re
from hashlib import sha256
from pathlib import Path

from .common import PlatformError, json_bytes, write_atomic

SUBJECT = re.compile(r"repo:([A-Za-z0-9-]+)(@[0-9]+)?/([A-Za-z0-9_.-]+?)(@[0-9]+)?")


def allow(actions, resource, condition=None) -> dict:
    statement = {"Effect": "Allow", "Action": actions, "Resource": resource}
    return {**statement, "Condition": condition} if condition else statement


def policies(cfg: dict) -> dict[str, dict]:
    """Return the plan and deploy policies for the resources selected in the configuration."""
    infra, aws, integration = cfg["infrastructure"], cfg["aws"], cfg["integration"]
    if infra["create_vpc"]:
        raise PlatformError("Policies cover an existing VPC. A managed VPC needs a separately reviewed EC2 policy.")
    if not infra["enable_ecr"]:
        raise PlatformError("Enable ECR before preparing the delivery roles.")
    name, region, account = f"{cfg['platform']['name']}-{aws['environment']}", aws["region"], aws["account_id"]

    def arn(service, resource, where=None):
        return f"arn:aws:{service}:{region if where is None else where}:{account}:{resource}"

    repository = arn("ecr", f"repository/{name}")
    plan = [allow(["ecr:DescribeRepositories", "ecr:GetRepositoryPolicy", "ecr:ListTagsForResource",
                   "ecr:DescribeImages"], repository)]
    deploy = [
        allow(["ecr:DescribeRepositories", "ecr:GetRepositoryPolicy", "ecr:ListTagsForResource", "ecr:CreateRepository",
               "ecr:PutImageTagMutability", "ecr:PutImageScanningConfiguration", "ecr:TagResource", "ecr:UntagResource",
               "ecr:DescribeImages", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"], repository),
        allow("ecr:GetAuthorizationToken", "*"),
    ]
    if integration["kms_key_arn"]:
        plan.append(allow("kms:DescribeKey", integration["kms_key_arn"]))
        deploy += [allow("kms:DescribeKey", integration["kms_key_arn"]),
                   allow(["kms:CreateGrant", "kms:RetireGrant"], integration["kms_key_arn"],
                         {"StringEquals": {"kms:ViaService": f"ecr.{region}.amazonaws.com"}})]
    if integration["cloudtrail_arn"]:
        plan.append(allow("cloudtrail:GetTrailStatus", integration["cloudtrail_arn"]))
    if infra["enable_ecs"]:
        role, logs = arn("iam", f"role/{name}-ecs-exec", ""), arn("logs", f"log-group:/ecs/{name}")
        cluster, service = arn("ecs", f"cluster/{name}"), arn("ecs", f"service/{name}/{name}")
        task = arn("ecs", f"task-definition/{name}:*")
        groups, rules = arn("ec2", "security-group/*"), arn("ec2", "security-group-rule/*")
        services = ["ecs.amazonaws.com"] + (["elasticloadbalancing.amazonaws.com"] if infra["enable_load_balancer"] else [])
        reads = [
            allow(["iam:GetRole", "iam:GetRolePolicy", "iam:ListRolePolicies", "iam:ListAttachedRolePolicies"], role),
            allow("logs:ListTagsForResource", [logs, f"{logs}:*"]),
            allow(["ecs:DescribeClusters", "ecs:DescribeServices", "ecs:ListTagsForResource"], [cluster, service, task]),
            # These calls have no resource-level permissions.
            allow(["logs:DescribeLogGroups", "ecs:DescribeTaskDefinition", "ecs:ListTaskDefinitions",
                   "ec2:DescribeSecurityGroups", "ec2:DescribeSecurityGroupRules", "ec2:DescribeVpcs",
                   "ec2:DescribeSubnets", "ec2:DescribeNetworkInterfaces"], "*"),
        ]
        plan += reads
        deploy += reads + [
            allow(["iam:CreateRole", "iam:TagRole", "iam:PutRolePolicy"], role),
            allow("iam:PassRole", role, {"StringEquals": {"iam:PassedToService": "ecs-tasks.amazonaws.com"}}),
            allow("iam:CreateServiceLinkedRole", arn("iam", "role/aws-service-role/*", ""),
                  {"StringEquals": {"iam:AWSServiceName": services}}),
            allow(["logs:CreateLogGroup", "logs:PutRetentionPolicy", "logs:AssociateKmsKey", "logs:TagResource"],
                  [logs, f"{logs}:*"]),
            allow(["ecs:CreateCluster", "ecs:UpdateCluster", "ecs:UpdateClusterSettings", "ecs:CreateService",
                   "ecs:UpdateService", "ecs:RegisterTaskDefinition", "ecs:TagResource"], [cluster, service, task]),
            allow(["ec2:CreateSecurityGroup", "ec2:AuthorizeSecurityGroupIngress", "ec2:AuthorizeSecurityGroupEgress",
                   "ec2:RevokeSecurityGroupIngress", "ec2:RevokeSecurityGroupEgress"],
                  [groups, rules, arn("ec2", f"vpc/{integration['network']['vpc_id']}")]),
            allow("ec2:CreateTags", [groups, rules], {"StringEquals": {"ec2:CreateAction": [
                "CreateSecurityGroup", "AuthorizeSecurityGroupIngress", "AuthorizeSecurityGroupEgress"]}}),
        ]
    if infra["enable_load_balancer"]:
        balancer = f"{name[:20]}-{sha256(name.encode()).hexdigest()[:8]}"
        edge = [arn("elasticloadbalancing", f"{kind}") for kind in (
            f"loadbalancer/app/{balancer}/*", f"listener/app/{balancer}/*", "targetgroup/dsop-*/*")]
        acl = [arn("wafv2", f"regional/webacl/{name}/*"), arn("wafv2", "regional/managedruleset/*/*"), edge[0]]
        reads = [
            allow(["elasticloadbalancing:DescribeLoadBalancers", "elasticloadbalancing:DescribeLoadBalancerAttributes",
                   "elasticloadbalancing:DescribeListeners", "elasticloadbalancing:DescribeListenerAttributes",
                   "elasticloadbalancing:DescribeTargetGroups", "elasticloadbalancing:DescribeTargetGroupAttributes",
                   "elasticloadbalancing:DescribeTags"], "*"),
            allow(["wafv2:GetWebACL", "wafv2:GetWebACLForResource", "wafv2:GetLoggingConfiguration",
                   "wafv2:ListTagsForResource"], acl),
        ]
        plan += reads
        deploy += reads + [
            allow(["elasticloadbalancing:CreateLoadBalancer", "elasticloadbalancing:ModifyLoadBalancerAttributes",
                   "elasticloadbalancing:SetSecurityGroups", "elasticloadbalancing:CreateListener",
                   "elasticloadbalancing:ModifyListener", "elasticloadbalancing:CreateTargetGroup",
                   "elasticloadbalancing:ModifyTargetGroup", "elasticloadbalancing:ModifyTargetGroupAttributes",
                   "elasticloadbalancing:AddTags", "elasticloadbalancing:SetWebAcl"], edge),
            allow(["wafv2:CreateWebACL", "wafv2:UpdateWebACL", "wafv2:AssociateWebACL", "wafv2:PutLoggingConfiguration",
                   "wafv2:TagResource"], acl),
            allow(["logs:CreateLogDelivery", "logs:PutResourcePolicy", "logs:DescribeResourcePolicies"], "*"),
        ]
    return {role: {"Version": "2012-10-17", "Statement": rows} for role, rows in (("plan", plan), ("deploy", deploy))}


def write_inputs(cfg: dict, output: Path, *, subject_prefix: str, boundary: str, logs_bucket: str,
                 provider: str = "") -> list[Path]:
    git, aws = cfg["github"], cfg["aws"]
    if not cfg["deployment"]["enabled"]:
        raise PlatformError("Bootstrap inputs need a configuration in deployment mode.")
    match = SUBJECT.fullmatch(subject_prefix)
    if not match or (match[1], match[3]) != (git["organization"], git["repository"]) or bool(match[2]) != bool(match[4]):
        raise PlatformError("The subject prefix must be the exact value GitHub reports for the configured repository.")
    name = f"{cfg['platform']['name']}-{aws['environment']}"
    rendered = policies(cfg)
    values = {
        "region": aws["region"], "account_id": aws["account_id"], "name": name,
        "state_bucket": cfg["deployment"]["state_bucket"], "state_key": f"{name}/terraform.tfstate",
        "github_repository": f"{git['organization']}/{git['repository']}", "github_branch": git["branch"],
        "github_subject_prefix": subject_prefix, "deploy_environment": aws["environment"],
        "existing_provider_arn": provider, "permissions_boundary_arn": boundary, "access_logs_bucket": logs_bucket,
        "plan_policy_json": json_bytes(rendered["plan"]).decode(),
        "deploy_policy_json": json_bytes(rendered["deploy"]).decode(),
    }
    files = {"bootstrap.tfvars.json": values, "plan-policy.json": rendered["plan"], "deploy-policy.json": rendered["deploy"]}
    for filename, content in files.items():
        write_atomic(output / filename, json_bytes(content))
    return [output / filename for filename in files]
