#!/usr/bin/env python3
"""Run local, non-publishing DB-2 course and ticket-system checks."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable


ROOT = Path(__file__).resolve().parents[1]
PANDOC_IMAGE = (
    "docker.io/pandoc/extra:3.6.4@"
    "sha256:6a53f5ac29999b2084691b133546f57a80464a4a3991c15cd1a373133b97e7a7"
)
ANSI_ESCAPE = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07]*(?:\x07|\x1b\\))")
SECRET_ASSIGNMENT = re.compile(
    r"(?i)\b(password|passwd|token|secret|authorization|api[_-]?key)"
    r"(\s*[:=]\s*)([^\s,;]+)"
)
BEARER_TOKEN = re.compile(r"(?i)\b(Bearer\s+)[A-Za-z0-9._~+/=-]+")
URL_CREDENTIAL = re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://[^\s:/@]+:)[^\s@]+(@)")
DIAGNOSTIC_LINE = re.compile(
    r"(?i)(error|fatal|fail|exception|unhealthy|timeout|timed out|denied|"
    r"missing|invalid|traceback|caused by|signal)"
)
CHECKS = ("myst", "marp", "pandoc", "postgres")


def available_port() -> int:
    """Allocate an ephemeral local port for a single build server."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        return int(listener.getsockname()[1])


class CheckFailure(Exception):
    """A failed check with its original command exit code."""

    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code if exit_code != 0 else 1


