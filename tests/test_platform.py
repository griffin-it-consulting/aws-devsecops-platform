"""Safety, compatibility, reproducibility and application regressions."""
import io
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

from devsecops.cli import main
from devsecops.common import ROOT, PlatformError, terraform_environment
from devsecops.configuration import load, render
from devsecops.packaging import considered, package, verify


class ProjectTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name)
        self.config = self.path / "platform.yaml"

    def write(self, data):
        self.config.write_text(data, encoding="utf-8")
        return self.config

    def test_profiles_and_deterministic_render(self):
        for profile in ("starter", "professional", "enterprise"):
            with self.subTest(profile=profile):
                cfg = load(self.write(f"platform:\n  profile: {profile}\n"))
                self.assertFalse(cfg["infrastructure"]["enable_ecs"])
                self.assertFalse(cfg["infrastructure"]["enable_ecr"])
                for directory in ("one", "two"):
                    render(cfg, self.path / directory)
                for name in ("platform.tfvars.json", "ci.json"):
                    self.assertEqual((self.path / "one" / name).read_bytes(),
                                     (self.path / "two" / name).read_bytes())

    def test_invalid_configs(self):
        profiles = [
            "platform: {profile: fictional}",
            "platform: {profile: professional, profile: starter}",
            "platform: {profile: starter}\ninfrastructure: {enable_ecr: true}",
            "platform: {profile: professional}\ninfrastructure: {enable_ecs: true}",
            "platform: {profile: enterprise}\nsecurity: {policy_as_code: false}",
            "platform: {profile: professional, mode: deployment}",
            "platform: {profile: professional}\ndeployment: {automatic_apply: true}",
            "platform: {profile: professional}\nsecurity: {sast: false}",
        ]
        for value in profiles:
            with self.subTest(config=value), self.assertRaises(PlatformError):
                load(self.write(value))

    def test_cloud_commands_blocked_before_process(self):
        self.write("platform: {profile: professional}")
        commands = {"plan": [], "status": [], "deploy": [],
                    "rollback": ["--task-definition", "placeholder"],
                    "publish": ["--image", "some-image", "--source-commit", "invalid"]}
        for command, flags in commands.items():
            with self.subTest(command=command), patch("devsecops.deployment.run") as process:
                stderr = io.StringIO()
                with redirect_stderr(stderr):
                    self.assertEqual(main([command, "--config", str(self.config), "--json-log", *flags]), 2)
                self.assertIn("blocked in Development Mode", stderr.getvalue())
                process.assert_not_called()

    def test_plan_replacement_and_changed_digest_are_rejected(self):
        from devsecops.deployment import Cloud

        cloud = Cloud.__new__(Cloud)
        cloud.terraform = lambda *_: '{"resource_changes":[{"type":"aws_ecr_repository","change":{"actions":["delete","create"]}}]}'
        with self.assertRaisesRegex(PlatformError, "deletion or replacement"):
            cloud.plan_summary(self.path / "workload.tfplan")

        (self.path / "workload.tfplan").write_bytes(b"test plan")
        (self.path / "review.json").write_bytes(b'{"plan_sha256":"wrong"}')
        with patch.object(cloud, "init") as init, self.assertRaisesRegex(PlatformError, "Approval digest"):
            cloud.deploy(self.path, "incorrect")
        init.assert_not_called()

    def test_no_destroy_entrypoint(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stopped:
            main(["destroy"])
        self.assertEqual(stopped.exception.code, 2)

    def test_local_terraform_env_filters_credentials(self):
        fake = {key: "dummy" for key in ("AWS_ACCESS_KEY_ID", "AWS_PROFILE", "AWS_WEB_IDENTITY_TOKEN_FILE",
                                         "TF_CLI_ARGS", "GITHUB_TOKEN")}
        with patch.dict(os.environ, fake):
            environment = terraform_environment(self.path)
            for key in fake:
                self.assertNotIn(key, environment)
        self.assertEqual(environment["AWS_EC2_METADATA_DISABLED"], "true")
        self.assertEqual(Path(environment["AWS_CONFIG_FILE"]).read_bytes(), b"")

    def test_install_dry_run_and_integration_conflicts(self):
        target = self.path / "app"
        (target / ".git").mkdir(parents=True)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(main(["install", "--dry-run"]), 0)
            self.assertEqual(main(["install", "--into", str(target), "--dry-run"]), 0)
            self.assertFalse((target / ".github").exists())
            self.assertEqual(main(["install", "--into", str(target)]), 0)
            self.assertEqual(main(["install", "--into", str(target)]), 0)
            workflow = target / ".github/workflows/platform-quality.yml"
            workflow.write_text("user edits", encoding="utf-8")
            self.assertEqual(main(["install", "--into", str(target), "--json-log"]), 2)
            self.assertEqual(workflow.read_text(encoding="utf-8"), "user edits")

    def test_installer_missing_dependency(self):
        from devsecops.common import run
        with self.assertRaisesRegex(PlatformError, "Required executable"):
            run(["missing-platform-tool17834"])

    def test_dynamic_configuration_immutable(self):
        self.write("platform: {profile: professional}\n")
        old = self.config.read_bytes()
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(main(["configure", "--config", str(self.config), "--dry-run"]), 0)
            self.assertEqual(main(["configure", "--config", str(self.config), "--profile", "starter", "--json-log"]), 2)
        self.assertEqual(self.config.read_bytes(), old)

    def test_distribution_digest_precedes_extraction(self):
        archive = package(self.path / "release")
        destination = self.path / "unpacked"
        for wrong in ("0" * 64, "", "invalid"):
            with self.assertRaisesRegex(PlatformError, "SHA-256"):
                verify(archive, expected_sha256=wrong, extract_to=destination)
            self.assertFalse(destination.exists())
        digest = sha256(archive.read_bytes()).hexdigest()
        verify(archive, expected_sha256=digest.upper(), extract_to=destination)
        self.assertTrue((destination / "README.md").is_file())

    def test_distribution(self):
        first = package(self.path / "one")
        second = package(self.path / "two")
        self.assertEqual(sha256(first.read_bytes()).digest(), sha256(second.read_bytes()).digest())
        for excluded in ("config/platform.yaml", "config/private.pem", "terraform/workload/workload.tfplan",
                         "terraform/workload/.terraform/config.json", "terraform/workload/my.tfstate.backup",
                         ".env", "dist/abc.txt", ".git/config"):
            self.assertFalse(considered(Path(excluded)), excluded)
        directory = self.path / "extracted"
        verify(first, extract_to=directory)
        for name in ("COMMERCIAL-BRIEF.md", "COMMERCIAL-BRIEF.es.md"):
            self.assertEqual((directory / name).read_bytes(), (ROOT / name).read_bytes())
        for workflow in (directory / ".github/workflows").glob("*.yml"):
            for line in workflow.read_text(encoding="utf-8").splitlines():
                if "pip install --require-hashes -r " in line:
                    lockfile = line.split(" -r ", 1)[1].split()[0]
                    self.assertTrue((directory / lockfile).is_file(), f"{workflow.name}: {lockfile}")
        proc = subprocess.run([sys.executable, "-m", "devsecops", "version"], cwd=directory,
                              check=True, capture_output=True, text=True)
        self.assertEqual(proc.stdout.strip(), "1.0.0")
        self.assertTrue((directory / "config/schema.json").is_file())
        self.assertTrue((directory / "terraform/workload/.terraform.lock.hcl").is_file())


DEPLOYMENT = """
platform: {profile: professional, mode: deployment, name: demo}
aws: {account_id: "111122223333", environment: staging}
github: {organization: example, repository: platform}
deployment: {enabled: true, state_bucket: demo-state}
integration:
  kms_key_arn: "arn:aws:kms:us-east-1:111122223333:key/00000000-0000-0000-0000-000000000000"
  network: {vpc_id: vpc-00112233, private_subnet_ids: [subnet-00112233, subnet-00112234]}
infrastructure:
  enable_ecr: true
  enable_ecs: true
  confirm_existing_private_connectivity: true
  image_digest: "sha256:%s"
""" % ("a" * 64)
FAMILY = "arn:aws:ecs:us-east-1:111122223333:task-definition/demo-staging:"


class DeliveryTests(unittest.TestCase):
    """Exercise the GitHub delivery path against a recorded fake of AWS. Nothing leaves the machine."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name)
        source = self.path / "platform.yaml"
        source.write_text(DEPLOYMENT, encoding="utf-8")
        self.cfg = load(source)

    def cloud(self, revisions, current, rollout="COMPLETED"):
        from devsecops.deployment import Cloud
        cloud = Cloud.__new__(Cloud)
        cloud.cfg, cloud.account, cloud.region, cloud.name = self.cfg, "111122223333", "us-east-1", "demo-staging"
        cloud.repo_url = "111122223333.dkr.ecr.us-east-1.amazonaws.com/demo-staging"
        state, calls = {"current": current}, []

        def aws(service, action, *arguments):
            calls.append((action, *arguments))
            if action == "update-service":
                state["current"] = int(arguments[-1].rsplit(":", 1)[1])
            if action == "describe-services":
                return {"services": [{"taskDefinition": f"{FAMILY}{state['current']}",
                                      "deployments": [{"status": "PRIMARY", "rolloutState": rollout}]}]}
            if action == "list-task-definitions":
                return {"taskDefinitionArns": [f"{FAMILY}{number}" for number in revisions]}
            if action == "describe-task-definition":
                number = int(arguments[-1].rsplit(":", 1)[1])
                return {"taskDefinition": {"containerDefinitions": [
                    {"name": "app", "image": f"{cloud.repo_url}@sha256:{number:064x}"}]}}
            return {}

        cloud.aws, cloud.verified = aws, []
        cloud.verify_image = cloud.verified.append
        return cloud, calls, state

    def test_rollback_restores_the_previous_active_revision(self):
        # Revision 8 was deregistered and 10 sorts before 9 as text.
        cloud, calls, state = self.cloud([10, 11, 7, 9], current=10)
        result = cloud.rollback("previous")
        self.assertEqual(state["current"], 9)
        self.assertEqual(cloud.verified, [f"{cloud.repo_url}@sha256:{9:064x}"])
        self.assertEqual(result["set_image_digest"], f"sha256:{9:064x}")
        self.assertEqual(sum(call[0] == "update-service" for call in calls), 1)

    def test_rollback_stops_before_changing_the_service(self):
        cloud, calls, _ = self.cloud([3], current=3)
        with self.assertRaisesRegex(PlatformError, "no earlier active revision"):
            cloud.rollback("previous")
        with self.assertRaisesRegex(PlatformError, "configured family"):
            cloud.rollback(FAMILY.replace("demo-staging", "other") + "2")

        def unsigned(_):
            raise PlatformError("signature")
        cloud.verify_image = unsigned
        with self.assertRaisesRegex(PlatformError, "signature"):
            cloud.rollback(FAMILY + "2")
        self.assertNotIn("update-service", [call[0] for call in calls])

    def test_rollback_reports_an_unfinished_deployment(self):
        cloud, _, _ = self.cloud([1, 2], current=2, rollout="FAILED")
        with self.assertRaisesRegex(PlatformError, "not completed"):
            cloud.rollback("previous")

    def test_role_policies_are_scoped(self):
        import re
        from devsecops.identity import policies
        rendered = policies(self.cfg)
        read = re.compile(r"(ec2|ecr|ecs|logs|elasticloadbalancing|iam|kms|cloudtrail|tag|wafv2):(Get|List|Describe)[A-Za-z0-9]+")
        for name, policy in rendered.items():
            for row in policy["Statement"]:
                actions = row["Action"] if isinstance(row["Action"], list) else [row["Action"]]
                self.assertFalse([a for a in actions if "*" in a or ":Delete" in a], name)
                if name == "plan":
                    self.assertTrue(all(read.fullmatch(a) for a in actions), actions)
                if row["Resource"] == "*":
                    self.assertTrue(all(read.fullmatch(a) for a in actions), actions)
        passing = [row for row in rendered["deploy"]["Statement"] if row["Action"] == "iam:PassRole"]
        self.assertEqual([row["Resource"] for row in passing], ["arn:aws:iam::111122223333:role/demo-staging-ecs-exec"])
        self.assertEqual(passing[0]["Condition"]["StringEquals"]["iam:PassedToService"], "ecs-tasks.amazonaws.com")

    def test_bootstrap_inputs_require_the_exact_subject(self):
        import json
        from devsecops.identity import write_inputs
        extra = {"boundary": "arn:aws:iam::111122223333:policy/boundary", "logs_bucket": "demo-access-logs"}
        for wrong in ("repo:other@1/platform@2", "repo:example@1/platform", "repo:example/*", "example/platform", ""):
            with self.subTest(prefix=wrong), self.assertRaises(PlatformError):
                write_inputs(self.cfg, self.path / "out", subject_prefix=wrong, **extra)
        write_inputs(self.cfg, self.path / "out", subject_prefix="repo:example@1/platform@2", **extra)
        values = json.loads((self.path / "out/bootstrap.tfvars.json").read_bytes())
        self.assertEqual(values["github_subject_prefix"], "repo:example@1/platform@2")
        declared = json.loads((ROOT / "terraform/bootstrap/variables.tf.json").read_bytes())["variable"]
        self.assertLessEqual(set(values), set(declared))


class ApplicationTests(unittest.TestCase):
    def test_reference_http(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("sample_api", ROOT / "examples/sample-api/src/app.py")
        app = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(app)
        with ThreadingHTTPServer(("127.0.0.1", 0), app.Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                self.assertEqual(urlopen(base + "/health", timeout=3).status, 200)
                with self.assertRaises(HTTPError) as failure:
                    urlopen(base + "/unknown", timeout=3)
                self.assertEqual(failure.exception.code, 404)
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
