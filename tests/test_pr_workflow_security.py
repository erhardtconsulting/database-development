"""Static, non-publishing security checks for pull-request workflows."""

import re
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
PR_WORKFLOW = "build-pg-ticket-system-pr.yml"
VALIDATION_WORKFLOW = "build-container-validation.yml"
PUBLICATION_WORKFLOW = "build-container.yml"


def read_workflow(name: str) -> str:
    return (WORKFLOWS / name).read_text(encoding="utf-8")


def block(text: str, key: str, indent: int) -> str:
    """Return a YAML block using indentation, without a YAML dependency."""
    lines = text.splitlines()
    marker = f"{' ' * indent}{key}:"
    try:
        start = lines.index(marker)
    except ValueError as error:
        raise AssertionError(f"Missing block: {marker}") from error

    end = len(lines)
    for index in range(start + 1, len(lines)):
        line = lines[index]
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if len(line) - len(line.lstrip()) <= indent:
            end = index
            break
    return "\n".join(lines[start:end])


def direct_mapping(text: str, key: str, indent: int) -> dict[str, str]:
    mapping = block(text, key, indent)
    entries: dict[str, str] = {}
    for line in mapping.splitlines()[1:]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        current_indent = len(line) - len(line.lstrip())
        if current_indent != indent + 2:
            continue
        match = re.fullmatch(r"([a-zA-Z0-9_-]+):\s*([^#\s]+)", line.strip())
        if match:
            entries[match.group(1)] = match.group(2)
    return entries


def permissions(name: str, job: str | None = None) -> dict[str, str]:
    workflow = read_workflow(name)
    if job is None:
        return direct_mapping(workflow, "permissions", 0)
    return direct_mapping(block(workflow, job, 2), "permissions", 4)


def job_names(name: str) -> set[str]:
    jobs = block(read_workflow(name), "jobs", 0)
    return set(re.findall(r"(?m)^  ([a-zA-Z0-9_-]+):$", jobs))


def step_containing(workflow: str, marker: str) -> str:
    lines = workflow.splitlines()
    for index, line in enumerate(lines):
        start = re.match(r"^( *)- name:", line)
        if not start:
            continue
        step_indent = len(start.group(1))
        end = len(lines)
        for following in range(index + 1, len(lines)):
            candidate = lines[following]
            if not candidate.strip():
                continue
            if len(candidate) - len(candidate.lstrip()) <= step_indent:
                end = following
                break
        step = "\n".join(lines[index:end])
        if marker in step:
            return step
    raise AssertionError(f"Missing step containing: {marker}")


