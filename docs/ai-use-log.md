# AI use log

## 2026-10-29 — @dknhu — Lab 3 H1 help extension

Historical entry recovered from commit `da4a023149af180ef43d1af8033bf645101dde61`.
It documents that commit's help extension, not the origin of every function in
the current branch. The help extension is not present in this branch.

- Tool: Codex (OpenAI), used as a coding assistant; no runtime AI API was added.
- User request: “xử lí H1 đi”, following the discussion of H1 on page 18 of the Lab 3 tutorial.
- Scope: add a help command to the existing service, improve the initial proposal, add automated tests, and prepare the H1 review document.
- AI-generated material retained: `Intent.HELP`, command routing, the service's help response, `tests/test_help.py`, usage documentation, and the initial draft of the H1 review.
- Changes to the initial proposal: replace substring detection with exact normalized commands; move the response from the CLI into the typed service flow; add router, service, CLI, and privacy regression checks.
- Verification: full pytest suite, Ruff lint, Ruff format check, and GitHub Actions for the PR. Refer to the PR checks for the CI result.
- Dependencies: none added; the pinned requirements remain unchanged.
- Human-review status: pending. Code and documentation were prepared with Codex; @dknhu must read, verify, and update the manual-review checklist before presenting this work as manually reviewed.

Details and before/after evidence: [`lab3/ai_extension_review.md`](https://github.com/csc10014-team01/python_service/blob/da4a023149af180ef43d1af8033bf645101dde61/docs/lab3/ai_extension_review.md).

## 2026-12-03 — Lab 8 H1 router edge-case tests

- Original function's AI tool: ChatGPT (OpenAI). Tool for this H1 testing/documentation work: Codex (OpenAI).
- User request: Add at least five pytest unit tests for edge cases, fix the failures they reveal, and run the complete suite.
- Scope: `assistant_core.router.route` in `src/assistant_core/router.py`.
- Source of the implementation under test: `route()` was introduced by Mari in commit [`78ac091ceec3c12e446b4eedca15293585102a3d`](https://github.com/csc10014-team01/python_service/commit/78ac091ceec3c12e446b4eedca15293585102a3d). Its pre-H1 source matches the router in the parent of this H1 change. Commit `6fd87810f35de30da2beed2b24fadee88081efbe` adds the edge-case tests and fixes below.
- Earlier AI-use evidence: commit `da4a023149af180ef43d1af8033bf645101dde61` explicitly records Codex assistance for adding the `help` / `/help` branch. That commit is not an ancestor of this branch, and the checked-out router has no `Intent.HELP` branch. It therefore does not establish AI authorship of the original `78ac091` implementation being tested here.
- Original AI provenance: on 2026-12-03 the team lead confirmed that ChatGPT was used to write the original `route()` implementation introduced in `78ac091`. The attribution is based on that explicit team confirmation; no original ChatGPT transcript is attached or claimed to have been inspected. This records the earlier AI-assisted function selected for H1 without using the unrelated `da4a023` help extension as evidence for its origin.
- Test cases added in `tests/test_router.py`:
  - `test_route_empty_text`
  - `test_route_empty_office_set`
  - `test_route_zero_is_not_text`
  - `test_route_very_long_text` (over 100,000 characters)
  - `test_route_vietnamese_text_with_punctuation_and_whitespace`
  - `test_route_greeting_with_space_before_punctuation`
  - `test_route_rejects_none`
  - `test_route_ignores_empty_office_name`
- Issues found: Four tests initially failed. Both `0` and `None` raised an incidental `AttributeError`. A space before trailing punctuation prevented greeting recognition. An empty office name matched every string.
- Changes to the implementation: Raise a clear `TypeError` for non-string text, remove whitespace left after stripping trailing punctuation, and skip empty office names.
- Verification updated on 2026-12-03 against code revision `6fd87810f35de30da2beed2b24fadee88081efbe`: Python 3.12.10; the complete suite contains **135 tests**, not 121. All **135 passed**, with one Starlette dependency deprecation warning, in a subprocess without inherited environment proxy variables. See the exact scope and reproduction notes below.
- Dependencies: None added.
- Human-review status: Pending.

### Verification evidence - 2026-12-03

| Check | Observed result |
|---|---|
| `python -m pytest --collect-only -q` | 135 tests collected |
| `python -m pytest -q tests/test_router.py` | 12 passed: 4 existing cases and 8 added H1 cases |
| The same 12 tests against the parent revision's router in a temporary snapshot | 4 failed, 8 passed |
| Full suite with isolated proxy environment, command below | 135 passed, 1 warning in 6.17s; exit code 0 |
| `python -m ruff check src/assistant_core/router.py tests/test_router.py` | All checks passed |
| `python -m ruff format --check src/assistant_core/router.py tests/test_router.py` | 2 files already formatted |

The four old-code failures were `test_route_zero_is_not_text`,
`test_route_greeting_with_space_before_punctuation`, `test_route_rejects_none` and
`test_route_ignores_empty_office_name`. They pass on the H1 implementation. The
old-code run used an exported snapshot; the working branch's router was not undone.

The earlier statement that the full suite had 121 passing tests was not evidence
for this revision and has been replaced by the observed 135-test result.

An initial full-suite attempt inherited a `socks5h` proxy setting from the execution
environment. HTTPX 0.27.2 rejected that proxy scheme while constructing WeatherClient,
producing 2 failures and 4 fixture errors (129 tests passed). This was not a router
assertion failure. The successful rerun removed only environment proxy variables
from the child process used for the in-process/mocked test suite; application code,
dependencies, `.env` and system proxy settings were not changed. This result does
not claim compatibility with that unsupported proxy configuration.

Standard command for a normal terminal at the repository root:

```bash
./.venv/Scripts/python.exe -m pytest -q --basetemp=tmp/pytest-h1-check
```

Exact isolated rerun procedure used during the documentation review (execute with
the repository's `.venv` Python from the repository root):

```python
import os
import subprocess
import sys

proxy_keys = {"HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"}
env = {key: value for key, value in os.environ.items() if key.upper() not in proxy_keys}
env["PYTHONIOENCODING"] = "utf-8"
result = subprocess.run(
    [sys.executable, "-m", "pytest", "-q", "--basetemp=tmp/pytest-h1-isolated-20261203"],
    env=env,
)
raise SystemExit(result.returncode)
```

The figures above describe the H1 code revision. For the later integrated Lab08
version, including the Part E and Part F fixes, see
[final integration verification](lab08/final-verification.md).
