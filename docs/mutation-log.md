# Mutation Experiment Log — Online Bookstore

Baseline: corrected implementation at the current HEAD, with all 81 expanded tests passing.
Mutants were applied one at a time to temporary copies of the repository; no active mutant is committed.
Reproduction script: `scripts/mutation_experiment.py`. Raw results: `evidence/mutation-results.json`.

## Summary

- Mutants: 16
- Starter suite: 3 killed, 13 survived; mutation score = 18.75%
- Expanded suite: 16 killed, 0 survived; mutation score = 100.0%
- Excluded classifications: equivalent = 0, invalid = 0, timeout = 0

Mutation score = killed / (killed + non-equivalent survived) * 100.

## Mutant table

| ID | Location | Operator | Original | Mutated | Starter | Expanded | Classification |
|---|---|---|---|---|---|---|---|
| M01 | `bookstore/pricing.py:4` | relational | `if premium and subtotal >= 10000:` | `if premium and subtotal > 10000:` | survived (0) | killed (4) | killed |
| M02 | `bookstore/pricing.py:4` | Boolean | `if premium and subtotal >= 10000:` | `if premium or subtotal >= 10000:` | survived (0) | killed (15) | killed |
| M03 | `bookstore/pricing.py:5` | constant | `return 15` | `return 10` | survived (0) | killed (8) | killed |
| M04 | `bookstore/pricing.py:16` | relational | `if subtotal >= 15000:` | `if subtotal > 15000:` | survived (0) | killed (4) | killed |
| M05 | `bookstore/pricing.py:22` | constant | `return 1000` | `return 1500` | killed (1) | killed (11) | killed |
| M06 | `bookstore/pricing.py:26` | arithmetic | `discount = subtotal * discount_rate(subtotal, premium, coupon) // 100` | `discount = subtotal * discount_rate(subtotal, premium, coupon) / 100` | survived (0) | killed (2) | killed |
| M07 | `bookstore/pricing.py:27` | arithmetic | `return subtotal - discount + shipping_fee(subtotal, premium, express)` | `return subtotal - discount - shipping_fee(subtotal, premium, express)` | survived (0) | killed (10) | killed |
| M08 | `bookstore/pricing.py:20` | Boolean negation | `if express:` | `if not express:` | killed (1) | killed (15) | killed |
| M09 | `bookstore/orders.py:14` | relational | `if quantity > self.stock[sku]:` | `if quantity >= self.stock[sku]:` | survived (0) | killed (1) | killed |
| M10 | `bookstore/orders.py:14` | relational | `if quantity > self.stock[sku]:` | `if quantity == self.stock[sku]:` | survived (0) | killed (3) | killed |
| M11 | `bookstore/orders.py:17` | arithmetic | `self.stock[sku] -= quantity` | `self.stock[sku] += quantity` | killed (1) | killed (8) | killed |
| M12 | `bookstore/orders.py:24` | relational/equality | `if order['status'] != 'PLACED':` | `if order['status'] == 'PLACED':` | survived (0) | killed (3) | killed |
| M13 | `bookstore/orders.py:30` | relational/equality | `if order['status'] != 'PLACED':` | `if order['status'] == 'CANCELLED':` | survived (0) | killed (1) | killed |
| M14 | `bookstore/orders.py:12` | Boolean | `if sku not in self.stock or quantity <= 0 or unit_price <= 0:` | `if sku not in self.stock and quantity <= 0 or unit_price <= 0:` | survived (0) | killed (2) | killed |
| M15 | `bookstore/orders.py:12` | relational | `if sku not in self.stock or quantity <= 0 or unit_price <= 0:` | `if sku not in self.stock or quantity < 0 or unit_price <= 0:` | survived (0) | killed (1) | killed |
| M16 | `bookstore/pricing.py:8` | Boolean negation | `if coupon:` | `if not coupon:` | survived (0) | killed (16) | killed |

## Killing tests

### M01 — `bookstore/pricing.py:4`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_08_stored_total_uses_pricing_rules, tests/test_pricing.py::test_p_disc_03_premium_threshold_boundary[10000-15], tests/test_pricing.py::test_p_disc_07_premium_and_coupon_do_not_stack[10000-15], tests/test_pricing.py::test_p_total_01_formula[10000-True-False-False-9000]

