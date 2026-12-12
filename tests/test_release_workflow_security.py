"""Static, non-publishing contract tests for SHA-bound release workflows."""

import shutil
import tempfile
import unittest
from pathlib import Path

import tests.test_pr_workflow_security as workflow_contract


PAGES_WORKFLOW = "deploy-artifacts.yml"
GHCR_CALLER_WORKFLOW = "build-pg-ticket-system.yml"
GHCR_WORKFLOW = "build-container.yml"
PR_WORKFLOW = "build-pg-ticket-system-pr.yml"


def read_workflow(name: str) -> str:
    return workflow_contract.read_workflow(name)


def job(name: str, job_name: str) -> str:
    return workflow_contract.block(read_workflow(name), job_name, 2)


def step(workflow: str, marker: str) -> str:
    return workflow_contract.step_containing(workflow, marker)


class ReleaseWorkflowSecurityTest(unittest.TestCase):
    def test_pages_candidate_precedes_independent_approval(self) -> None:
        self.assertEqual({"build", "deploy"}, workflow_contract.job_names(PAGES_WORKFLOW))
        build = job(PAGES_WORKFLOW, "build")
        deploy = job(PAGES_WORKFLOW, "deploy")

        self.assertEqual({"contents": "read"}, workflow_contract.permissions(PAGES_WORKFLOW))
        self.assertEqual(
            {"actions": "read", "contents": "read", "pages": "read"},
            workflow_contract.permissions(PAGES_WORKFLOW, "build"),
        )
        self.assertIn("enablement: false", step(build, "actions/configure-pages@"))
        self.assertEqual(
            {
                "actions": "read",
                "contents": "read",
                "id-token": "write",
                "pages": "write",
            },
            workflow_contract.permissions(PAGES_WORKFLOW, "deploy"),
        )
        self.assertIn("needs: build", deploy)
        self.assertEqual(
            "github-pages",
            workflow_contract.direct_mapping(deploy, "environment", 4)["name"],
        )
        self.assertNotIn("actions/deploy-pages@", build)
        self.assertLess(
            build.index("actions/upload-pages-artifact@"),
            read_workflow(PAGES_WORKFLOW).index("actions/deploy-pages@"),
        )
        self.assertIn("retention-days: 7", step(build, "actions/upload-pages-artifact@"))

    def test_pages_release_is_bound_to_exact_run_sha_and_artifact(self) -> None:
        build = job(PAGES_WORKFLOW, "build")
        deploy = job(PAGES_WORKFLOW, "deploy")
        record = step(build, "Record Pages release candidate")
        verify = step(deploy, "Verify Pages release candidate")

        for marker in (
            'test "${artifact_run_id}" = "${GITHUB_RUN_ID}"',
            'test "${artifact_head_sha}" = "${GITHUB_SHA}"',
            'echo "artifact_id=${ARTIFACT_ID}"',
            'echo "artifact_digest=${artifact_digest}"',
            'echo "candidate_sha=${GITHUB_SHA}"',
        ):
            self.assertIn(marker, record, marker)
        for marker in (
            'test "${EXPECTED_CANDIDATE_SHA}" = "${GITHUB_SHA}"',
            'test "${artifact_run_id}" = "${GITHUB_RUN_ID}"',
            'test "${artifact_head_sha}" = "${GITHUB_SHA}"',
            'test "${artifact_id}" = "${EXPECTED_ARTIFACT_ID}"',
            'test "${artifact_digest}" = "${EXPECTED_ARTIFACT_DIGEST}"',
        ):
            self.assertIn(marker, verify, marker)
        self.assertLess(deploy.index("Verify Pages release candidate"), deploy.index("actions/deploy-pages@"))

    def test_ghcr_package_precedes_independent_approval(self) -> None:
        self.assertEqual({"build", "package", "push"}, workflow_contract.job_names(GHCR_WORKFLOW))
        build = job(GHCR_WORKFLOW, "build")
        package = job(GHCR_WORKFLOW, "package")
        push = job(GHCR_WORKFLOW, "push")

        self.assertEqual({"contents": "read"}, workflow_contract.permissions(GHCR_WORKFLOW))
        self.assertEqual(
            {"contents": "read"},
            workflow_contract.permissions(GHCR_WORKFLOW, "build"),
        )
        self.assertEqual(
            {"actions": "read", "contents": "read"},
            workflow_contract.permissions(GHCR_WORKFLOW, "package"),
        )
        self.assertEqual(
            {"actions": "read", "contents": "read", "packages": "write"},
            workflow_contract.permissions(GHCR_WORKFLOW, "push"),
        )
        self.assertNotIn("packages: write", build)
        self.assertNotIn("packages: write", package)
        self.assertIn("needs: build", package)
        self.assertIn("needs: package", push)
        self.assertEqual(
            "ghcr-release",
            workflow_contract.direct_mapping(push, "environment", 4)["name"],
        )
        self.assertNotIn("environment:", package)
        self.assertLess(package.index("Record GHCR release candidate"), read_workflow(GHCR_WORKFLOW).index("Push approved OCI archive to GHCR"))

    def test_ghcr_release_is_bound_to_exact_run_sha_and_artifact(self) -> None:
        package = job(GHCR_WORKFLOW, "package")
        push = job(GHCR_WORKFLOW, "push")
        record = step(package, "Record GHCR release candidate")
        verify = step(push, "Verify GHCR release candidate")

        for marker in (
            'test "${artifact_run_id}" = "${GITHUB_RUN_ID}"',
            'test "${artifact_head_sha}" = "${GITHUB_SHA}"',
            'echo "artifact_id=${ARTIFACT_ID}"',
            'echo "artifact_digest=${artifact_digest}"',
            'echo "candidate_sha=${GITHUB_SHA}"',
            'echo "image_archive_digest=${image_archive_digest}"',
        ):
            self.assertIn(marker, record, marker)
        for marker in (
            'test "${EXPECTED_CANDIDATE_SHA}" = "${GITHUB_SHA}"',
            'test "${artifact_run_id}" = "${GITHUB_RUN_ID}"',
            'test "${artifact_head_sha}" = "${GITHUB_SHA}"',
            'test "${artifact_id}" = "${EXPECTED_ARTIFACT_ID}"',
            'test "${artifact_digest}" = "${EXPECTED_ARTIFACT_DIGEST}"',
            'test "${downloaded_archive_digest}" = "${EXPECTED_IMAGE_ARCHIVE_DIGEST}"',
        ):
            self.assertIn(marker, verify, marker)
        self.assertLess(push.index("Verify GHCR release candidate"), push.index("Log in to ghcr.io"))
        self.assertLess(push.index("Log in to ghcr.io"), push.index("Push approved OCI archive to GHCR"))
        self.assertIn("oci-archive:${RELEASE_ARCHIVE}", push)

    def test_retries_cannot_replace_release_candidates(self) -> None:
        pages_build = job(PAGES_WORKFLOW, "build")
        container_build = job(GHCR_WORKFLOW, "build")
        container_package = job(GHCR_WORKFLOW, "package")
        self.assertIn("if: ${{ github.run_attempt == 1 }}", pages_build)
        self.assertIn("if: ${{ !inputs.push || github.run_attempt == 1 }}", container_build)
        self.assertIn("if: ${{ inputs.push && github.run_attempt == 1 }}", container_package)
        container = read_workflow(GHCR_WORKFLOW)
        self.assertEqual(2, container.count("overwrite: false"))
        self.assertNotIn("overwrite: true", container)
        self.assertEqual(2, container.count("retention-days: 7"))
        self.assertIn("${GITHUB_RUN_ID}", container)
        self.assertNotIn("gh run download ${GITHUB_RUN_ID} --name", read_workflow(PAGES_WORKFLOW))
        self.assertNotIn("ref: main", container)
        self.assertNotIn("ref: main", read_workflow(PAGES_WORKFLOW))

    def test_main_caller_uses_same_commit_definition_without_inherited_secrets(self) -> None:
        caller = read_workflow(GHCR_CALLER_WORKFLOW)
        call = job(GHCR_CALLER_WORKFLOW, "call-build-workflow")
        self.assertIn("uses: ./.github/workflows/build-container.yml", call)
        self.assertNotIn("build-container.yml@", call)
        self.assertNotRegex(call, r"(?m)^\s*secrets:\s*inherit\s*$")
        self.assertIn("push: true", call)
        self.assertEqual(
            {"actions": "read", "contents": "read", "packages": "write"},
            workflow_contract.permissions(GHCR_CALLER_WORKFLOW, "call-build-workflow"),
        )
        self.assertEqual({"contents": "read"}, workflow_contract.permissions(GHCR_CALLER_WORKFLOW))
        self.assertIn("concurrency:", caller)
        self.assertIn("cancel-in-progress: false", caller)

    def test_safeguard_pr_runs_both_security_contracts(self) -> None:
        caller = read_workflow(PR_WORKFLOW)
        for path in (
            ".github/RELEASE.md",
            ".github/workflows/deploy-artifacts.yml",
            ".github/workflows/build-container.yml",
            ".github/workflows/build-pg-ticket-system.yml",
            "tests/test_pr_workflow_security.py",
            "tests/test_release_workflow_security.py",
        ):
            with self.subTest(path=path):
                self.assertIn(f"- '{path}'", caller)
        get_version = job(PR_WORKFLOW, "get-version")
        self.assertIn("tests/test_pr_workflow_security.py", get_version)
        self.assertIn("tests/test_release_workflow_security.py", get_version)

    def test_push_cannot_publish_without_explicit_board_dispatch(self) -> None:
        for name, release_job, output in (
            (PAGES_WORKFLOW, "deploy", "github-pages"),
            (GHCR_WORKFLOW, "push", "ghcr-release"),
        ):
            with self.subTest(workflow=name):
                release = job(name, release_job)
                condition = next(line for line in release.splitlines() if line.strip().startswith("if:"))
                for marker in (
                    "github.event_name == 'workflow_dispatch'",
                    "github.ref == 'refs/heads/main'",
                    "github.actor == 'chrootlogin'",
                    "inputs.reviewed_sha == github.sha",
                    f"inputs.authorize_output == '{output}'",
                ):
                    self.assertIn(marker, condition)
                verify = step(release, f"Verify {'Pages' if name == PAGES_WORKFLOW else 'GHCR'} release candidate")
                self.assertIn('test "${GITHUB_REF}" = "refs/heads/main"', verify)
                self.assertIn('test "${AUTHORIZATION_ACTOR}" = "chrootlogin"', verify)
                self.assertIn('test "${REVIEWED_SHA}" = "${GITHUB_SHA}"', verify)
                self.assertIn(f'test "${{AUTHORIZED_OUTPUT}}" = "{output}"', verify)

    def test_manual_dispatch_binds_reviewed_sha_and_output(self) -> None:
        for name, output in (
            (PAGES_WORKFLOW, "github-pages"),
            (GHCR_CALLER_WORKFLOW, "ghcr-release"),
        ):
            with self.subTest(workflow=name):
                dispatch = workflow_contract.block(read_workflow(name), "workflow_dispatch", 2)
                self.assertIn("reviewed_sha:", dispatch)
                self.assertIn("authorize_output:", dispatch)
                self.assertIn(output, dispatch)
        reusable_inputs = workflow_contract.block(read_workflow(GHCR_WORKFLOW), "inputs", 4)
        self.assertIn("reviewed_sha:", reusable_inputs)
        self.assertIn("authorize_output:", reusable_inputs)
        call = job(GHCR_CALLER_WORKFLOW, "call-build-workflow")
        self.assertIn("reviewed_sha: ${{ inputs.reviewed_sha || '' }}", call)
        self.assertIn("authorize_output: ${{ inputs.authorize_output || '' }}", call)

    def test_residual_admin_control_is_documented(self) -> None:
        guidance = (workflow_contract.ROOT / ".github" / "RELEASE.md").read_text(encoding="utf-8")
        for marker in (
            "chrootlogin",
            "github-pages",
            "ghcr-release",
            "workflow_dispatch",
            "403",
            "unverified",
            "can_admins_bypass",
            "prevent_self_review",
        ):
            self.assertIn(marker, guidance)

    def test_synthetic_negative_mutations_fail_closed(self) -> None:
        mutations = (
            (
                "automatic push publication",
                PAGES_WORKFLOW,
                "github.event_name == 'workflow_dispatch'",
                "github.event_name == 'push'",
                "test_push_cannot_publish_without_explicit_board_dispatch",
            ),
            (
                "non-board actor accepted",
                GHCR_WORKFLOW,
                "github.actor == 'chrootlogin'",
                "github.actor != 'chrootlogin'",
                "test_push_cannot_publish_without_explicit_board_dispatch",
            ),
            (
                "Pages approval removed",
                PAGES_WORKFLOW,
                "      name: github-pages\n",
                "      name: \"\"\n",
                "test_pages_candidate_precedes_independent_approval",
            ),
            (
                "GHCR uses Pages approval",
                GHCR_WORKFLOW,
                "      name: ghcr-release\n",
                "      name: github-pages\n",
                "test_ghcr_package_precedes_independent_approval",
            ),
            (
                "GHCR approval precedes packaging",
                GHCR_WORKFLOW,
                "    needs: package\n",
                "    needs: build\n",
                "test_ghcr_package_precedes_independent_approval",
            ),
            (
                "wrong SHA accepted",
                PAGES_WORKFLOW,
                'test "${EXPECTED_CANDIDATE_SHA}" = "${GITHUB_SHA}"',
                'test "${EXPECTED_CANDIDATE_SHA}" != "${GITHUB_SHA}"',
                "test_pages_release_is_bound_to_exact_run_sha_and_artifact",
            ),
            (
                "retry replaces candidate",
                GHCR_WORKFLOW,
                "          overwrite: false",
                "          overwrite: true",
                "test_retries_cannot_replace_release_candidates",
            ),
            (
                "artifact substitution accepted",
                GHCR_WORKFLOW,
                'test "${artifact_digest}" = "${EXPECTED_ARTIFACT_DIGEST}"',
                'test -n "${EXPECTED_ARTIFACT_DIGEST}"',
                "test_ghcr_release_is_bound_to_exact_run_sha_and_artifact",
            ),
            (
                "full rerun rebuilds candidate",
                GHCR_WORKFLOW,
                "if: ${{ inputs.push && github.run_attempt == 1 }}",
                "if: ${{ inputs.push }}",
                "test_retries_cannot_replace_release_candidates",
            ),
        )
        for label, name, original, replacement, test_name in mutations:
            with self.subTest(mutation=label):
                self.assert_mutation_rejected(name, original, replacement, test_name)

    def assert_mutation_rejected(
        self,
        name: str,
        original: str,
        replacement: str,
        test_name: str,
    ) -> None:
        original_workflows = workflow_contract.WORKFLOWS
        with tempfile.TemporaryDirectory() as temporary_directory:
            fixture_workflows = Path(temporary_directory) / ".github" / "workflows"
            fixture_workflows.mkdir(parents=True)
            for source in original_workflows.glob("*.y*ml"):
                shutil.copy2(source, fixture_workflows / source.name)
            target = fixture_workflows / name
            content = target.read_text(encoding="utf-8")
            self.assertIn(original, content)
            target.write_text(content.replace(original, replacement, 1), encoding="utf-8")
            workflow_contract.WORKFLOWS = fixture_workflows
            try:
                result = unittest.TestResult()
                ReleaseWorkflowSecurityTest(test_name).run(result)
                self.assertFalse(result.errors, f"Unexpected mutation test errors: {result.errors}")
                self.assertFalse(result.wasSuccessful(), f"Mutation was accepted: {test_name}")
            finally:
                workflow_contract.WORKFLOWS = original_workflows


if __name__ == "__main__":
    unittest.main()
