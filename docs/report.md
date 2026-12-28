# Online Bookstore — Test Engineering Project Report

**Course:** Software Engineering — Test Engineering Project
**Date:** December 2026
**Repository:** https://github.com/HakanDavdav/online-bookstore-testing

## 1. Team, repository, and contributions

| Student ID | Name | GitHub | Contribution |
|---|---|---|---|
| 220316066 | Hakan Davdav | HakanDavdav | Repository setup, baseline preservation, CI workflow operation and evidence, defect fixes in separate commits, coverage and mutation tooling, temporary CI fault experiment, final package verification |
| 210316062 | Mahmut Esat Kocabey | EsatKocabey | Equivalence-partition/BVA design, decision tables and state-transition table, requirement-driven pytest implementation, defect reproduction and documentation, coverage analysis, flaky-test investigation, report drafting |

Both members reviewed the expanded suite, the defect corrections, the coverage calculations, the mutation results, and the final report. The repository is public, the default branch is `main`, and the starter implementation is preserved unchanged in the initial commit. The starter files include the hidden `.github/workflows/tests.yml`.

## 2. Setup and baseline

- Python environment used for local evidence: Python 3.12.16 with pytest 8.4.2, pytest-cov 7.1.0, and coverage 7.18.0.
- CI environment: `ubuntu-latest` with Python 3.12 through `actions/setup-python@v5`.
- Baseline commit `94dd0ef` preserves the supplied starter application, starter tests, README, requirements, and CI workflow without modification.
- Starter tests: `test_standard_shipping` and `test_order_reduces_stock` (2 test cases). Both pass.

### Baseline coverage

| Metric | Covered / total | Percentage |
|---|---|---|
| Statement coverage | 30 / 50 | 60.00% |
| Branch coverage | 11 / 26 | 42.31% |
| Terminal report combined Cover | 30 / 50 statements plus 11 / 26 branches | 54% (neither metric) |

Baseline missing statements were `orders.py` lines 11, 13, 15, 23-26, 29-33 and `pricing.py` lines 3, 5, 7, 9, 15, 17, 19, 21. These are error paths, successful placement, shipping/discount branches, and the entire ship/cancel lifecycle.

## 3. Authoritative functional requirements used as the oracle

- Pricing: negative subtotal raises `ValueError`; zero is valid. Premium discount is 15% for subtotal >= 10000, otherwise 10%. Non-premium discount is 5% with a coupon, otherwise 0%. Discounts never stack. Shipping is free at subtotal >= 15000; below that, premium costs 500, non-premium express costs 1500, and other shipping costs 1000. Total = subtotal - floor(subtotal * rate / 100) + shipping; shipping eligibility uses the original subtotal.
- Inventory/lifecycle: unique order ID, existing SKU, positive quantity, positive unit price, sufficient stock. Ordering exactly the available stock is allowed. Invalid orders raise `ValueError` and must not change stock or orders. A successful order decreases stock, stores the total, and enters `PLACED`. Only `PLACED` orders can be shipped or cancelled. Ship changes status to `SHIPPED` without changing stock. Cancel changes status to `CANCELLED` and restores reserved stock exactly once. `SHIPPED` and `CANCELLED` are terminal; invalid transitions raise `ValueError` without state or stock changes. Unknown order IDs raise `KeyError` for ship/cancel.

## 4. Phase A — Systematic test design

The full design document is `docs/test-design.md`. The summary below shows the equivalence partitions, boundary values, complete and reduced decision tables, the lifecycle table, and traceability.

### 4.1 Equivalence partitions and boundary values

| Area | Partitions and boundaries | Representative values |
|---|---|---|
| Subtotal | negative invalid; zero valid; discount threshold boundary; shipping threshold boundary | -100, -1, 0, 9999, 10000, 10001, 14999, 15000, 15001 |
| Discount flags | premium/coupon combinations; no stacking | all 8 combinations; premium=True with coupon=True |
| Quantity | invalid non-positive; valid positive; exact stock; insufficient stock | -1, 0, 1, 2, 5, 6 against stock 5 |
| Unit price | invalid non-positive; valid positive | -1, 0, 1, 2000 |
| SKU / order ID | existing/unknown; unique/duplicate | A, X, O1, O1 again |
| Lifecycle | PLACED/SHIPPED/CANCELLED states; ship/cancel; unknown order | valid transitions and all invalid transitions |

### 4.2 Discount decision table

Conditions: T = subtotal >= 10000, P = premium, C = coupon. Negative subtotal is handled separately and raises `ValueError`.

Complete table:

