# Coverage Report — Online Bookstore

Environment: Python 3.12.16, pytest 8.4.2, pytest-cov 7.1.0, coverage 7.18.0.
Command: `python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml`
Counts were extracted from `coverage.xml` (`line-rate` and `branch-rate`) and the terminal report.

## Summary

| Suite / state | Tests | Statements covered | Statement % | Branch outcomes covered | Branch % |
|---|---|---|---|---|---|
| Starter suite on original code (baseline) | 2 passed | 30 / 50 | 60.00% | 11 / 26 | 42.31% |
| Expanded suite on original code (before fixes) | 75 passed, 6 failed | 50 / 50 | 100.00% | 26 / 26 | 100.00% |
| Expanded suite on corrected code (after fixes) | 81 passed | 50 / 50 | 100.00% | 26 / 26 | 100.00% |

The terminal report's combined `Cover` column (54% baseline) is neither statement coverage nor branch coverage; the two metrics are calculated separately above.

## File-level detail

| File | Baseline statements | Baseline branches | After statements | After branches |
|---|---|---|---|---|
| `bookstore/orders.py` | 15 / 27 = 55.56% | 3 / 10 = 30.00% | 27 / 27 = 100.00% | 10 / 10 = 100.00% |
| `bookstore/pricing.py` | 15 / 23 = 65.22% | 8 / 16 = 50.00% | 23 / 23 = 100.00% | 16 / 16 = 100.00% |
| `bookstore/__init__.py` | 0 / 0 = 100% | 0 / 0 = 100% | 0 / 0 = 100% | 0 / 0 = 100% |
| **Total** | **30 / 50 = 60.00%** | **11 / 26 = 42.31%** | **50 / 50 = 100.00%** | **26 / 26 = 100.00%** |

Starter baseline missing statements:
- `orders.py`: lines 11, 13, 15, 23-26, 29-33 (error paths, successful placement, ship and cancel not exercised by the two starter tests).
- `pricing.py`: lines 3, 5, 7, 9, 15, 17, 19, 21 (negative subtotal errors, premium/coupon branches, shipping branch outcomes).

## Interpretation

- Extending the suite from 2 to 81 tests raised statement coverage from 60.00% to 100.00% and branch coverage from 42.31% to 100.00% (measured after fixes; the expanded suite already executed all lines and branches against the original code).
- The expanded suite executed 100% of statements and branches while still failing 6 tests against the original implementation. This shows that high coverage measures execution, not assertion strength or correctness; the defects were detected by boundary and state-transition assertions.
- Remaining gaps after fixes: none in executable lines or branch outcomes of `bookstore/`. Input types outside the brief (non-integer/Boolean/string misuse) are intentionally out of scope and not counted by coverage.
- Evidence files: `evidence/01-baseline-starter.txt`, `evidence/02-expanded-before-fix.txt`, `evidence/03-after-fix.txt`, and `coverage.xml` generated locally.