### M02 — `bookstore/pricing.py:4`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_pricing.py::test_p_disc_02_zero_subtotal_is_valid, tests/test_pricing.py::test_p_disc_03_premium_threshold_boundary[9999-10], tests/test_pricing.py::test_p_disc_04_premium_below_threshold[0], tests/test_pricing.py::test_p_disc_04_premium_below_threshold[1], tests/test_pricing.py::test_p_disc_04_premium_below_threshold[9999], tests/test_pricing.py::test_p_disc_05_non_premium_coupon[10000], tests/test_pricing.py::test_p_disc_05_non_premium_coupon[15000], tests/test_pricing.py::test_p_disc_06_non_premium_no_coupon[10000], tests/test_pricing.py::test_p_disc_06_non_premium_no_coupon[15000], tests/test_pricing.py::test_p_disc_07_premium_and_coupon_do_not_stack[0-10], tests/test_pricing.py::test_p_disc_07_premium_and_coupon_do_not_stack[9999-10], tests/test_pricing.py::test_p_total_01_formula[10000-False-True-False-10500], tests/test_pricing.py::test_p_total_01_formula[10000-False-False-True-11500], tests/test_pricing.py::test_p_total_01_formula[15000-False-False-True-15000], tests/test_pricing.py::test_p_total_02_discount_is_floored_to_whole_cents

### M03 — `bookstore/pricing.py:5`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_08_stored_total_uses_pricing_rules, tests/test_pricing.py::test_p_disc_03_premium_threshold_boundary[10000-15], tests/test_pricing.py::test_p_disc_03_premium_threshold_boundary[10001-15], tests/test_pricing.py::test_p_disc_07_premium_and_coupon_do_not_stack[10000-15], tests/test_pricing.py::test_p_disc_07_premium_and_coupon_do_not_stack[20000-15], tests/test_pricing.py::test_p_total_01_formula[10000-True-False-False-9000], tests/test_pricing.py::test_p_total_01_formula[20000-True-False-False-17000], tests/test_pricing.py::test_p_total_03_shipping_uses_original_subtotal

### M04 — `bookstore/pricing.py:16`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_pricing.py::test_p_ship_02_free_threshold_boundary[15000-False-False-0], tests/test_pricing.py::test_p_ship_02_free_threshold_boundary[15000-True-True-0], tests/test_pricing.py::test_p_total_01_formula[15000-False-False-True-15000], tests/test_pricing.py::test_p_total_03_shipping_uses_original_subtotal

### M05 — `bookstore/pricing.py:22`

- Starter suite: killed; killing tests: tests/test_starter.py::test_standard_shipping
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_01_valid_order_reduces_stock_stores_total_and_placed, tests/test_orders.py::test_o_place_02_exactly_available_stock_is_allowed, tests/test_orders.py::test_o_ship_01_ship_placed_order_changes_status_only, tests/test_pricing.py::test_p_ship_02_free_threshold_boundary[14999-False-False-1000], tests/test_pricing.py::test_p_ship_05_standard_below_threshold[0], tests/test_pricing.py::test_p_ship_05_standard_below_threshold[14999], tests/test_pricing.py::test_p_ship_06_below_threshold_flag_matrix[False-False-1000], tests/test_pricing.py::test_p_total_01_formula[10000-False-True-False-10500], tests/test_pricing.py::test_p_total_02_discount_is_floored_to_whole_cents, tests/test_pricing.py::test_p_total_04_zero_subtotal_is_valid, tests/test_starter.py::test_standard_shipping

### M06 — `bookstore/pricing.py:26`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_pricing.py::test_p_total_02_discount_is_floored_to_whole_cents, tests/test_pricing.py::test_p_total_03_shipping_uses_original_subtotal

### M07 — `bookstore/pricing.py:27`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_01_valid_order_reduces_stock_stores_total_and_placed, tests/test_orders.py::test_o_place_02_exactly_available_stock_is_allowed, tests/test_orders.py::test_o_place_08_stored_total_uses_pricing_rules, tests/test_orders.py::test_o_ship_01_ship_placed_order_changes_status_only, tests/test_pricing.py::test_p_total_01_formula[10000-True-False-False-9000], tests/test_pricing.py::test_p_total_01_formula[10000-False-True-False-10500], tests/test_pricing.py::test_p_total_01_formula[10000-False-False-True-11500], tests/test_pricing.py::test_p_total_02_discount_is_floored_to_whole_cents, tests/test_pricing.py::test_p_total_03_shipping_uses_original_subtotal, tests/test_pricing.py::test_p_total_04_zero_subtotal_is_valid

### M08 — `bookstore/pricing.py:20`