| Rule | T | P | C | Discount rate |
|---|---|---|---|---|
| D1 | false | false | false | 0% |
| D2 | false | false | true | 5% |
| D3 | false | true | false | 10% |
| D4 | false | true | true | 10% |
| D5 | true | false | false | 0% |
| D6 | true | false | true | 5% |
| D7 | true | true | false | 15% |
| D8 | true | true | true | 15% |

Reduced table (`-` = don't care):

| Rule | T | P | C | Rate | Merged rows | Justification |
|---|---|---|---|---|---|---|
| RD1 | - | false | false | 0% | D1, D5 | Threshold only changes the premium rate |
| RD2 | - | false | true | 5% | D2, D6 | Threshold only changes the premium rate |
| RD3 | false | true | - | 10% | D3, D4 | Coupons never stack with premium |
| RD4 | true | true | - | 15% | D7, D8 | Coupons never stack with premium |

Reduction 8 to 4 rows: for non-premium customers T is irrelevant because the non-premium rate depends only on the coupon; for premium customers C is irrelevant because discounts do not stack.

### 4.3 Shipping decision table

Conditions: T = subtotal >= 15000, P = premium, E = express. Negative subtotal is handled separately and raises `ValueError`.

Complete table:

| Rule | T | P | E | Shipping fee |
|---|---|---|---|---|
| S1 | false | false | false | 1000 |
| S2 | false | false | true | 1500 |
| S3 | false | true | false | 500 |
| S4 | false | true | true | 500 |
| S5 | true | false | false | 0 |
| S6 | true | false | true | 0 |
| S7 | true | true | false | 0 |
| S8 | true | true | true | 0 |

Reduced table (`-` = don't care):

| Rule | T | P | E | Fee | Merged rows | Justification |
|---|---|---|---|---|---|---|
| RS1 | true | - | - | 0 | S5-S8 | Free shipping at or above threshold regardless of flags |
| RS2 | false | true | - | 500 | S3, S4 | Premium fee below threshold; express does not change it |
| RS3 | false | false | true | 1500 | S2 | Non-premium express below threshold |
| RS4 | false | false | false | 1000 | S1 | Other shipping below threshold |

Reduction 8 to 4 rows: above the threshold both flags are irrelevant; below the threshold premium always pays 500 regardless of express, so E is a don't care for premium below the threshold.

### 4.4 Order lifecycle state-transition table

| Current state | Event | Result | Stock effect |
|---|---|---|---|
| PLACED | ship | SHIPPED | unchanged |
| PLACED | cancel | CANCELLED | restore quantity once |
| SHIPPED | ship | ValueError | unchanged |
| SHIPPED | cancel | ValueError | unchanged |
| CANCELLED | ship | ValueError | unchanged |
| CANCELLED | cancel | ValueError | unchanged |
| unknown order | ship or cancel | KeyError | unchanged |

Invalid placement (duplicate ID, unknown SKU, non-positive quantity/price, insufficient stock) raises `ValueError` and leaves stock and orders unchanged. Ordering exactly the available stock is valid.

### 4.5 Traceability matrix

| Test ID | Requirement | Design technique |
|---|---|---|
| P-DISC-01 | Negative subtotal raises ValueError | EP-SUB-1 |
| P-DISC-02 | Zero subtotal is valid | EP-SUB-2 |
| P-DISC-03 | Premium 15% at subtotal >= 10000 | BV-SUB-1, RD3, RD4 |
| P-DISC-04 | Premium 10% below 10000 | BV-SUB-1, RD3 |
| P-DISC-05 | Non-premium coupon 5% | RD2 |
| P-DISC-06 | Non-premium no coupon 0% | RD1 |
| P-DISC-07 | Premium and coupon do not stack | EP-FLAG-2, RD3, RD4 |
| P-SHIP-01 | Negative subtotal raises ValueError | EP-SUB-1 |
| P-SHIP-02 | Free at subtotal >= 15000 | BV-SUB-2, RS1 |
| P-SHIP-03 | Premium below threshold costs 500 | RS2 |
| P-SHIP-04 | Non-premium express below threshold costs 1500 | RS3 |
| P-SHIP-05 | Standard below threshold costs 1000 | RS4 |
| P-SHIP-06 | Below-threshold flag matrix and precedence | S1-S4, RS2-RS4 |
| P-TOTAL-01 | Total = subtotal - floor discount + shipping | Rules 4.2, 4.3 |
| P-TOTAL-02 | Discount floored to whole cents | floor rule |
| P-TOTAL-03 | Shipping eligibility uses original subtotal | BV-SUB-2 |
| P-TOTAL-04 | Zero subtotal total is valid | EP-SUB-2 |
| P-TOTAL-05 | Negative subtotal total raises ValueError | EP-SUB-1 |
| O-PLACE-01 | Valid order reduces stock, stores total, PLACED | EP-STOCK-1, EP-QTY-2, EP-PRICE-2 |
| O-PLACE-02 | Ordering exactly available stock succeeds | BV-STOCK-1 |
| O-PLACE-03 | Insufficient stock rejected without side effects | BV-STOCK-2, BV-STOCK-3 |
| O-PLACE-04 | Non-positive quantity rejected without side effects | EP-QTY-1 |
| O-PLACE-05 | Non-positive unit price rejected without side effects | EP-PRICE-1 |
| O-PLACE-06 | Unknown SKU rejected without side effects | EP-SKU-2 |
| O-PLACE-07 | Duplicate order ID rejected without side effects | EP-ID-2 |
| O-PLACE-08 | Placement uses pricing rules for stored total | Rules 4.2, 4.3 |
| O-SHIP-01 | Ship PLACED changes to SHIPPED, stock unchanged | EP-LIFE-1 |
| O-SHIP-02 | Ship unknown order raises KeyError | EP-LIFE-5 |
| O-SHIP-03 | Ship on terminal state raises ValueError, no side effects | EP-LIFE-3, EP-LIFE-4 |
| O-CANCEL-01 | Cancel PLACED restores reserved stock | EP-LIFE-2 |
| O-CANCEL-02 | Cancel unknown order raises KeyError | EP-LIFE-5 |
| O-CANCEL-03 | Cancel SHIPPED raises ValueError, no stock restore | EP-LIFE-3 |
| O-CANCEL-04 | Cancel CANCELLED raises ValueError, no double restore | EP-LIFE-4 |

## 5. Test implementation

The expanded suite contains 81 collected test cases across three files:

- `tests/test_starter.py` — 2 original starter tests, preserved unchanged.
- `tests/test_pricing.py` — 61 parametrized cases covering discount, shipping, order totals, negative subtotals, zero subtotal, thresholds, rounding, and non-stacking.
- `tests/test_orders.py` — 18 cases covering placement, exact stock boundary, invalid orders with no-side-effect assertions, ship/cancel transitions, terminal states, and unknown IDs.

Tests use meaningful assertions, `pytest.raises`, parametrization, fresh fixtures, and explicit checks that invalid operations do not mutate stock or orders. Tests are named with the traceability IDs above. Command: `python -m pytest -v`.

## 6. Phase B — Defect discovery, correction, and coverage

### 6.1 Failures observed before fixes

The expanded suite was run against the original starter implementation before any code change: 6 failed, 75 passed (81 total). There were three confirmed defects (full details in `docs/defect-log.md`).

| Defect | Requirement | Reproducing test(s) | Expected | Actual | Correction commit |
|---|---|---|---|---|---|
| D-01: premium discount threshold excludes 10000 | Premium gets 15% at subtotal >= 10000 | test_p_disc_03_premium_threshold_boundary[10000-15], test_p_disc_07...[10000-15], test_p_total_01_formula[10000-True-False-False-9000], test_o_place_08 | discount rate 15; total 9000 | rate 10; total 9500 | 65d0412 changes `>` to `>= 10000` in `bookstore/pricing.py` |
| D-02: ordering exact available stock rejected | Exact available stock permitted | test_o_place_02_exactly_available_stock_is_allowed | place quantity 5 on stock 5 succeeds, stock becomes 0 | raises ValueError insufficient stock | b61e17a changes `quantity >= stock` to `quantity > stock` in `bookstore/orders.py` |
| D-03: shipped order can be cancelled | Only PLACED can cancel; SHIPPED terminal | test_o_cancel_03_shipped_order_rejected_without_stock_restore | raises ValueError, status stays SHIPPED, stock stays 3 | cancellation succeeds, status CANCELLED, stock restored to 5 | 694c0d6 changes cancellation guard to status != PLACED in `bookstore/orders.py` |

Evidence before fixes: `evidence/02-expanded-before-fix.txt`. Evidence after fixes: `evidence/03-after-fix.txt` (81 passed). Original code remains accessible at commit `94dd0ef`; no assertions were weakened.

### 6.2 Coverage before and after extending the suite

| Suite / state | Tests | Statements | Statement % | Branches | Branch % |
|---|---|---|---|---|---|
| Starter suite on original code | 2 passed | 30 / 50 | 60.00% | 11 / 26 | 42.31% |
| Expanded suite on original code (before fixes) | 75 passed, 6 failed | 50 / 50 | 100.00% | 26 / 26 | 100.00% |
| Expanded suite on corrected code | 81 passed | 50 / 50 | 100.00% | 26 / 26 | 100.00% |

| File | Baseline statements | Baseline branches | After statements | After branches |
|---|---|---|---|---|
| bookstore/orders.py | 15 / 27 = 55.56% | 3 / 10 = 30.00% | 27 / 27 = 100.00% | 10 / 10 = 100.00% |
| bookstore/pricing.py | 15 / 23 = 65.22% | 8 / 16 = 50.00% | 23 / 23 = 100.00% | 16 / 16 = 100.00% |
| bookstore/__init__.py | 0 / 0 = 100% | 0 / 0 = 100% | 0 / 0 = 100% | 0 / 0 = 100% |

Gap explanation: the starter suite never exercises negative-subtotal errors, premium/coupon discount branches, the full shipping decision table, placement error paths, successful placement totals, ship/cancel paths, terminal-state errors, or cancellation stock restoration. All executable lines and branch outcomes are covered after expansion; type misuse outside the brief is intentionally out of scope. Notably, the expanded suite reached 100% coverage while still failing 6 tests against the original code, proving that coverage is a measure of execution, not correctness.

## 7. Controlled mutation experiment

Script: `scripts/mutation_experiment.py`; raw results: `evidence/mutation-results.json`; full log: `docs/mutation-log.md`. Baseline: corrected implementation with all 81 tests passing. Each mutant was applied alone to a temporary copy, then restored; no active mutant is committed. Mutants use relational, arithmetic, Boolean, constant, and negation replacements.

Mutation score = killed / (killed + non-equivalent survived) x 100.

| ID | Location | Operator | Original | Mutated | Starter | Expanded | Classification |
|---|---|---|---|---|---|---|---|
| M01 | pricing.py:4 | relational | >= 10000 | > 10000 | survived | killed (4) | killed |
| M02 | pricing.py:4 | Boolean | premium and threshold | premium or threshold | survived | killed (15) | killed |
| M03 | pricing.py:5 | constant | return 15 | return 10 | survived | killed (8) | killed |
| M04 | pricing.py:16 | relational | >= 15000 | > 15000 | survived | killed (4) | killed |
| M05 | pricing.py:22 | constant | return 1000 | return 1500 | killed (1) | killed (11) | killed |
| M06 | pricing.py:26 | arithmetic | // 100 | / 100 | survived | killed (2) | killed |
| M07 | pricing.py:27 | arithmetic | + shipping_fee | - shipping_fee | survived | killed (10) | killed |
| M08 | pricing.py:20 | Boolean negation | if express | if not express | killed (1) | killed (15) | killed |
| M09 | orders.py:14 | relational | quantity > stock | quantity >= stock | survived | killed (1) | killed |
| M10 | orders.py:14 | relational | quantity > stock | quantity == stock | survived | killed (3) | killed |
| M11 | orders.py:17 | arithmetic | stock -= quantity | stock += quantity | killed (1) | killed (8) | killed |
| M12 | orders.py:24 | relational | status != PLACED | status == PLACED | survived | killed (3) | killed |
| M13 | orders.py:30 | relational | status != PLACED | status == CANCELLED | survived | killed (1) | killed |
| M14 | orders.py:12 | Boolean | or quantity <= 0 | and quantity <= 0 | survived | killed (2) | killed |
| M15 | orders.py:12 | relational | quantity <= 0 | quantity < 0 | survived | killed (1) | killed |
| M16 | pricing.py:8 | Boolean negation | if coupon | if not coupon | survived | killed (16) | killed |

Summary: 16 mutants; starter suite killed 3 and survived 13, mutation score 18.75%; expanded suite killed 16 and survived 0, mutation score 100%. Excluded categories: equivalent 0, invalid 0, timeout 0. Killing test lists per mutant are in `docs/mutation-log.md`. There were no surviving non-equivalent mutants, so no additional tests were required; surviving-mutant handling was exercised conceptually by the classification rule. Coverage and mutation score differ: coverage measures which code was executed, while mutation score measures whether assertions detect small behavioral changes; here the expanded suite scores 100% on both, while the starter suite has modest coverage and kills only mutants affecting its two direct assertions.

## 8. Phase C — CI and flaky-test investigation

### 8.1 Workflow inspection

`.github/workflows/tests.yml` (unchanged): triggers on `push` and `pull_request`; runs on `ubuntu-latest`; installs Python 3.12 with `actions/setup-python@v5`; runs `python -m pip install -r requirements.txt`; runs `python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml`; uploads `coverage.xml` as artifact `coverage` with `actions/upload-artifact@v4` and `if: always()`.

### 8.2 Recorded CI runs

| Run | Head | Purpose | Result | Link |
|---|---|---|---|---|
| 51883707701 | bdbf858 | Initial baseline push and plan | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51883707701 |
| 51883795701 | 8cc6216 | Baseline record | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51883795701 |
| 51885124107 | 6eb2fa2 | Expanded tests against original code (expected defect failures) | failure | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885124107 |
| 51885302611 | 9734729 | Corrected implementation | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885302611 |
| 51885386280 | 6d08200 | Temporary shipping threshold fault (`>=` to `>`) | failure | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885386280 |
| 51885438788 | 79fb352 | Restore threshold after fault demonstration | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885438788 |
| 51885592987 | 4cbd50e | Mutation experiment script and results | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885592987 |
| 51885699160 | 12e5f6a | Flaky-test investigation and repair | success | https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51885699160 |

The temporary fault commit `6d08200` changed `bookstore/pricing.py` line 16 from `>= 15000` to `> 15000`; the workflow failed on boundary tests and was restored by `79fb352`, after which CI passed. Current application code contains no temporary fault. Detailed evidence is in `docs/ci-evidence.md`.

### 8.3 Flaky / order-dependent test investigation

A separate demonstration test (not part of `tests/`) used shared mutable module-level list `state = []`: `test_a_reserve` appended to `state`, and `test_b_expects_clean_state` asserted `state == []`. Running `test_b` alone passed, but running the file in declaration order failed on all 10 repetitions because `test_a` polluted the shared state. The repair added an autouse fixture that clears `state` before and after each test, isolating every test. After repair, the file passed on all 10 repetitions. The recording script and evidence are `scripts/flaky_experiment.py`, `evidence/flaky-before.txt`, `evidence/flaky-after.txt`, and `docs/flaky-test-investigation.md`. The final test suite contains no intentionally unstable test.

## 9. Conclusion

- **Most effective tests:** boundary tests at the discount threshold 10000 and shipping threshold 15000, the exact-stock boundary test, total integration tests, and state-transition tests (especially cancelling a SHIPPED order) were the most effective. They directly caught all three seeded defects and killed boundary/relational mutants.
- **Coverage versus fault detection:** the expanded suite achieved 100% statement and branch coverage while still failing 6 tests against the original code; therefore high coverage did not guarantee fault detection. Assertion strength and negative-path/boundary design mattered. Conversely, mutation score showed the expanded suite killed all 16 mutants, while the starter suite killed only 3 of 16 despite passing.
- **CI contribution:** CI ran the full suite and coverage on every push, automatically exposed the defect commit and the temporary threshold fault, and confirmed green builds after corrections. Run links provide reproducible regression evidence.
- **Limitations:** this experiment covers the brief's scoped inputs (booleans, integers, strings); input type misuse is out of scope. The mutation sample is hand-selected (16 mutants) rather than exhaustive, and equivalent-mutant classification remains a manual judgment; no survivors occurred here. Local evidence used Python 3.12.16 installed through a local toolchain, while CI uses the authoritative GitHub-hosted Python 3.12; numerical results may vary slightly with tool versions. Flaky demonstration used deterministic order dependence rather than timing randomness.

## 10. Reproducibility instructions

```text
git clone https://github.com/HakanDavdav/online-bookstore-testing.git
cd online-bookstore-testing
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
python scripts/mutation_experiment.py
python scripts/flaky_experiment.py
```

The repository contains `PLAN.md`, `docs/` design and analysis files, `evidence/` terminal and JSON logs, `scripts/` reproduction scripts, `tests/`, `bookstore/`, `requirements.txt`, `README.md`, and `.github/workflows/tests.yml`. The submission ZIP additionally contains this report and coverage output.

## Appendix — Evidence index

- `docs/test-design.md` — complete partitions, boundaries, decision tables, state table, traceability.
- `docs/defect-log.md` — defect reports and resolution commits.
- `docs/coverage-report.md` — coverage calculations and interpretation.
- `docs/mutation-log.md` and `evidence/mutation-results.json` — full mutation table and killing tests.
- `docs/ci-evidence.md` — workflow inspection and run links.
- `docs/flaky-test-investigation.md` — before/after 10-run evidence.
- `evidence/01-baseline-starter.txt`, `evidence/02-expanded-before-fix.txt`, `evidence/03-after-fix.txt` — terminal outputs.
- `evidence/flaky-before.txt`, `evidence/flaky-after.txt` — flaky repetition logs.
