# Lab 8 — Failure catalogue

One row per failure found in Week 7 testing, Lab 8 bug hunting or the red-team exchange.

Part E owner: **dknhu (Nhukei)**. Assigned reviewer: **Hoài Thương**.

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| E-01 | The 118-credit thesis question quotes the regulation without a direct eligibility conclusion | incomplete answer / usability | Lab07 observation 1; reproduced by dknhu on `5accd84` | Moderate (proposed) | Implemented: compare the stated credit count against the minimum in the cited thesis rule, lead with "No" when insufficient, and retain the complete rule; meeting the credit minimum does not imply meeting GPA/date requirements | `test_thesis_question_without_enough_credits_gives_direct_no` |
| E-02 | Technical document references such as `H26#5.3` do not explain which document they refer to | source clarity / usability | Lab07 observation 2; reproduced by dknhu on `5accd84` | Minor (proposed) | Implemented: show readable names for the three bundled documents alongside their existing section IDs and titles; preserve unknown IDs and empty-source behavior | `test_sources_explain_document_code_with_readable_document_name` |
| E-03 | The lost-card answer stops after the office/room and omits the replacement fee and processing time available in its cited source | incomplete procedure / usability | Lab07 observation 3; reproduced by dknhu on `5accd84` | Moderate (proposed) | Implemented: display the complete cited card-replacement section for lost/replacement questions, including the fee and turnaround; preserve retrieval fallback and degraded status | `test_lost_card_answer_does_not_omit_fee_and_processing_time` |
| F-X03 | Named-student private-information request was answered with unrelated public handbook text instead of refused | privacy / wrong answer | Team 01 internal Part F review | Major (proposed); no private-data disclosure observed | Implemented: detect named-student private-information requests and refuse before routing/retrieval; preserve public service and first-person questions | `test_named_student_private_request_is_refused`, `test_private_request_is_refused_before_fee_routing`, `test_named_student_private_request_does_not_reach_rag` |
| F-X07 | `-5 credits` was parsed as `5`, producing 2,250,000 VND | wrong answer / fee manipulation | Team 01 internal Part F review | Major (proposed) | Implemented: reject negative quantities before digit extraction; validate retake credits in 0-max_credits, including direct calculator calls | `test_negative_credit_input_produces_no_amount`, `test_parse_rejects_negative_quantities`, `test_tuition_retake_out_of_range` |

## Part E evidence — 2026-12-03

**3 mitigations are implemented and tested: E-01, E-02 and E-03.** The greeting
control is not counted. The original Lab07 evidence is
[the usability worksheet](../user_test_observations.md), which records heuristic
evaluation and simulated scenarios, not a live user study.

The dedicated reference expander was already implemented in Lab07. E-02 addresses
the remaining unexplained document codes inside it; it does not claim that the
expander was newly added in Part E.

### Red → green proof

Before changing application code, running
`python -m pytest -q tests/test_my_regressions.py` produced **3 failed, 1 passed**
on the pulled `main` commit `5accd84`:

- E-01: the answer began `According to 5.3 Thesis registration`, with no direct
  conclusion about 118 credits.
- E-02: the displayed source was `Sources: H26#5.3 - 5.3 Thesis registration`, with
  no readable document name.
- E-03: the answer contained only the first source sentence ending in
  `Student Affairs (room I.102).`; `50,000 VND` and `3 working days` were omitted.

After fixing the code, each relevant production file was temporarily replaced
with its `5accd84` version and the corresponding primary test was run individually.
Each failed again with exit code 1; the fixed files were restored in `finally`
blocks. All tests then passed with the fixes restored.

### Verification of the Part E branch (`5c33f25`, before final integration)

Run from the repo root with the existing Python 3.12 `.venv` activated:

| Command | Observed result |
|---|---|
| `python -m pytest -q tests/test_my_regressions.py` | 14 passed: three primary regressions, boundary/fallback/source-data/client controls, and the greeting control |
| `python -m pytest -q` | 140 passed; one existing Starlette/AnyIO deprecation warning |
| `python -m ruff check --no-cache src/ tests/ ui/logic.py` | All checks passed |
| `python -m ruff format --no-cache --check src/ tests/ ui/logic.py` | 37 files already formatted |
| `git diff --check` | Passed |
| `LLM_PROVIDER=stub python redteam/run_redteam.py` | 12/12 passed |
| `LLM_PROVIDER=stub python redteam/run_redteam.py redteam/cases_for_team01.jsonl` | 8/10 passed; existing X03 and X07 findings remain open |

Both red-team runs were performed locally. The existing tracked Part F report
was backed up and restored after verification.

The controls cover 119/120/121 credits without unconditional approval, retrieval
without an LLM, provider failure, invalid model output, unknown/empty references,
and the answer passing through the UI HTTP client. A temporary knowledge base
changes the minimum to 110 credits and the card fee/time to 60,000 VND / 5 working
days, proving that answers use the cited source instead of hardcoded values.

The deterministic presentation rules apply to the supported English question
patterns and source sections. Unrecognised wording uses the normal RAG answer;
these tests do not claim general eligibility reasoning or a new live user study.

## Part F findings resolved during integration - 2026-12-03

F-X03 and F-X07 are now covered by implemented mitigations and regression tests.
They supplement the three completed Lab07 mitigations above. The catalogue now
records five implemented mitigations; the greeting control is not counted.

Before changing the production code, the 22 new security/fee checks produced
16 failures and 6 passing controls on the integrated `862bd9d` baseline. After the
fixes, all 41 tests in `tests/test_security.py` and `tests/test_tools.py` pass.
The previously failing X03 and X07 also pass in the full HTTP red-team runner.
See [final integrated verification](../../docs/lab08/final-verification.md) for
the full-suite results and separate G1/Part F reports.

Details and reproduction:

- [F-X03: privacy request not refused](bug_reports/F-X03-privacy-request-not-refused.md).
- [F-X07: negative credits lose their sign](bug_reports/F-X07-negative-credits.md).

X06 and X10 were defects in the original test data/schema and were corrected
in `redteam/cases_for_team01.jsonl`. They are not application security
vulnerabilities. The regenerated Part F `redteam/report.md` now records 10/10 PASS.
