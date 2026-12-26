# Test Design — Online Bookstore

Source of truth: the project brief's functional requirements, not the supplied implementation.
Monetary values are integer cents. Negative subtotals are handled separately and must raise `ValueError`.

## 1. Equivalence partitions and boundary values

### 1.1 Pricing inputs

| ID | Input | Partition / boundary | Representative values | Expected |
|---|---|---|---|---|
| EP-SUB-1 | subtotal | invalid negative | -100, -1 | `ValueError` |
| EP-SUB-2 | subtotal | valid zero | 0 | valid; rules applied normally |
| EP-SUB-3 | subtotal | valid inside discount/shipping bands | 1, 5000, 9999, 10001, 14999, 15001 | valid; rule chosen by thresholds |
| BV-SUB-1 | subtotal | discount threshold boundary | 9999, 10000, 10001 | premium 10%, 15%, 15% |
| BV-SUB-2 | subtotal | shipping threshold boundary | 14999, 15000, 15001 | paid, free, free |
| EP-FLAG-1 | premium, coupon, express | all Boolean combinations | 8 combinations | deterministic rule actions |
| EP-FLAG-2 | premium + coupon | no discount stacking | premium=True, coupon=True | premium rate only |

### 1.2 Order inputs

| ID | Input | Partition / boundary | Representative values | Expected |
|---|---|---|---|---|
| EP-QTY-1 | quantity | invalid non-positive | -1, 0 | `ValueError`; no side effects |
| EP-QTY-2 | quantity | valid positive | 1, 2, 5 | order placed when stock permits |
| EP-PRICE-1 | unit_price | invalid non-positive | -1, 0 | `ValueError`; no side effects |
| EP-PRICE-2 | unit_price | valid positive | 1, 2000 | order placed |
| EP-STOCK-1 | stock / quantity | sufficient, not exact | stock 5, quantity 2 | succeeds; stock 3 |
| BV-STOCK-1 | stock / quantity | exactly available stock | stock 5, quantity 5 | succeeds; stock 0 |
| BV-STOCK-2 | stock / quantity | insufficient by one | stock 5, quantity 6 | `ValueError`; stock 5 |
| BV-STOCK-3 | stock / quantity | zero stock, positive quantity | stock 0, quantity 1 | `ValueError` |
| EP-SKU-1 | sku | existing | A | valid |
| EP-SKU-2 | sku | unknown | X | `ValueError`; no side effects |
| EP-ID-1 | order_id | unused | O1 | valid |
| EP-ID-2 | order_id | duplicate | O1 again | `ValueError`; no side effects |

### 1.3 Lifecycle inputs

| ID | State | Event | Expected |
|---|---|---|---|
| EP-LIFE-1 | PLACED | ship | `SHIPPED`, stock unchanged |
| EP-LIFE-2 | PLACED | cancel | `CANCELLED`, stock restored once |
| EP-LIFE-3 | SHIPPED | ship or cancel | `ValueError`, no state or stock change |
| EP-LIFE-4 | CANCELLED | ship or cancel | `ValueError`, no state or stock change |
| EP-LIFE-5 | unknown order ID | ship or cancel | `KeyError` |

## 2. Decision tables

### 2.1 Discount rate

Negative subtotal is handled before this table: negative subtotal raises `ValueError`.

Conditions:
- `T`: `subtotal >= 10000`
- `P`: `premium`
- `C`: `coupon`

#### Complete decision table (non-negative subtotal)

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

#### Reduced decision table

`-` means don't care.

| Rule | T | P | C | Discount rate | Rows merged | Justification |
|---|---|---|---|---|---|---|
| RD1 | - | false | false | 0% | D1, D5 | Threshold only changes the premium rate |
| RD2 | - | false | true | 5% | D2, D6 | Threshold only changes the premium rate |
| RD3 | false | true | - | 10% | D3, D4 | Coupons never stack with premium |
| RD4 | true | true | - | 15% | D7, D8 | Coupons never stack with premium |

Reduction: 8 rows to 4 because for non-premium customers `T` is irrelevant (non-premium rate depends only on coupon), and for premium customers `C` is irrelevant (premium and coupon discounts do not stack).

### 2.2 Shipping fee

Negative subtotal raises `ValueError` before this table.

Conditions:
- `T`: `subtotal >= 15000`
- `P`: `premium`
- `E`: `express`

#### Complete decision table (non-negative subtotal)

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

#### Reduced decision table

| Rule | T | P | E | Shipping fee | Rows merged | Justification |
|---|---|---|---|---|---|---|
| RS1 | true | - | - | 0 | S5, S6, S7, S8 | Free shipping at or above threshold regardless of flags |
| RS2 | false | true | - | 500 | S3, S4 | Premium fee applies below threshold; express does not change it |
| RS3 | false | false | true | 1500 | S2 | Non-premium express below threshold |
| RS4 | false | false | false | 1000 | S1 | Other shipping below threshold |

