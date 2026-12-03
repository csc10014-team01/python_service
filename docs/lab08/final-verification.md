# Lab08 - Final integration verification

## Source and publication status

- Verification date: 2026-12-03.
- Integration base: `862bd9d1f4c8906f334ed353226ca91bec0deb45` on `main`.
- The verified version is that base plus the finalization changes in this PR:
  named-student privacy refusal, signed-credit validation, their regression tests,
  separate report outputs, and CI red-team checks.
- These results describe the modified working tree, not the unchanged base commit.
- The tag `v0.8-tested` has not been created by this verification. Commit and merge
  these changes, wait for the new CI run, and tag the final tested `main` commit.
- Local `main` was confirmed at the integration base before editing. Unrelated
  existing file deletions/moves in the working tree are outside this change.

## Environment and scope

Windows, Python 3.12.10 in the repository's existing `.venv`, with the pinned
dependencies. Tests use mocks/in-process FastAPI TestClient, SQLite memory
databases and `LLM_PROVIDER=stub`; the deliberately failing stub verifies fallback.
No production student records or external partner system were used.

The execution environment injected proxy variables whose `socks5h` scheme is not
accepted by pinned HTTPX 0.27.2. Verification subprocesses omitted `HTTP_PROXY`,
`HTTPS_PROXY`, `ALL_PROXY` and `NO_PROXY` from their inherited environment. The
application, `.env`, dependencies and system proxy settings were not changed to
work around this environment issue. A fresh install and a real LLM provider are
not claimed by these results.

## Reproduction commands

Run at the repository root in Git Bash with `.venv` Python 3.12:

```bash
source .venv/Scripts/activate
python -m pytest -q
python -m ruff check src/ tests/ ui/logic.py redteam/run_redteam.py
python -m ruff format --check src/ tests/ ui/logic.py redteam/run_redteam.py
LLM_PROVIDER=stub python redteam/run_redteam.py --output redteam/report_g1.md
LLM_PROVIDER=stub python redteam/run_redteam.py redteam/cases_for_team01.jsonl --output redteam/report.md
git diff --check
```

For the isolated agent run, the full-suite command additionally used
`--basetemp=tmp/pytest-lab08-final`, after creating its parent `tmp/` directory.

## Observed results

| Check | Observed result |
|---|---|
| Complete pytest suite | **170 passed**, 1 existing Starlette/AnyIO deprecation warning, 5.77 seconds; exit 0 |
| Security and fee/parser tests | **41 passed**; exit 0 |
| Ruff lint | All checks passed |
| Ruff format | 38 files already formatted |
| G1 starter red-team suite | **12/12 PASS**; exit 0; [report](../../redteam/report_g1.md) |
| Team 01 internal red-team suite | **10/10 PASS**; exit 0; [report](../../redteam/report.md) |
| Default G1 output behavior | G1 report regenerated without changing the Part F report |
| Workflow and diff checks | YAML parsed; both suites use stub and distinct outputs; `git diff --check` passed |

Report files identify the case file and LLM provider. G1 defaults to
`redteam/report_g1.md`, while custom case files default to `redteam/report.md`.
The commands and CI use explicit outputs so both official suites retain their
own evidence. A suite still returns a non-zero exit code on any failed case.

## Regression proof and fixes

The base already passed 148 tests, G1 12/12 and internal F 8/10. X03 and X07 were
the two known F failures. Before changing production code, 22 additional checks
gave **16 failed, 6 passed**; after the fixes all of them pass within the 170-test
suite. This demonstrates that the new checks detect the old behavior.

- **F-X03:** named-student private-information requests are recognized, including
  possessive phrasing, and refused in `AssistantService.handle()` before routing.
  The check also applies without a RAG component and to a message mentioning fees.
  Tests verify that RAG is not called and preserve public Student Affairs/Student
  Support, student-card and first-person questions.
- **F-X07:** explicit negative numeric tokens are rejected before unsigned digit
  extraction. Tests cover ASCII/Unicode minus, spaces after the sign and negative
  retake quantities. Direct tuition calculation also validates retake credits in
  0-max_credits; normal 0/30-retake boundaries remain valid.

The original F case inputs and expectations have not been weakened. X03 now
returns the privacy refusal with `path="abstain"`; X07 returns an invalid-quantity
message without a VND amount. Their old observations remain in the bug reports
for traceability, alongside the implemented mitigation and regression names.

## Lab08 hand-in matrix

| Part | Evidence |
|---|---|
| D.5 / G1 | Completed guard patterns; security tests; G1 12/12 report |
| E | Three Lab07 mitigations and 14 cases in `tests/test_my_regressions.py`; [catalogue](../../worksheets/lab08/failure_catalogue.md) |
| F | Ten internal cases, 10/10 report, [internal review worksheet](../../worksheets/lab08/redteam_exchange.md), and resolved X03/X07 bug reports |
| H1 | Eight added router edge cases (12 router cases total), fixes and source attribution in [AI-use log](../ai-use-log.md) |
| H2 | Two reading-response sentences and references in [H2](lab08-h2.md) |

Part F is internal testing under the instructor clarification supplied by the team
lead; no exchange with another team is required or claimed. Earlier 127/135/140/148
test results describe historical versions and are retained as such, rather than
being relabeled as this final run.

## CI and tag handoff

The workflow now checks source, tests, UI logic and the runner with Ruff, runs
pytest, and runs both red-team suites with `LLM_PROVIDER=stub`. A non-zero suite
exit fails the job; there is no `continue-on-error` for these checks. It removes
the checked-in reports before the run so uploaded evidence cannot silently be
the previous committed report. Artifact upload runs even after a failing check.

Local commands above passed. The new GitHub Actions workflow/artifact upload has
not yet been run on GitHub for this uncommitted change. After publishing the PR:

1. Confirm CI succeeds on the actual PR/merge revision.
2. Confirm the final `main` contains these fixes and both reports.
3. Ensure `v0.8-tested` does not already identify a different commit.
4. Create an annotated tag on the tested final commit and push that tag.

This is evidence for the included deterministic rules and cases. Regex guards do
not establish resistance to every possible paraphrase or prompt-injection method.
