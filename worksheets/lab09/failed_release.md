# Lab 9 H1 — Simulate a failed release

Branch: `test/failed-release` → `main`

Pull request: https://github.com/csc10014-team01/python_service/pull/49

I changed the expected value of `settings.max_credits` from `30` to `31` in `tests/test_config.py::test_defaults_work_without_api_key`. The application still returned the correct default of 30.

| Question | Answer |
|---|---|
| Which job failed and at which step? | Job `test` failed at step **Run core tests** in the red GitHub Actions run. |
| What was the key error? | `AssertionError: assert 30 == 31`. The test expected `31`, while the application correctly returned the default value `30`. |
| Did the Docker job run? | No. Job `docker` was skipped because it declares `needs: test`, and the `test` job failed. |
| Could the change be merged with branch protection enabled? | If branch protection requires the `test` check to pass, the failing version cannot be merged through a regular merge. The screenshots also show that an approving review is required. |
| How was the failure fixed? | Restored the expected value from `31` to `30` in `tests/test_config.py::test_defaults_work_without_api_key`. Fix commit: [3fc3138](https://github.com/csc10014-team01/python_service/commit/3fc3138325e9b2e1d3ddf75f940677c7550f379b). After the fix, both `test` and `docker` passed. |

## GitHub Actions evidence

### Red run — intentional failure

- Commit: `d8f0b4b`.
- Job `test`: failed at **Run core tests**.
- Job `docker`: skipped.
- [Open the failed run](https://github.com/csc10014-team01/python_service/actions/runs/48512829378).

![Failed test and skipped Docker job](./ci-red.jpg)

![Assertion failure: assert 30 == 31](./ci-red-log.jpg)

### Green run — after the fix

- Fix commit: `3fc3138`.
- Jobs `test` and `docker`: both passed.
- [Open the successful run](https://github.com/csc10014-team01/python_service/actions/runs/48517688159).

![Successful test and Docker jobs](./ci-green.jpg)

## Local verification

The intentionally broken commit produced 1 failed test and 151 passing tests in the core suite. After restoring the assertion, all 152 core tests and all 18 Lab04 API tests passed.