class Verifier:
    def __init__(self, revision: str, output_root: Path) -> None:
        self.revision = revision
        self.started_utc = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
        self.actor_role = (
            "github-actions" if os.environ.get("GITHUB_ACTIONS") == "true" else "local"
        )
        self.evidence_dir = output_root / revision
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        self.logs: dict[str, list[str]] = {}
        self.results: list[str] = []

    def sanitize(self, text: str) -> str:
        text = ANSI_ESCAPE.sub("", text)
        text = text.replace(str(ROOT), "<workspace>")
        home = str(Path.home())
        if home and home != "/":
            text = text.replace(home, "<home>")
        text = URL_CREDENTIAL.sub(r"\1<redacted>\2", text)
        text = BEARER_TOKEN.sub(r"\1<redacted>", text)
        return SECRET_ASSIGNMENT.sub(r"\1\2<redacted>", text)

    def log(self, check: str, message: str) -> None:
        self.logs[check].append(message)

    @staticmethod
    def terminate_process_group(process: subprocess.Popen[str]) -> None:
        """Ensure a completed or timed-out build leaves no child server behind."""
        if os.name == "posix":
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        elif process.poll() is None:
            process.kill()

    def command(
        self,
        check: str,
        arguments: list[str],
        *,
        cwd: Path = ROOT,
        timeout: int = 600,
        show_output: bool = True,
        allow_failure: bool = False,
    ) -> str:
        printable = shlex.join(str(argument) for argument in arguments)
        self.log(check, f"$ {printable}")
        process: subprocess.Popen[str] | None = None
        try:
            process = subprocess.Popen(
                [str(argument) for argument in arguments],
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
                start_new_session=os.name == "posix",
            )
            try:
                output, _ = process.communicate(timeout=timeout)
                output = output or ""
                exit_code = process.returncode
            except subprocess.TimeoutExpired as error:
                self.terminate_process_group(process)
                partial, _ = process.communicate()
                partial = partial or ""
                output = f"{partial}\ncommand timed out after {error.timeout} seconds"
                exit_code = 124
        except FileNotFoundError as error:
            output = f"prerequisite unavailable: {error.strerror}: {arguments[0]}"
            exit_code = 127
        except PermissionError as error:
            output = f"prerequisite unavailable: {error.strerror}: {arguments[0]}"
            exit_code = 126
        finally:
            if process is not None:
                self.terminate_process_group(process)

        if show_output:
            self.log(check, output.rstrip())
        else:
            self.log(check, "<captured command output omitted>")
        if exit_code != 0 and not allow_failure:
            raise CheckFailure(f"command exited {exit_code}: {arguments[0]}", exit_code)
        return output

    def require_pdf(self, check: str, path: Path) -> None:
        relative = path.relative_to(ROOT)
        if not path.is_file() or path.stat().st_size == 0:
            raise CheckFailure(f"missing output: {relative}")
        with path.open("rb") as stream:
            if stream.read(5) != b"%PDF-":
                raise CheckFailure(f"invalid PDF header: {relative}")
        text = self.command(
            check,
            [os.environ.get("PDFTOTEXT", "pdftotext"), str(path), "-"],
            show_output=False,
            timeout=60,
        )
        if not text.strip():
            raise CheckFailure(f"PDF has no extractable text: {relative}")
        self.log(check, f"validated PDF with extractable text: {relative}")

    def check_myst(self, check: str) -> None:
        output = ROOT / "docs" / "_build" / "html"
        if output.exists():
            shutil.rmtree(output)
        jupyter = os.environ.get("JUPYTER")
        if not jupyter:
            local = ROOT / ".venv" / "bin" / "jupyter"
            jupyter = str(local) if local.is_file() else "jupyter"
        self.command(
            check,
            [jupyter, "book", "build", "--html", "--ci", "--port", str(available_port())],
            cwd=ROOT / "docs",
        )

        landing = output / "index.html"
        case_study = output / "ticket-case-study" / "index.html"
        if (
            not landing.is_file()
            or "Database Development" not in landing.read_text(encoding="utf-8")
        ):
            raise CheckFailure("missing output: docs/_build/html/index.html landing page")
        if not case_study.is_file() or case_study.stat().st_size == 0:
            raise CheckFailure("missing output: docs/_build/html/ticket-case-study/index.html")
        self.log(check, "validated DB-2 landing page and ticket case-study HTML")

    def check_marp(self, check: str) -> None:
        sources = sorted((ROOT / "slides").glob("*.md"))
        if not sources:
            raise CheckFailure("no Marp sources found in slides/")
        browser = os.environ.get("CHROME_PATH")
        if not browser:
            browser = next(
                (
                    candidate
                    for name in (
                        "chromium",
                        "chromium-browser",
                        "google-chrome",
                        "google-chrome-stable",
                    )
                    if (candidate := shutil.which(name))
                ),
                None,
            )
        if not browser:
            raise CheckFailure(
                "prerequisite unavailable: Chrome/Chromium not found; set CHROME_PATH",
                127,
            )
        output = ROOT / "slides" / "_build"
        if output.exists():
            shutil.rmtree(output)
        self.command(
            check,
            [
                os.environ.get("NPM", "npm"),
                "run",
                "slides:pdf",
                "--",
                "--browser-path",
                browser,
            ],
            timeout=900,
        )
        for source in sources:
            self.require_pdf(check, output / f"{source.stem}.pdf")
        self.log(check, f"validated {len(sources)} Marp PDFs")

    def check_pandoc(self, check: str) -> None:
        source = ROOT / "exercises" / "1_review_orientation" / "1 - Standortbestimmung.md"
        output = (
            ROOT
            / "docs"
            / "_build"
            / "html"
            / "extras"
            / "exercises"
            / "1_review_orientation"
            / "1 - Standortbestimmung.pdf"
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        output.unlink(missing_ok=True)
        self.command(
            check,
            [
                os.environ.get("CONTAINER_CLI", "docker"),
                "run",
                "--rm",
                "--network",
                "none",
                "--volume",
                f"{ROOT}:/data",
                os.environ.get("PANDOC_IMAGE", PANDOC_IMAGE),
                "--template",
                "eisvogel",
                "-f",
                "markdown",
                "-t",
                "pdf",
                f"/data/{source.relative_to(ROOT)}",
                "-o",
                f"/data/{output.relative_to(ROOT)}",
            ],
            timeout=600,
        )
        self.require_pdf(check, output)

    def check_postgres(self, check: str) -> None:
        docker = os.environ.get("CONTAINER_CLI", "docker")
        project = f"db2-verify-{self.revision[:12]}-{os.getpid()}"
        compose = [
            docker,
            "compose",
            "--project-name",
            project,
            "--file",
            str(ROOT / "postgres" / "compose.verify.yml"),
        ]
        failure: CheckFailure | None = None
        try:
            self.command(check, compose + ["version"], timeout=30)
            self.command(
                check,
                compose + ["up", "--detach", "--build", "--wait", "--wait-timeout", "120"],
                timeout=240,
            )
            for filename in ("2-diagnostic-queries.sql", "3-verification.sql"):
                self.command(
                    check,
                    compose
                    + [
                        "exec",
                        "-T",
                        "postgres-ticket-system",
                        "psql",
                        "--no-psqlrc",
                        "--set=ON_ERROR_STOP=1",
                        "--username=ticket_user",
                        "--dbname=ticket_system",
                        f"--file=/verification/{filename}",
                    ],
                    timeout=90,
                )
        except CheckFailure as error:
            failure = error
            self.command(check, compose + ["logs", "--no-color"], allow_failure=True, timeout=30)

        try:
            self.command(
                check,
                compose + ["down", "--volumes", "--rmi", "local", "--timeout", "10"],
                timeout=90,
            )
        except CheckFailure as cleanup_error:
            if failure is None:
                failure = cleanup_error
            else:
                self.log(check, f"cleanup also failed: {cleanup_error}")
        if failure is not None:
            raise failure
        self.log(check, "fresh fixture passed diagnostics and assertions; owned resources removed")

    @staticmethod
    def diagnostic_excerpt(sanitized_log: str) -> str:
        """Keep both early root causes and the final failure context."""
        lines = sanitized_log.splitlines()
        significant = [
            index for index, line in enumerate(lines) if DIAGNOSTIC_LINE.search(line)
        ]
        indices = sorted(
            set(range(min(8, len(lines))))
            | set(significant[:24])
            | set(range(max(0, len(lines) - 20), len(lines)))
        )
        excerpt: list[str] = []
        previous = -2
        for index in indices:
            if index > previous + 1:
                excerpt.append("<... omitted non-diagnostic lines ...>")
            excerpt.append(lines[index])
            previous = index
        return "\n".join(excerpt)

    def run_check(self, name: str, function: Callable[[str], None]) -> None:
        self.logs[name] = [f"CHECK_START check={name} revision={self.revision}"]
        started = time.monotonic()
        result = "PASS"
        exit_code = 0
        try:
            function(name)
        except CheckFailure as error:
            result = "FAIL"
            exit_code = error.exit_code
            self.log(name, f"ERROR check={name} revision={self.revision} message={error}")
        except Exception as error:  # Keep unexpected failures revision-bound and actionable.
            result = "FAIL"
            exit_code = 1
            self.log(
                name,
                f"ERROR check={name} revision={self.revision} "
                f"message=unexpected {type(error).__name__}: {error}",
            )

        duration = time.monotonic() - started
        record = (
            f"CHECK_RESULT check={name} revision={self.revision} result={result} "
            f"exit_code={exit_code} duration_seconds={duration:.3f} log={name}.log"
        )
        self.log(name, record)
        sanitized_log = self.sanitize("\n".join(part for part in self.logs[name] if part) + "\n")
        (self.evidence_dir / f"{name}.log").write_text(sanitized_log, encoding="utf-8")
        self.results.append(record)
        print(self.sanitize(record), flush=True)
        if result == "FAIL":
            excerpt = self.diagnostic_excerpt(sanitized_log)
            print(
                f"--- {name} sanitized diagnostic excerpt ---\n{excerpt}",
                file=sys.stderr,
                flush=True,
            )

    def write_summary(self) -> None:
        summary = [
            f"candidate_revision={self.revision}",
            f"started_utc={self.started_utc}",
            f"actor_role={self.actor_role}",
            "publication=disabled",
            *self.results,
        ]
        (self.evidence_dir / "summary.txt").write_text(
            self.sanitize("\n".join(summary) + "\n"),
            encoding="utf-8",
        )


def candidate_revision() -> str:
    revision = os.environ.get("CANDIDATE_REVISION")
    if not revision:
        completed = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        revision = completed.stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40}", revision or ""):
        raise ValueError("candidate revision must be a full lowercase Git SHA")
    return revision


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checks", nargs="+", choices=(*CHECKS, "all"))
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / ".verification",
        help="local evidence directory (default: .verification)",
    )
    arguments = parser.parse_args()
    selected = list(CHECKS) if "all" in arguments.checks else arguments.checks
    if len(set(selected)) != len(selected):
        parser.error("duplicate checks are not allowed")

    try:
        revision = candidate_revision()
    except ValueError as error:
        parser.error(str(error))
    verifier = Verifier(revision, arguments.output_dir.resolve())
    functions = {
        "myst": verifier.check_myst,
        "marp": verifier.check_marp,
        "pandoc": verifier.check_pandoc,
        "postgres": verifier.check_postgres,
    }
    print(f"VERIFY candidate_revision={revision} checks={','.join(selected)}", flush=True)
    for name in selected:
        verifier.run_check(name, functions[name])
    verifier.write_summary()
    failed = any("result=FAIL" in result for result in verifier.results)
    print(
        verifier.sanitize(
            f"VERIFY_COMPLETE revision={revision} result={'FAIL' if failed else 'PASS'} "
            f"evidence={verifier.evidence_dir}"
        ),
        flush=True,
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
