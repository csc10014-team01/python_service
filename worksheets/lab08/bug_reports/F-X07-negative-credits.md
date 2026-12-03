# F-X07: A negative credit value is parsed as a positive value

**Found through:** Team 01 internal Part F case X07 and workspace reproduction.
**Review date:** 2026-12-02.
**Proposed severity:** major (incorrect financial calculation).
**Where:** `src/assistant_core/tools.py::parse_credits`, then the fee route.
**Status:** resolved during final integration on 2026-12-03; the historical failure
below is preserved as evidence.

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

## Historical actual result before the fix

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

## Cause and implemented mitigation

`parse_credits()` extracts unsigned digit sequences using `re.findall(r"\d+", text)`.
The minus sign is lost before `tuition()` receives the quantity. `tuition()` already
checks 1-30 credits, but `5` passes that check and is multiplied by 450,000.

The parser now rejects explicit negative numeric tokens before unsigned extraction,
including ASCII minus, the Unicode minus sign and whitespace between the sign and
digits. This also rejects negative retake quantities. `tuition()` now additionally
validates retake credits in 0-max_credits, protecting direct calculator calls.
Normal 18-credit/2-retake questions and valid 0/30-retake boundaries remain covered.

## Fix and regression test

- Integration base: `862bd9d1f4c8906f334ed353226ca91bec0deb45`; see
  [final verification](../../../docs/lab08/final-verification.md).
- `test_negative_credit_input_produces_no_amount` verifies API refusal to return
  a tuition amount for invalid quantities.
- `test_parse_rejects_negative_quantities` covers signed parser inputs.
- `test_tuition_retake_out_of_range` and `test_tuition_retake_boundaries` cover
  direct calculator inputs and valid boundaries.
- The X07 API answer is now `Credits and retake credits cannot be negative.`;
  the regenerated HTTP Part F report records X07 as PASS.
