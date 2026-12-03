# AI use log

## 2026-10-29 — @dknhu — Lab 3 H1 help extension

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

- Tool: Codex (OpenAI), used as a coding assistant.
- User request: Add at least five pytest unit tests for edge cases, fix the failures they reveal, and run the complete suite.
- Scope: `assistant_core.router.route` in `src/assistant_core/router.py`.
- AI-generated material reviewed: The Lab 3 entry records Codex's help-command routing change to `route` in commit `da4a023`. This branch contains the router but predates that help-command change. The tests exercise the checked-out implementation. The historical entry above was recovered from that commit.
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
- Verification: The full suite ran with the project's virtual environment using `python -m pytest -q` and a fresh `--basetemp` path to avoid a Windows permission error in the default pytest temp directory. All 121 tests passed, with one Starlette dependency deprecation warning. Ruff lint and format checks passed for the edited Python files.
- Dependencies: None added.
- Human-review status: Pending.
