# Defect Log — Online Bookstore

All failures below were observed by running the expanded suite against the original starter implementation before any correction. The starter baseline is preserved in commit `94dd0ef`.

## Summary

| Defect | File | Requirement violated | Status |
|---|---|---|---|
| D-01 | `bookstore/pricing.py` | Premium discount at subtotal >= 10000 | Fixed in `65d0412` |
| D-02 | `bookstore/orders.py` | Ordering exactly available stock is allowed | Fixed in `b61e17a` |
| D-03 | `bookstore/orders.py` | Only PLACED orders can be cancelled; SHIPPED is terminal | Fixed in `694c0d6` |

Run summary before fixes: **6 failed, 75 passed** (81 tests total).
Run summary after fixes: **81 passed**, 100% statement and 100% branch coverage.

## D-01 — Premium discount threshold excludes 10000

- Requirement: Premium customers receive 15% discount for subtotals of at least 10,000 cents.
- Location: `bookstore/pricing.py:5`
- Original expression: `if premium and subtotal > 10000:`
- Reproducing tests:
  - `test_p_disc_03_premium_threshold_boundary[10000-15]`
  - `test_p_disc_07_premium_and_coupon_do_not_stack[10000-15]`
  - `test_p_total_01_formula[10000-True-False-False-9000]`
  - `test_o_place_08_stored_total_uses_pricing_rules`
- Expected: premium subtotal 10000 receives 15% discount; `order_total(10000, True, False, False) == 9000`.
- Actual: `discount_rate(10000, True, False) == 10`; total is 9500. The boundary value is excluded.
- Proposed correction: compare with `>= 10000`.

## D-02 — Exact available stock is rejected

- Requirement: Ordering exactly the available stock is permitted.
- Location: `bookstore/orders.py:13`
- Original expression: `if quantity >= self.stock[sku]:`
- Reproducing test: `test_o_place_02_exactly_available_stock_is_allowed`
- Expected: `shop.place('O1', 'A', 5, 1000)` on stock 5 succeeds and leaves stock 0.
- Actual: raises `ValueError('insufficient stock')`.
- Proposed correction: reject only when `quantity > self.stock[sku]`.

## D-03 — Shipped order can be cancelled

- Requirement: Only PLACED orders can be shipped or cancelled. SHIPPED and CANCELLED are terminal states; invalid transitions raise `ValueError` and must not change state or inventory.
- Location: `bookstore/orders.py:29`
- Original expression: `if order['status'] == 'CANCELLED':`
- Reproducing test: `test_o_cancel_03_shipped_order_rejected_without_stock_restore`
- Expected: cancelling a SHIPPED order raises `ValueError`; status remains SHIPPED and stock remains 3.
- Actual: cancellation succeeds, status becomes CANCELLED, and stock is incorrectly restored from 3 to 5.
- Proposed correction: reject cancellation unless status is `PLACED` (`order['status'] != 'PLACED'`).

## Resolution verification

- `65d0412` — `fix: include boundary in premium discount threshold` (D-01).
- `b61e17a` — `fix: allow ordering exactly available stock` (D-02).
- `694c0d6` — `fix: reject cancellation of non-placed orders` (D-03).
- After all three fixes: `python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing` reports **81 passed** and 100% statement and branch coverage. Output: `evidence/03-after-fix.txt`.
- The original starter baseline remains available at commit `94dd0ef`.
