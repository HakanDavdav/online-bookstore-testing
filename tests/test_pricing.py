import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee


@pytest.mark.parametrize('subtotal', [-1, -100])
@pytest.mark.parametrize('premium', [False, True])
@pytest.mark.parametrize('coupon', [False, True])
def test_p_disc_01_negative_subtotal_raises(subtotal, premium, coupon):
    with pytest.raises(ValueError):
        discount_rate(subtotal, premium, coupon)


def test_p_disc_02_zero_subtotal_is_valid():
    assert discount_rate(0, False, False) == 0
    assert discount_rate(0, False, True) == 5
    assert discount_rate(0, True, False) == 10


@pytest.mark.parametrize(('subtotal', 'expected'), [(9999, 10), (10000, 15), (10001, 15)])
def test_p_disc_03_premium_threshold_boundary(subtotal, expected):
    assert discount_rate(subtotal, True, False) == expected


@pytest.mark.parametrize('subtotal', [0, 1, 9999])
def test_p_disc_04_premium_below_threshold(subtotal):
    assert discount_rate(subtotal, True, False) == 10


@pytest.mark.parametrize('subtotal', [1, 9999, 10000, 15000])
def test_p_disc_05_non_premium_coupon(subtotal):
    assert discount_rate(subtotal, False, True) == 5


@pytest.mark.parametrize('subtotal', [0, 9999, 10000, 15000])
def test_p_disc_06_non_premium_no_coupon(subtotal):
    assert discount_rate(subtotal, False, False) == 0


@pytest.mark.parametrize(('subtotal', 'expected'), [(0, 10), (9999, 10), (10000, 15), (20000, 15)])
def test_p_disc_07_premium_and_coupon_do_not_stack(subtotal, expected):
    assert discount_rate(subtotal, True, True) == expected


@pytest.mark.parametrize('subtotal', [-1, -100])
@pytest.mark.parametrize('premium', [False, True])
@pytest.mark.parametrize('express', [False, True])
def test_p_ship_01_negative_subtotal_raises(subtotal, premium, express):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, premium, express)


@pytest.mark.parametrize(
    ('subtotal', 'premium', 'express', 'expected'),
    [
        (14999, False, False, 1000),
        (15000, False, False, 0),
        (15001, False, False, 0),
        (15000, True, True, 0),
        (20000, True, False, 0),
    ],
)
def test_p_ship_02_free_threshold_boundary(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


@pytest.mark.parametrize(
    ('subtotal', 'express', 'expected'),
    [(0, False, 500), (14999, False, 500), (14999, True, 500)],
)
def test_p_ship_03_premium_below_threshold(subtotal, express, expected):
    assert shipping_fee(subtotal, True, express) == expected


@pytest.mark.parametrize('subtotal', [0, 14999])
def test_p_ship_04_non_premium_express_below_threshold(subtotal):
    assert shipping_fee(subtotal, False, True) == 1500


@pytest.mark.parametrize('subtotal', [0, 14999])
def test_p_ship_05_standard_below_threshold(subtotal):
    assert shipping_fee(subtotal, False, False) == 1000


@pytest.mark.parametrize(
    ('premium', 'express', 'expected'),
    [(False, False, 1000), (False, True, 1500), (True, False, 500), (True, True, 500)],
)
def test_p_ship_06_below_threshold_flag_matrix(premium, express, expected):
    assert shipping_fee(14999, premium, express) == expected


@pytest.mark.parametrize(
    ('subtotal', 'premium', 'coupon', 'express', 'expected'),
    [
        (10000, True, False, False, 9000),
        (20000, True, False, False, 17000),
        (10000, False, True, False, 10500),
        (10000, False, False, True, 11500),
        (15000, False, False, True, 15000),
    ],
)
def test_p_total_01_formula(subtotal, premium, coupon, express, expected):
    assert order_total(subtotal, premium, coupon, express) == expected


def test_p_total_02_discount_is_floored_to_whole_cents():
    assert order_total(99, False, True, False) == 1095
    assert order_total(101, True, False, False) == 591


def test_p_total_03_shipping_uses_original_subtotal():
    assert order_total(14999, True, False, False) == 13250
    assert order_total(15000, True, False, False) == 12750


def test_p_total_04_zero_subtotal_is_valid():
    assert order_total(0, False, False, False) == 1000
    assert order_total(0, True, False, True) == 500
    assert order_total(0, False, True, True) == 1500


@pytest.mark.parametrize('subtotal', [-1, -100])
def test_p_total_05_negative_subtotal_raises(subtotal):
    with pytest.raises(ValueError):
        order_total(subtotal, False, False, False)
