"""Contract tests for the non-publishing course and database verifier."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "verify.py"
WORKFLOW = ROOT / ".github" / "workflows" / "verify-course.yml"
REVISION = "0123456789abcdef0123456789abcdef01234567"


class VerificationTestCase(unittest.TestCase):
    def run_verifier(self, output: Path, check: str, **env: str) -> subprocess.CompletedProcess[str]:
        environment = os.environ.copy()
        environment.update(
            {
                "CANDIDATE_REVISION": REVISION,
                "GITHUB_ACTIONS": "false",
                "NO_COLOR": "1",
                **env,
            }
        )
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--output-dir",
                str(output),
                check,
            ],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

    def make_executable(self, directory: Path, name: str, body: str) -> Path:
        path = directory / name
        path.write_text(f"#!{sys.executable}\n{body}", encoding="utf-8")
        path.chmod(0o755)
        return path

    def test_failed_check_is_nonzero_sanitized_and_revision_bound(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary = Path(temporary_directory)
            stub = self.make_executable(
                temporary,
                "jupyter-failure",
                "import os\n"
                "import sys\n"
                "print('\\x1b[31mMyST failed\\x1b[0m')\n"
                "print('token=qa-token-sentinel password=qa-password-sentinel')\n"
                "print('workspace: ' + os.environ['CANDIDATE_ROOT'])\n"
                "sys.exit(23)\n",
            )
            result = self.run_verifier(
                temporary / "evidence",
                "myst",
                JUPYTER=str(stub),
                CANDIDATE_ROOT=str(ROOT),
            )

            self.assertNotEqual(0, result.returncode)
            summary = (temporary / "evidence" / REVISION / "summary.txt").read_text(
                encoding="utf-8"
            )
            log = (temporary / "evidence" / REVISION / "myst.log").read_text(
                encoding="utf-8"
            )
            combined = result.stdout + result.stderr + summary + log
            self.assertIn(f"check=myst revision={REVISION}", summary)
            self.assertRegex(summary, r"(?m)^started_utc=\d{4}-\d{2}-\d{2}T.*\+00:00$")
            self.assertIn("actor_role=local", summary)
            self.assertIn("result=FAIL exit_code=23", summary)
            self.assertIn("MyST failed", log)
            self.assertNotIn("qa-token-sentinel", combined)
            self.assertNotIn("qa-password-sentinel", combined)
            self.assertNotIn(str(ROOT), combined)
            self.assertNotIn("\x1b", combined)

    def test_failure_excerpt_keeps_initial_cause(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary = Path(temporary_directory)
            stub = self.make_executable(
                temporary,
                "jupyter-long-failure",
                "import sys\n"
                "print('ERROR initial actionable cause')\n"
                "[print(f'filler {line}') for line in range(80)]\n"
                "sys.exit(9)\n",
            )
            result = self.run_verifier(
                temporary / "evidence",
                "myst",
                JUPYTER=str(stub),
            )
            self.assertNotEqual(0, result.returncode)
            self.assertIn("ERROR initial actionable cause", result.stderr)

    def test_myst_uses_random_port_and_cleans_up_child_processes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary = Path(temporary_directory)
            record = temporary / "jupyter-record.json"
            stub = self.make_executable(
                temporary,
                "jupyter-child",
                "import json\n"
                "import os\n"
                "import subprocess\n"
                "import sys\n"
                "child = subprocess.Popen(\n"
                "    [sys.executable, '-c', 'import time; time.sleep(60)'],\n"
                "    stdout=subprocess.DEVNULL,\n"
                "    stderr=subprocess.DEVNULL,\n"
                ")\n"
                "with open(os.environ['FAKE_JUPYTER_RECORD'], 'w', encoding='utf-8') as stream:\n"
                "    json.dump({'args': sys.argv[1:], 'child': child.pid}, stream)\n"
                "sys.exit(0)\n",
            )
            child = None
            try:
                result = self.run_verifier(
                    temporary / "evidence",
                    "myst",
                    JUPYTER=str(stub),
                    FAKE_JUPYTER_RECORD=str(record),
                )
                self.assertNotEqual(0, result.returncode)
                recorded = json.loads(record.read_text(encoding="utf-8"))
                child = recorded["child"]
                arguments = recorded["args"]
                self.assertIn("--port", arguments)
                port = int(arguments[arguments.index("--port") + 1])
                self.assertGreater(port, 0)
                self.assertNotEqual(3100, port)
                with self.assertRaises(ProcessLookupError):
                    os.kill(child, 0)
            finally:
                if child is not None:
                    try:
                        os.kill(child, 9)
                    except ProcessLookupError:
                        pass

    def test_successful_marp_command_without_every_pdf_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary = Path(temporary_directory)
            npm = self.make_executable(temporary, "npm-no-output", "import sys\nsys.exit(0)\n")
            result = self.run_verifier(
                temporary / "evidence",
                "marp",
                NPM=str(npm),
                CHROME_PATH=sys.executable,
            )

            self.assertNotEqual(0, result.returncode)
            log = (temporary / "evidence" / REVISION / "marp.log").read_text(
                encoding="utf-8"
            )
            self.assertIn("missing output", log)
            self.assertIn("slides/", log)

    def test_postgres_runs_diagnostics_and_cleans_up_after_sql_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary = Path(temporary_directory)
            calls = temporary / "docker-calls.jsonl"
            docker = self.make_executable(
                temporary,
                "docker-failure",
                "import json\n"
                "import os\n"
                "import sys\n"
                "args = sys.argv[1:]\n"
                "with open(os.environ['FAKE_DOCKER_CALLS'], 'a', encoding='utf-8') as stream:\n"
                "    stream.write(json.dumps(args) + '\\n')\n"
                "if 'exec' in args and any('3-verification.sql' in arg for arg in args):\n"
                "    print('psql: ERROR: relation \"qa_no_such_table\" does not exist')\n"
                "    sys.exit(1)\n"
                "if 'exec' in args and any('2-diagnostic-queries.sql' in arg for arg in args):\n"
                "    print('diagnostic queries completed')\n"
                "sys.exit(0)\n",
            )
            result = self.run_verifier(
                temporary / "evidence",
                "postgres",
                CONTAINER_CLI=str(docker),
                FAKE_DOCKER_CALLS=str(calls),
            )

            self.assertNotEqual(0, result.returncode)
            log = (temporary / "evidence" / REVISION / "postgres.log").read_text(
                encoding="utf-8"
            )
            self.assertIn("qa_no_such_table", log)
            self.assertIn(f"check=postgres revision={REVISION}", log)
            recorded = [json.loads(line) for line in calls.read_text(encoding="utf-8").splitlines()]
            self.assertTrue(any("up" in call and "--build" in call for call in recorded))
            self.assertTrue(any("--wait" in call for call in recorded))
            self.assertTrue(
                any(
                    "exec" in call and any("2-diagnostic-queries.sql" in arg for arg in call)
                    for call in recorded
                )
            )
            self.assertTrue(any("down" in call and "--volumes" in call for call in recorded))

    def test_workflow_is_read_only_and_never_publishes(self) -> None:
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertRegex(workflow, r"(?m)^permissions:\n  contents: read$")
        self.assertRegex(workflow, r"(?m)^  verify:\n    name: course-and-postgres$")
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("python-version: '3.14'", workflow)
        self.assertIn('PUPPETEER_DANGEROUS_NO_SANDBOX: "true"', workflow)
        self.assertIn("scripts/verify.py all", workflow)
        for forbidden in (
            "packages: write",
            "pages: write",
            "id-token: write",
            "secrets: inherit",
            "${{ secrets.",
            "pull_request_target",
            "actions/deploy-pages",
            "push-to-registry",
            "actions/upload-artifact",
        ):
            self.assertNotIn(forbidden, workflow)

    def test_fresh_compose_fixture_has_no_host_port_or_persistent_data(self) -> None:
        compose = (ROOT / "postgres" / "compose.verify.yml").read_text(encoding="utf-8")
        self.assertIn("tmpfs:", compose)
        self.assertIn("/var/lib/postgresql/data", compose)
        self.assertIn("./sql/ticket_system:/verification:ro", compose)
        self.assertIn("ticket_events", compose)
        self.assertNotIn("1 / 0", compose)
        self.assertNotIn("container_name:", compose)
        self.assertNotRegex(compose, r"(?m)^\s+ports:")

    def test_sql_verification_checks_seed_and_open_ticket_invariants(self) -> None:
        sql = (ROOT / "postgres" / "sql" / "ticket_system" / "3-verification.sql").read_text(
            encoding="utf-8"
        )
        self.assertIn("START TRANSACTION READ ONLY", sql)
        for table in (
            "teams",
            "users",
            "labels",
            "tickets",
            "ticket_labels",
            "ticket_comments",
            "ticket_events",
        ):
            self.assertIn(f'"{table}"', sql)
        self.assertRegex(sql, r"tickets[^\n]*6|6[^\n]*tickets")
        self.assertIn('"labels": 5', sql)
        self.assertIn("'resolved', 'closed'", sql)

    def test_generated_evidence_is_ignored(self) -> None:
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn(".verification", ignore)


if __name__ == "__main__":
    unittest.main()