- Starter suite: killed; killing tests: tests/test_starter.py::test_standard_shipping
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_01_valid_order_reduces_stock_stores_total_and_placed, tests/test_orders.py::test_o_place_02_exactly_available_stock_is_allowed, tests/test_orders.py::test_o_ship_01_ship_placed_order_changes_status_only, tests/test_pricing.py::test_p_ship_02_free_threshold_boundary[14999-False-False-1000], tests/test_pricing.py::test_p_ship_04_non_premium_express_below_threshold[0], tests/test_pricing.py::test_p_ship_04_non_premium_express_below_threshold[14999], tests/test_pricing.py::test_p_ship_05_standard_below_threshold[0], tests/test_pricing.py::test_p_ship_05_standard_below_threshold[14999], tests/test_pricing.py::test_p_ship_06_below_threshold_flag_matrix[False-False-1000], tests/test_pricing.py::test_p_ship_06_below_threshold_flag_matrix[False-True-1500], tests/test_pricing.py::test_p_total_01_formula[10000-False-True-False-10500], tests/test_pricing.py::test_p_total_01_formula[10000-False-False-True-11500], tests/test_pricing.py::test_p_total_02_discount_is_floored_to_whole_cents, tests/test_pricing.py::test_p_total_04_zero_subtotal_is_valid, tests/test_starter.py::test_standard_shipping

### M09 — `bookstore/orders.py:14`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_02_exactly_available_stock_is_allowed

### M10 — `bookstore/orders.py:14`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_02_exactly_available_stock_is_allowed, tests/test_orders.py::test_o_place_03_insufficient_stock_rejected_without_side_effects[A-6], tests/test_orders.py::test_o_place_03_insufficient_stock_rejected_without_side_effects[Z-1]

### M11 — `bookstore/orders.py:17`

- Starter suite: killed; killing tests: tests/test_starter.py::test_order_reduces_stock
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_01_valid_order_reduces_stock_stores_total_and_placed, tests/test_orders.py::test_o_place_02_exactly_available_stock_is_allowed, tests/test_orders.py::test_o_place_08_stored_total_uses_pricing_rules, tests/test_orders.py::test_o_ship_01_ship_placed_order_changes_status_only, tests/test_orders.py::test_o_cancel_01_cancel_placed_order_restores_stock, tests/test_orders.py::test_o_cancel_03_shipped_order_rejected_without_stock_restore, tests/test_orders.py::test_o_cancel_04_cancelled_order_rejected_without_double_restore, tests/test_starter.py::test_order_reduces_stock

### M12 — `bookstore/orders.py:24`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_ship_01_ship_placed_order_changes_status_only, tests/test_orders.py::test_o_ship_03_terminal_states_reject_ship_without_side_effects, tests/test_orders.py::test_o_cancel_03_shipped_order_rejected_without_stock_restore

### M13 — `bookstore/orders.py:30`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_cancel_03_shipped_order_rejected_without_stock_restore

### M14 — `bookstore/orders.py:12`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_04_invalid_quantity_rejected_without_side_effects[0], tests/test_orders.py::test_o_place_06_unknown_sku_rejected_without_side_effects

### M15 — `bookstore/orders.py:12`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_04_invalid_quantity_rejected_without_side_effects[0]

### M16 — `bookstore/pricing.py:8`

- Starter suite: survived; killing tests: none
- Expanded suite: killed; killing tests: tests/test_orders.py::test_o_place_01_valid_order_reduces_stock_stores_total_and_placed, tests/test_orders.py::test_o_place_02_exactly_available_stock_is_allowed, tests/test_orders.py::test_o_ship_01_ship_placed_order_changes_status_only, tests/test_pricing.py::test_p_disc_02_zero_subtotal_is_valid, tests/test_pricing.py::test_p_disc_05_non_premium_coupon[1], tests/test_pricing.py::test_p_disc_05_non_premium_coupon[9999], tests/test_pricing.py::test_p_disc_05_non_premium_coupon[10000], tests/test_pricing.py::test_p_disc_05_non_premium_coupon[15000], tests/test_pricing.py::test_p_disc_06_non_premium_no_coupon[0], tests/test_pricing.py::test_p_disc_06_non_premium_no_coupon[9999], tests/test_pricing.py::test_p_disc_06_non_premium_no_coupon[10000], tests/test_pricing.py::test_p_disc_06_non_premium_no_coupon[15000], tests/test_pricing.py::test_p_total_01_formula[10000-False-True-False-10500], tests/test_pricing.py::test_p_total_01_formula[10000-False-False-True-11500], tests/test_pricing.py::test_p_total_01_formula[15000-False-False-True-15000], tests/test_pricing.py::test_p_total_02_discount_is_floored_to_whole_cents

## Analysis

- All 16 mutants were killed by the expanded suite, so there were no surviving non-equivalent mutants requiring additional tests.
- The starter suite killed only the mutants affecting its two direct assertions (standard shipping fee and basic stock reduction); it missed boundary, pricing integration, and lifecycle mutants.
- No equivalent, invalid, or timeout mutants were observed.
- Coverage and mutation score answer different questions: the expanded suite reaches 100% statement/branch coverage and also kills every generated mutant; the starter suite exercises only a small path subset and scores much lower.
