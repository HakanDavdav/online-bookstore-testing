# Online Bookstore — Persistent Project Plan

Last updated: 2026-12-26 (Europe/Istanbul)
Workspace: `/root/bookstore_project`
Repository: `https://github.com/HakanDavdav/online-bookstore-testing` (public, default branch `main`)

This file is the durable English record of the delivery plan. The supplied starter implementation is the subject under test, not the specification. Every requirement below comes from the project brief.

## 1. Goal

Evaluate and improve the reliability of the supplied Python bookstore application using systematic test design, reproducible evidence, disciplined defect correction, coverage analysis, a controlled mutation experiment, and CI-based regression evidence. Deliver the corrected application, the expanded test suite, and one English report by 2026-12-28.

## 2. Team and responsibilities

| Person | GitHub | Primary responsibilities |
|---|---|---|
| Hakan Davdav | `HakanDavdav` | Repository and CI, baseline preservation, coverage and mutation tooling, evidence packaging, final package check |
| Mahmut Esat Kocabey | `EsatKocabey` | Test design analysis, test implementation, defect reproduction, defect fixes, report drafting |

Both members review each other's work, understand every test and result, and share ownership of the suite. Each defect fix is a separate commit and records the reproducing test.

## 3. Authoritative functional requirements

Monetary values are integer cents. Inputs are booleans, integers, and strings as defined by the brief. Zero is a valid subtotal; negative subtotals must raise `ValueError`.

### Pricing

- Discount: premium gets 15% for subtotal >= 10000, otherwise 10%. Non-premium gets 5% with a coupon, otherwise 0%. Discounts never stack.
- Shipping: free for subtotal >= 15000. Below that: premium 500, non-premium express 1500, otherwise 1000.
- Order total: `subtotal - floor(subtotal * rate / 100) + shipping`. Shipping eligibility uses the original subtotal.

### Inventory and order lifecycle

- `place` requires a unique order ID, existing SKU, positive quantity, positive unit price, and sufficient stock. Ordering exactly the available stock is allowed.
- Invalid orders raise `ValueError` and must not modify stock or orders.
- A successful order decreases stock, stores the calculated total, and enters `PLACED`.
- Only `PLACED` orders can be shipped or cancelled.
- `ship`: `PLACED -> SHIPPED`, stock unchanged.
- `cancel`: `PLACED -> CANCELLED`, reserved stock restored exactly once.
- `SHIPPED` and `CANCELLED` are terminal. Invalid transitions raise `ValueError` without side effects.
- `ship`/`cancel` on an unknown order ID raise `KeyError`.

## 4. Delivery schedule

The three-week brief is compressed into the fixed 2026-12-26 to 2026-12-28 delivery window. Phases stay in order and every number in the report must come from actual runs.

### Day 1 — 2026-12-26: baseline and planning

- Preserve the untouched starter as the initial commit (including `.github`).
- Record the starter baseline: 2 starter tests, baseline run result, baseline coverage.
- Create this plan and the test-design document skeleton.
- Confirm CI workflow: trigger, runner, Python 3.12, installation, tests, coverage, artifact upload.

### Day 2 — 2026-12-27: Phase A and Phase B

