# CI Evidence — Online Bookstore

Workflow file: `.github/workflows/tests.yml` (unchanged from the starter).

## Workflow inspection

| Item | Value |
|---|---|
| Trigger | `push`, `pull_request` |
| Runner | `ubuntu-latest` |
| Python | 3.12 via `actions/setup-python@v5` |
| Dependency installation | `python -m pip install -r requirements.txt` |
| Tests and coverage | `python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml` |
| Artifact | `coverage.xml` uploaded with `actions/upload-artifact@v4`, `if: always()`, name `coverage` |

## Recorded runs

| Run | Head commit | Purpose | Result | Link |
|---|---|---|---|---|
| 51883707701 | `bdbf858` | Initial baseline push and persistent plan | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51883707701 |
| 51883795701 | `8cc6216` | Baseline record documentation | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51883795701 |
| 51885124107 | `6eb2fa2` | Expanded suite against original implementation (expected defect failures) | failure | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885124107 |
| 51885302611 | `9734729` | Corrected implementation and expanded suite | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885302611 |
| 51885386280 | `6d08200` | Temporary shipping threshold fault (`>=` changed to `>`) | failure | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885386280 |
| 51885438788 | `79fb352` | Restore shipping threshold after fault demonstration | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885438788 |
| 51885592987 | `4cbd50e` | Mutation experiment script and logs | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885592987 |

## Fault demonstration

- Temporary fault commit: `6d08200` changed `bookstore/pricing.py` line 16 from `if subtotal >= 15000:` to `if subtotal > 15000:`.
- Expected detection: `test_p_ship_02_free_threshold_boundary[15000-False-False-0]` and related totals fail at the 15000 boundary.
- CI run 51885386280 failed as expected.
- Restore commit: `79fb352` returned the line to `>= 15000`; CI run 51885438788 passed.
- No temporary fault remains in the current application code.