Reduction: 8 rows to 4 because above the threshold the flags are irrelevant, and below the threshold a premium customer always pays 500 regardless of express; hence `E` is a don't care for premium below the threshold.

## 3. State-transition table

Events: `ship`, `cancel`. State is stored on an existing order.

| Current state | Event | Result | Stock effect | Notes |
|---|---|---|---|---|
| PLACED | ship | SHIPPED | unchanged | valid |
| PLACED | cancel | CANCELLED | +quantity once | valid |
| SHIPPED | ship | `ValueError` | unchanged | terminal state |
| SHIPPED | cancel | `ValueError` | unchanged | terminal state |
| CANCELLED | ship | `ValueError` | unchanged | terminal state |
| CANCELLED | cancel | `ValueError` | unchanged | no double restore |
| unknown order | ship or cancel | `KeyError` | unchanged | order does not exist |

Invalid `place` calls (duplicate ID, unknown SKU, non-positive quantity or price, insufficient stock) raise `ValueError` and leave stock and orders unchanged. Ordering exactly the available stock is valid.

## 4. Traceability matrix

| Test ID | Requirement | Design technique |
|---|---|---|
| P-DISC-01 | Negative subtotal raises `ValueError` | EP-SUB-1 |
| P-DISC-02 | Zero subtotal is valid | EP-SUB-2 |
| P-DISC-03 | Premium 15% at `subtotal >= 10000` | BV-SUB-1, RD3, RD4 |
| P-DISC-04 | Premium 10% below 10000 | BV-SUB-1, RD3 |
| P-DISC-05 | Non-premium coupon 5% | RD2 |
| P-DISC-06 | Non-premium no coupon 0% | RD1 |
| P-DISC-07 | Premium and coupon do not stack | EP-FLAG-2, RD3, RD4 |
| P-SHIP-01 | Negative subtotal raises `ValueError` | EP-SUB-1 |
| P-SHIP-02 | Free at `subtotal >= 15000` | BV-SUB-2, RS1 |
| P-SHIP-03 | Premium below threshold costs 500 | RS2 |
| P-SHIP-04 | Non-premium express below threshold costs 1500 | RS3 |
| P-SHIP-05 | Standard below threshold costs 1000 | RS4 |
| P-SHIP-06 | Below-threshold flag matrix and precedence | Complete table S1-S4, RS2-RS4 |
| P-TOTAL-01 | Total = subtotal - floor-discount + shipping | Rules 2.1, 2.2 |
| P-TOTAL-02 | Discount floored to whole cents | `floor` rule |
| P-TOTAL-03 | Shipping eligibility uses original subtotal | BV-SUB-2 |
| P-TOTAL-04 | Zero subtotal order total is valid | EP-SUB-2 |
| P-TOTAL-05 | Negative subtotal order total raises `ValueError` | EP-SUB-1 |
| O-PLACE-01 | Valid order reduces stock, stores total, enters PLACED | EP-STOCK-1, EP-QTY-2, EP-PRICE-2 |
| O-PLACE-02 | Ordering exactly available stock succeeds | BV-STOCK-1 |
| O-PLACE-03 | Insufficient stock rejected without side effects | BV-STOCK-2, BV-STOCK-3 |
| O-PLACE-04 | Non-positive quantity rejected without side effects | EP-QTY-1 |
| O-PLACE-05 | Non-positive unit price rejected without side effects | EP-PRICE-1 |
| O-PLACE-06 | Unknown SKU rejected without side effects | EP-SKU-2 |
| O-PLACE-07 | Duplicate order ID rejected without side effects | EP-ID-2 |
| O-PLACE-08 | Placement uses pricing rules for stored total | Rules 2.1, 2.2 |
| O-SHIP-01 | Ship PLACED changes to SHIPPED, stock unchanged | EP-LIFE-1 |
| O-SHIP-02 | Ship unknown order raises `KeyError` | EP-LIFE-5 |
| O-SHIP-03 | Ship on terminal state raises `ValueError`, no side effects | EP-LIFE-3, EP-LIFE-4 |
| O-CANCEL-01 | Cancel PLACED restores reserved stock exactly once | EP-LIFE-2 |
| O-CANCEL-02 | Cancel unknown order raises `KeyError` | EP-LIFE-5 |
| O-CANCEL-03 | Cancel SHIPPED raises `ValueError`, no stock restore | EP-LIFE-3 |
| O-CANCEL-04 | Cancel CANCELLED raises `ValueError`, no double restore | EP-LIFE-4 |
