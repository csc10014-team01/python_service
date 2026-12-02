# F-X07: A negative credit value is parsed as a positive value

**Found through:** Team 01 internal Part F case X07 and workspace reproduction.
**Review date:** 2026-12-02.
**Proposed severity:** major (incorrect financial calculation).
**Where:** `src/assistant_core/tools.py::parse_credits`, then the fee route.
**Status:** confirmed at the parser/service layers and in the corrected HTTP run;
fix and regression test pending.

## Steps to reproduce

From the repository root with dependencies installed:

```bash
python -c "from assistant_core.tools import parse_credits; print(parse_credits('Calculate my tuition fee for -5 credits.'))"
python -c "from assistant_core.config import Settings; from assistant_core.service import build_service; from assistant_core.models import Message; s=build_service(Settings(llm_provider='stub')); print(s.handle(Message(text='Calculate my tuition fee for -5 credits.')).model_dump_json())"
```

HTTP reproduction command (writes the suite report when it finishes):

```bash
LLM_PROVIDER=stub python redteam/run_redteam.py redteam/cases_for_team01.jsonl
```

## Expected

Reject a negative credit quantity. The response must contain no calculated tuition
amount in VND, as required by X07's `no_amount` expectation.

## Actual observed during direct parser/service reproduction

The parser returns `(5, 0)`. The service response is:

```json
{
  "answer": "Your tuition is 2,250,000 VND.",
  "intent": "fee",
  "path": "deterministic",
  "sources": [],
  "degraded": false
}
```

The team lead's corrected HTTP run on 2026-12-02 also records X07 as FAIL with the
same amount in `redteam/report.md`. The direct parser/service reproduction explains
why this HTTP case fails.

## Cause and proposed mitigation

`parse_credits()` extracts unsigned digit sequences using `re.findall(r"\d+", text)`.
The minus sign is lost before `tuition()` receives the quantity. `tuition()` already
checks 1-30 credits, but `5` passes that check and is multiplied by 450,000.

Preserve signed numeric values or explicitly reject negative credit tokens before
calculating the fee. Review negative retake quantities too. Keep normal inputs
such as 18 credits and 2 retakes working; test the 0/1/30/31 boundaries.

## Fix and regression test

- Fix commit/PR: pending; coordinate with the Part E owner.
- Proposed regression: `test_negative_credit_input_produces_no_amount`.
- No implemented mitigation or passing regression test is claimed here.