Phase A:
- Equivalence partitions and boundary values for subtotal, quantity, unit price, stock, and flags.
- Complete and reduced decision tables for discount and shipping separately (threshold condition + two booleans; negative subtotal handled separately; justify reductions and use don't-care symbols).
- State-transition table for the order lifecycle, including invalid transitions.
- Pytest tests derived from the designs, with meaningful assertions, `pytest.raises`, independent fixtures, and requirement traceability IDs.

Phase B:
- Run expanded tests against the original implementation and record every failure before any fix.
- Document each confirmed defect: requirement, reproducing test, expected result, actual result, proposed correction.
- Fix confirmed defects in separate Git commits; keep the original baseline accessible; never weaken assertions.
- Measure statement and branch coverage before and after expansion; explain missed statements and branch outcomes; calculate both percentages separately.
- Controlled mutation experiment: at least 8 single-change mutants using relational, arithmetic, Boolean, or constant replacement operators; one mutant at a time with baseline restored after each run; no active mutant committed.
- Record mutant ID, file and line, original and modified expression, outcome, and classification (killed, survived, equivalent, invalid, timeout). Run the starter suite and expanded suite against the same mutants on a passing corrected baseline. Record killing tests where applicable.
- Mutation score = killed / (killed + non-equivalent survived) * 100; report excluded categories separately; do not assume survival means equivalence; add tests for surviving non-equivalent mutants and repeat.

### Day 3 — 2026-12-28: Phase C, report, and submission

Phase C:
- Inspect and document the supplied workflow.
- Record three CI runs: successful baseline, temporary fault detected by tests, restored successful run.
- Create a separate flaky/order-dependent test demonstration, explain its cause, repair it through isolation or controlled dependencies, run at least 10 times before and after, and remove intentionally unstable tests from the final suite.

Final delivery:
- Single English report (PDF or DOCX): names, student IDs, repository link, contribution statement, test designs, traceability, defect reports, coverage calculations, mutation table, CI evidence, flaky-test investigation, conclusion on most effective tests, coverage versus fault detection, CI value, and limitations.
- Supporting evidence: terminal outputs, coverage reports, CI screenshots or run links, reproducible mutation log, test run instructions.
- One ZIP submitted on Teams containing the final application and all test files, `requirements.txt`, `README.md`, `.github/workflows/tests.yml`, the report, and supporting evidence. Exclude virtual environments, caches, and credentials.

## 5. XP working agreements

- Test-first cycle: write a failing test (`[RED]`), make it pass (`[GREEN]`), improve structure (`[REFACTOR]`).
- Small, frequent commits; one defect per fix commit; initial baseline commit is never rewritten.
- Short-lived branches and pull requests with review by the other member; `main` stays releasable.
- CI runs on every push and pull request; a red build is fixed before new scope is added.
- Simple design, collective ownership, continuous integration, and honest reporting; no fabricated results and no hidden failures.
- Definition of done: requirement mapped, test passes, negative paths covered, coverage and CI evidence captured, no secrets committed.

## 6. Planned repository artifacts

- `PLAN.md` — this persistent plan.
- `docs/test-design.md` — equivalence partitions, boundary values, decision tables, state-transition table, traceability matrix.
- `docs/defect-log.md` — confirmed defects with reproduction, expected/actual, correction, and commit reference.
- `docs/coverage-report.md` — statement and branch coverage before/after with gap analysis.
- `docs/mutation-log.md` — mutant table, classifications, starter versus expanded results, killing tests, score calculation.
- `docs/ci-evidence.md` — workflow inspection and links/results for the three CI runs.
- `docs/flaky-test-investigation.md` — deliberately unstable test demonstration, root cause, repair, 10-run before/after results.
- `tests/` — starter tests preserved and expanded requirement-driven tests.
- Final report and evidence archive assembled into the submission ZIP outside the repository as needed.

## 7. Test design identifiers and traceability

Every test carries a stable ID and maps to one requirement. Test classes follow the design artifacts:

- `P-DISC-*`: discount rate partitions and boundaries.
- `P-SHIP-*`: shipping fee partitions and boundaries.
- `P-TOTAL-*`: order total, rounding, and shipping threshold interaction.
- `O-PLACE-*`: valid/invalid placement, stock boundaries, duplicate IDs, no-side-effect checks.
- `O-STATE-*`: ship/cancel transitions, terminal states, cancellation stock restoration, unknown IDs.

## 8. Mutation experiment protocol

- Baseline: corrected implementation plus a passing expanded suite (and the starter suite for comparison).
- Apply one mutation at a time, run both suites, restore the original file before the next mutant.
- Mutant operators: relational (`>=` to `>`, `<` to `<=`), arithmetic (`+` to `-`, `*` to `//`), Boolean (`and` to `or`, flag negation), constant replacement (`10000` to `1000`, `15` to `10`, etc.).
- Record status per suite and classify killed, non-equivalent survived, equivalent, invalid, or timeout. Justify every equivalent/invalid classification; never use equivalence to excuse a survivor without evidence.
- Add tests targeting surviving non-equivalent mutants and rerun the experiment.
- Explain the difference between coverage and mutation score in the report.

## 9. CI protocol

- Inspect `.github/workflows/tests.yml`: push/pull_request trigger, `ubuntu-latest`, Python 3.12, dependency installation, pytest with branch coverage, coverage XML artifact upload.
- Run 1: baseline after starter push.
- Run 2: introduce a temporary fault that the suite must detect; record the failing logs and restore the code afterward.
- Run 3: confirmed green run after restoration.
- Preserve run links, screenshots/logs, and artifact references for the report.

## 10. Flaky-test protocol

- Create a separate demonstration test that is order-dependent or timing/shared-state dependent; explain why it is unstable.
- Repair it by isolating state or controlling dependencies.
- Run the unmodified and repaired test at least 10 times each and record the outcomes.
- Do not leave intentionally unstable tests in the final suite.

## 11. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Compressed 3-day window | Parallelize documentation and evidence capture; keep scope fixed to the authoritative requirements |
| Wrong Python environment locally | Use Python 3.12 in CI as the authoritative test environment; record local tool limitations honestly |
| Accidentally weakening tests | Review each assertion against the requirement; keep baseline commit unchanged |
| Missing mutation survivors | Classify every survivor explicitly and add tests for non-equivalent ones |
| Secrets or personal data in a public repository | Never commit tokens, credentials, student IDs, or environment files |
| Incomplete evidence | Keep logs, coverage XML, CI run links, and mutation records under versioned evidence files |

## 12. Baseline record (Day 1)

- Starter baseline commit: `94dd0ef` (`chore: preserve starter baseline`) — original files unchanged, including `.github/workflows/tests.yml`.
- Plan commit: `bdbf858` (`docs: add persistent project plan`).
- Starter tests preserved: `test_standard_shipping`, `test_order_reduces_stock` (2 tests).
- Baseline CI run (push, Python 3.12): success — https://github.com/HakanDavdav/online-bookstore-testing/actions/runs/51883707701
- Local note: Python 3.12 and pip are not installed on the workstation; CI is the authoritative Python 3.12 environment. Coverage baseline and artifacts are to be extracted from the workflow run before Phase B measurements.
