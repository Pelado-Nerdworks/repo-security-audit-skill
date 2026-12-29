"""Contract tests for the read-only workflow triage helper."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "workflow_audit.py"


class WorkflowAuditTests(unittest.TestCase):
    def run_audit(self, workflow: str):
        with tempfile.TemporaryDirectory() as root:
            workflows = Path(root) / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "ci.yml").write_text(workflow, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), root, "--json"],
                capture_output=True, text=True, check=False,
            )

    def test_target_workflow_checking_out_untrusted_head_is_flagged(self):
        result = self.run_audit("""
on: pull_request_target
jobs:
  label:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@1111111111111111111111111111111111111111
        with:
          ref: ${{ github.event.pull_request.head.sha }}
      - run: make test
""")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("privileged-pr-checkout", {item["id"] for item in json.loads(result.stdout)["findings"]})

    def test_dispatch_workflow_with_secrets_warns_about_branch_runs(self):
        result = self.run_audit("""
on: workflow_dispatch
jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - run: deploy
        env:
          CREDENTIAL: ${{ secrets.RELEASE_KEY }}
""")
        self.assertIn("dispatch-secret-reference", {item["id"] for item in json.loads(result.stdout)["findings"]})

    def test_manual_dispatch_with_write_token_prompts_review(self):
        result = self.run_audit("""
on: workflow_dispatch
permissions:
  contents: read
jobs:
  publish:
    if: startsWith(github.ref, 'refs/tags/v')
    permissions:
      contents: write
    steps:
      - run: echo publish
""")
        self.assertIn("dispatch-write", {item["id"] for item in json.loads(result.stdout)["findings"]})

    def test_tag_release_with_write_permission_requires_manual_review(self):
        result = self.run_audit("""
on:
  push:
    tags:
      - 'v*'
permissions:
  contents: write
jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
      - run: publish
""")
        self.assertIn("tag-triggered-write", {item["id"] for item in json.loads(result.stdout)["findings"]})

    def test_unpinned_external_action_is_flagged_but_local_action_is_not(self):
        result = self.run_audit("""
on: pull_request
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: ./.github/actions/check
""")
        self.assertEqual(
            [item["id"] for item in json.loads(result.stdout)["findings"]],
            ["unpinned-action"],
        )

    def test_missing_trigger_is_reported_instead_of_treated_as_safe(self):
        result = self.run_audit("""
name: CI
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - run: make test
""")
        self.assertIn("missing-trigger", {item["id"] for item in json.loads(result.stdout)["findings"]})

    def test_symlinked_workflow_is_not_followed(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root) / "repo"
            workflows = repo / ".github" / "workflows"
            workflows.mkdir(parents=True)
            outside = Path(root) / "private.yml"
            outside.write_text("PRIVATE-CONTENT-NOT-FOR-SCANNING", encoding="utf-8")
            (workflows / "ci.yml").symlink_to(outside)
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(repo), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("symlink-workflow", {item["id"] for item in json.loads(result.stdout)["findings"]})
            self.assertNotIn("PRIVATE-CONTENT-NOT-FOR-SCANNING", result.stdout + result.stderr)

    def test_unexpected_yaml_shapes_are_reported_not_crashes(self):
        result = self.run_audit("on: pull_request\njobs: [not-a-job]\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("unreadable-workflow", {item["id"] for item in json.loads(result.stdout)["findings"]})

    def test_invalid_event_shape_is_reported_without_traceback(self):
        result = self.run_audit("on: [{unexpected: mapping}]\njobs: {}\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("unreadable-workflow", {f["id"] for f in json.loads(result.stdout)["findings"]})

    def test_invalid_steps_shape_is_reported_without_traceback(self):
        result = self.run_audit("on: pull_request_target\njobs: {test: {steps: bad-string}}\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("unreadable-workflow", {f["id"] for f in json.loads(result.stdout)["findings"]})

    def test_invalid_step_fields_are_reported_without_traceback(self):
        result = self.run_audit("on: pull_request_target\njobs: {test: {steps: [{uses: 123, with: []}]}}\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("unreadable-workflow", {f["id"] for f in json.loads(result.stdout)["findings"]})

    def test_tag_triggered_write_all_at_root_or_job_is_flagged(self):
        for scope in ("permissions: write-all", "jobs:\n  publish:\n    permissions: write-all"):
            with self.subTest(scope=scope):
                result = self.run_audit("on: {push: {tags: ['v*']}}\n" + scope + "\n")
                self.assertIn("tag-triggered-write", {f["id"] for f in json.loads(result.stdout)["findings"]})

    def test_privileged_checkout_detects_head_ref_and_head_repository(self):
        for checkout in ("ref: ${{ github.head_ref }}", "repository: ${{ github.event.pull_request.head.repo.full_name }}"):
            with self.subTest(checkout=checkout):
                workflow = """on: pull_request_target
jobs:
  audit:
    steps:
      - uses: actions/checkout@1111111111111111111111111111111111111111
        with:
          %s
""" % checkout
                result = self.run_audit(workflow)
                self.assertIn("privileged-pr-checkout", {f["id"] for f in json.loads(result.stdout)["findings"]})

    def test_symlinked_workflows_directory_is_not_followed(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root) / "repo"
            (repo / ".github").mkdir(parents=True)
            outside = Path(root) / "elsewhere"
            outside.mkdir()
            (outside / "secret.yml").write_text("on: pull_request\n", encoding="utf-8")
            (repo / ".github" / "workflows").symlink_to(outside, target_is_directory=True)
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(repo), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["findings"], [{"id": "symlink-workflows-directory"}])

    def test_plain_text_output_escapes_filename_control_characters(self):
        with tempfile.TemporaryDirectory() as root:
            workflows = Path(root) / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "bad\x1b[31m.yml").write_text("name: missing-event", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), root],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("\x1b", result.stdout)
            self.assertIn("missing-trigger", result.stdout)

    def test_mutable_docker_image_action_is_flagged(self):
        result = self.run_audit("on: pull_request\njobs: {test: {steps: [{uses: 'docker://example/tool:latest'}]}}\n")
        self.assertIn("unpinned-action", {f["id"] for f in json.loads(result.stdout)["findings"]})

    def test_missing_workflows_directory_is_reported(self):
        with tempfile.TemporaryDirectory() as root:
            result = subprocess.run(
                [sys.executable, str(SCRIPT), root, "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("missing-workflows-directory", {f["id"] for f in json.loads(result.stdout)["findings"]})

    def test_pr_workflow_with_secret_is_flagged_without_leaking_values(self):
        result = self.run_audit("""
name: CI
on: pull_request
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - run: echo 'DO-NOT-PRINT-ME'
        env:
          API_KEY: ${{ secrets.API_KEY }}
""")
        self.assertEqual(result.returncode, 0, result.stderr)
        findings = json.loads(result.stdout)["findings"]
        self.assertIn("pr-secret-reference", {item["id"] for item in findings})
        self.assertNotIn("DO-NOT-PRINT-ME", result.stdout)
        self.assertNotIn("API_KEY", result.stdout)


if __name__ == "__main__":
    unittest.main()
