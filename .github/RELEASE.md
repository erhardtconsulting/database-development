# SHA-bound publication authorization

Pages and GHCR have separate release jobs, inputs, and deployment environments. A normal push to `main`, including the first merge that changes these workflows, builds a candidate but **cannot publish it**. Publication requires a manual `workflow_dispatch` by the existing board identity `chrootlogin`, on `refs/heads/main`, naming the full reviewed merge SHA and the exact output.

`chrootlogin` is the board owner named in the existing DB-1 CODEOWNERS guidance and is already a DB-2 repository admin; this control introduces no access grant.

## Board authorization

1. Confirm that the reviewed PR merge commit is the current `main` head and that its applicable checks pass.
2. In Actions, run only the required output workflow on `main`:
   - Pages: `deploy-artifacts.yml` with `reviewed_sha` set to the full merge SHA and `authorize_output` set to `github-pages`.
   - GHCR: `build-pg-ticket-system.yml` with the same reviewed SHA and `authorize_output` set to `ghcr-release`.
3. Treat that dispatch as the explicit board decision for this SHA and output. A Pages dispatch never authorizes GHCR; GHCR requires its own dispatch.
4. Review the run summary's revision, artifact ID, artifact digest, OCI archive digest where applicable, image/tags, and deployment target. If required reviewers are effective, approve only when those values match the reviewed decision. Until that gate is verified, there is no second approval pause: the board dispatch itself authorizes the selected output derived from the exact SHA, and the digest provides post-decision audit evidence.

The job condition and its pre-release verification both reject a push event, a non-main ref, another actor, a wrong or abbreviated SHA, and a different output. The release job has no authority to resolve a later branch head or select another run's artifacts. Equivalent CLI forms, for the board identity only, are:

```bash
gh workflow run deploy-artifacts.yml --ref main \
  -f reviewed_sha=<full-reviewed-main-sha> -f authorize_output=github-pages
gh workflow run build-pg-ticket-system.yml --ref main \
  -f reviewed_sha=<full-reviewed-main-sha> -f authorize_output=ghcr-release
```

## Retry and output binding

- Reuse only the original run for a release retry. GitHub retains its original SHA and dispatch inputs; the workflow additionally checks the candidate SHA, run ID, artifact ID, artifact digest, and output before registry login or Pages deployment.
- Candidate build/package jobs run only when `github.run_attempt == 1`. Re-running a failed release job retains the successful candidate outputs; re-running all jobs skips the candidate jobs and therefore cannot publish replacement output under an old approval. If candidate creation itself failed, start a new explicitly authorized run instead.
- Container architecture and release artifacts have seven-day retention and `overwrite: false`; the Pages uploader also inherits the v4 no-overwrite default. Never delete an artifact to make an old authorization fit new output.
- A new revision or output requires a new reviewed run and a new explicit board dispatch. A retry must not change tags, image, target, SHA, or artifacts.
- Candidate builds use read-only permissions except for artifact metadata reads. Only the environment-gated Pages deploy job receives `pages: write` and `id-token: write`; only the independently gated GHCR push job receives `packages: write`.

## GitHub environment state and residual control

Sanitized readback on 2026-12-12 found:

- `github-pages` has a custom `main` deployment branch policy, no visible required-reviewer rule, and `can_admins_bypass: true`.
- `ghcr-release` was absent from the environment list.
- The existing integration has `MAINTAIN`, not repository admin. Its authorized `PUT /repos/erhardtconsulting/database-development/environments/github-pages` request with reviewer `chrootlogin` and `prevent_self_review: true` returned HTTP **403** (`Resource not accessible by integration`). No environment was created or changed.

Required-reviewer enforcement, self-review prevention, and administrator-bypass denial therefore remain **unverified**, not passed. An existing authorized repository admin must configure and read back both environments independently with reviewer `chrootlogin` only, administrator bypass disabled (`can_admins_bypass: false`), and deployment restricted to `main`. No new identity, credential, access grant, paid service, or license change is required.

The rejected request also included `prevent_self_review: true`. With only the existing board identity as reviewer, that setting would make this manual-dispatch fallback unapprovable: the same identity must both authorize the exact SHA/output and review its candidate. Do not claim the environment gate is effective until this single-identity limitation is resolved without a new grant; enabling self-review prevention requires another already board-authorized reviewer. Until then, the explicit board dispatch is the residual authorization control and environment approval is not independently verified.

Ordinary pushes remain non-publishing. Environment approval alone is not sufficient evidence: the run summary and deployment record must identify the approver, SHA, output, time, and result. No live publication is used to verify this control.

## Non-publishing verification

```bash
python3 -m unittest -v \
  tests/test_pr_workflow_security.py \
  tests/test_release_workflow_security.py
```

The release contract uses disposable workflow mutations for automatic-push, non-board actor, missing/shared approval, wrong-SHA, retry-overwrite, and artifact-substitution cases. Workflow `run` blocks can also be syntax-checked with `bash -n`. Live Pages/GHCR publication and live admin changes are explicitly outside verification.
