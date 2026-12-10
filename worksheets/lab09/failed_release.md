# Lab 9 H1 — Simulate a failed release

Branch: `test/failed-release` → `main`

Pull request: https://github.com/csc10014-team01/python_service/pull/49

I changed the expected value of `settings.max_credits` from `30` to `31` in `tests/test_config.py::test_defaults_work_without_api_key`. The application still returned the correct default of 30.

| Question | Answer |
|---|---|
| Which job failed and at which step? | Expected on GitHub Actions: job `test`, step **Run core tests**. [Confirm on the red run.] |
| What was the key error? | Local reproduction: `AssertionError: assert 30 == 31`. [Confirm against the GitHub Actions log.] |
| Did the Docker job run? | Expected to be skipped because `docker` declares `needs: test`. [Confirm on the red run.] |
| Could the change be merged with branch protection enabled? | A rule requiring the `test` check to pass would block a regular merge while it fails. |
| How was the failure fixed? | Reverted the test-only change, restoring the expected value to `30`. [Add fix commit URL.] |

## GitHub Actions evidence

- **Red run**

![CI đỏ](./ci-red.jpg)

![Log lỗi — AssertionError: assert 30 == 31](./ci-red-log.jpg)

- **Green run**

![CI xanh](./ci-green.jpg)

## Local verification

The intentionally broken commit produced 1 failed test and 151 passing tests in the core suite. After restoring the assertion, all 152 core tests and all 18 Lab04 API tests passed.