class PullRequestWorkflowSecurityTest(unittest.TestCase):
    def test_pr_token_and_job_permissions_are_explicit_and_read_only(self) -> None:
        expected = {"contents": "read"}
        self.assertEqual(expected, permissions(PR_WORKFLOW))
        self.assertEqual(expected, permissions(PR_WORKFLOW, "get-version"))
        self.assertEqual(expected, permissions(PR_WORKFLOW, "call-build-workflow"))

    def test_validation_workflow_has_only_a_read_only_build_job(self) -> None:
        self.assertEqual({"contents": "read"}, permissions(VALIDATION_WORKFLOW))
        self.assertEqual({"build"}, job_names(VALIDATION_WORKFLOW))
        self.assertEqual(
            {"contents": "read"},
            permissions(VALIDATION_WORKFLOW, "build"),
        )
        workflow = read_workflow(VALIDATION_WORKFLOW)
        for write_permission in ("packages: write", "pages: write", "id-token: write"):
            self.assertNotIn(write_permission, workflow)
        self.assertNotIn("${{ secrets.", workflow)

    def test_pr_validation_has_no_inherited_or_explicit_secrets(self) -> None:
        workflow = read_workflow(PR_WORKFLOW)
        self.assertNotRegex(workflow, r"(?m)^\s*secrets:\s*inherit\s*$")
        self.assertNotIn("${{ secrets.", workflow)

    def test_no_workflow_uses_pull_request_target(self) -> None:
        for path in WORKFLOWS.glob("*.y*ml"):
            self.assertNotIn(
                "pull_request_target",
                path.read_text(encoding="utf-8"),
                path.name,
            )

    def test_pr_uses_immutable_validation_definition_without_publication(self) -> None:
        workflow = read_workflow(PR_WORKFLOW)
        reference = (
            r"uses: erhardtconsulting/database-development/\.github/workflows/"
            r"build-container-validation\.yml@([0-9a-f]{40})(?:\s+#.*)?"
        )
        self.assertRegex(workflow, reference)
        self.assertNotIn("build-container-validation.yml@main", workflow)
        self.assertNotIn("build-container.yml@", workflow)
        self.assertNotIn("push: true", workflow)
        self.assertNotRegex(
            workflow,
            r"uses:.*build-container-validation\.yml@\$\{\{",
        )

    def test_pr_uses_merged_trusted_validation_revision(self) -> None:
        workflow = read_workflow(PR_WORKFLOW)
        self.assertIn(
            "build-container-validation.yml@093f710dbeff7b6d3b825edacf976e55e06953ab # ERHA-154 merged validation",
            workflow,
        )

    def test_pr_validation_keeps_image_intermediates_local(self) -> None:
        self.assertNotIn("actions/upload-artifact", read_workflow(PR_WORKFLOW))
        validation = read_workflow(VALIDATION_WORKFLOW)
        self.assertNotIn("actions/upload-artifact", validation)
        self.assertIn("oci-archive:/tmp/", validation)

    def test_publication_is_separate_from_pr_validation(self) -> None:
        publication = read_workflow(PUBLICATION_WORKFLOW)
        self.assertIn("if: ${{ inputs.push &&", block(publication, "push", 2))
        self.assertIn("push: true", read_workflow("build-pg-ticket-system.yml"))
        self.assertNotIn("build-container.yml@", read_workflow(PR_WORKFLOW))

    def test_pr_and_validation_checkouts_do_not_persist_credentials(self) -> None:
        for name in (PR_WORKFLOW, VALIDATION_WORKFLOW):
            with self.subTest(workflow=name):
                checkout = step_containing(read_workflow(name), "actions/checkout@")
                self.assertIn("persist-credentials: false", checkout)

    def test_pr_trigger_covers_workflow_update_paths_and_checks(self) -> None:
        workflow = read_workflow(PR_WORKFLOW)
        for path in (
            ".github/workflows/build-container-validation.yml",
            ".github/workflows/build-container.yml",
            ".github/workflows/build-pg-ticket-system-pr.yml",
            ".github/workflows/build-pg-ticket-system.yml",
            "tests/test_pr_workflow_security.py",
        ):
            with self.subTest(path=path):
                self.assertIn(f"- '{path}'", workflow)

    def test_disposable_workflow_mutations_fail_closed(self) -> None:
        immutable_reference = re.search(
            r"build-container-validation\.yml@[0-9a-f]{40}",
            read_workflow(PR_WORKFLOW),
        )
        self.assertIsNotNone(immutable_reference)
        mutations = (
            (
                "inherited secrets",
                PR_WORKFLOW,
                "    with:\n      context: \"postgres\"",
                "    secrets: inherit\n    with:\n      context: \"postgres\"",
                "test_pr_validation_has_no_inherited_or_explicit_secrets",
            ),
            (
                "mutable reusable reference",
                PR_WORKFLOW,
                immutable_reference.group(0),
                "build-container-validation.yml@main",
                "test_pr_uses_immutable_validation_definition_without_publication",
            ),
            (
                "elevated validation permissions",
                VALIDATION_WORKFLOW,
                "    permissions:\n      contents: read\n    strategy:",
                "    permissions:\n      contents: read\n      packages: write\n    strategy:",
                "test_validation_workflow_has_only_a_read_only_build_job",
            ),
            (
                "validation artifact upload",
                VALIDATION_WORKFLOW,
                "      - name: Create tar image\n",
                "      - name: Upload container\n"
                "        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02\n\n"
                "      - name: Create tar image\n",
                "test_pr_validation_keeps_image_intermediates_local",
            ),
            (
                "elevated pull-request trigger",
                PR_WORKFLOW,
                "  pull_request:\n",
                "  pull_request_target:\n",
                "test_no_workflow_uses_pull_request_target",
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
        global WORKFLOWS
        original_workflows = WORKFLOWS
        with tempfile.TemporaryDirectory() as temporary_directory:
            fixture_workflows = Path(temporary_directory) / ".github" / "workflows"
            fixture_workflows.mkdir(parents=True)
            for source in original_workflows.glob("*.y*ml"):
                shutil.copy2(source, fixture_workflows / source.name)
            target = fixture_workflows / name
            content = target.read_text(encoding="utf-8")
            self.assertIn(original, content)
            target.write_text(content.replace(original, replacement, 1), encoding="utf-8")
            WORKFLOWS = fixture_workflows
            try:
                with self.assertRaises(AssertionError):
                    getattr(self, test_name)()
            finally:
                WORKFLOWS = original_workflows

    def test_pr_runs_security_contract(self) -> None:
        get_version = block(read_workflow(PR_WORKFLOW), "get-version", 2)
        self.assertIn(
            "run: python3 -m unittest -v tests/test_pr_workflow_security.py",
            get_version,
        )

    def test_actions_are_pinned_to_full_commit_shas(self) -> None:
        uses_pattern = re.compile(r"uses:\s*([^\s#]+)")
        for path in WORKFLOWS.glob("*.y*ml"):
            for reference in uses_pattern.findall(path.read_text(encoding="utf-8")):
                if "/.github/workflows/" in reference or reference.startswith("./"):
                    continue
                with self.subTest(workflow=path.name, action=reference):
                    self.assertRegex(reference, r"@[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
