import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({'A': 5, 'B': 3, 'Z': 0})


def test_o_place_01_valid_order_reduces_stock_stores_total_and_placed(shop):
    total = shop.place('O1', 'A', 2, 2000)
    assert total == 5000
    assert shop.stock == {'A': 3, 'B': 3, 'Z': 0}
    assert shop.orders == {
        'O1': {'sku': 'A', 'quantity': 2, 'total': 5000, 'status': 'PLACED'}
    }


def test_o_place_02_exactly_available_stock_is_allowed(shop):
    total = shop.place('O1', 'A', 5, 1000)
    assert total == 6000
    assert shop.stock['A'] == 0
    assert shop.orders['O1'] == {
        'sku': 'A',
        'quantity': 5,
        'total': 6000,
        'status': 'PLACED',
    }


@pytest.mark.parametrize(('sku', 'quantity'), [('A', 6), ('Z', 1)])
def test_o_place_03_insufficient_stock_rejected_without_side_effects(shop, sku, quantity):
    before_stock = dict(shop.stock)
    with pytest.raises(ValueError):
        shop.place('O1', sku, quantity, 1000)
    assert shop.stock == before_stock
    assert shop.orders == {}


@pytest.mark.parametrize('quantity', [0, -1])
def test_o_place_04_invalid_quantity_rejected_without_side_effects(shop, quantity):
    before_stock = dict(shop.stock)
    with pytest.raises(ValueError):
        shop.place('O1', 'A', quantity, 1000)
    assert shop.stock == before_stock
    assert shop.orders == {}


@pytest.mark.parametrize('unit_price', [0, -1])
def test_o_place_05_invalid_unit_price_rejected_without_side_effects(shop, unit_price):
    before_stock = dict(shop.stock)
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 1, unit_price)
    assert shop.stock == before_stock
    assert shop.orders == {}


def test_o_place_06_unknown_sku_rejected_without_side_effects(shop):
    before_stock = dict(shop.stock)
    with pytest.raises(ValueError):
        shop.place('O1', 'X', 1, 1000)
    assert shop.stock == before_stock
    assert shop.orders == {}


def test_o_place_07_duplicate_order_id_rejected_without_side_effects(shop):
    shop.place('O1', 'A', 1, 1000)
    before_stock = dict(shop.stock)
    before_orders = {key: dict(value) for key, value in shop.orders.items()}
    with pytest.raises(ValueError):
        shop.place('O1', 'B', 1, 1000)
    assert shop.stock == before_stock
    assert shop.orders == before_orders


def test_o_place_08_stored_total_uses_pricing_rules():
    local_shop = Bookstore({'A': 20})
    total = local_shop.place('O1', 'A', 10, 1000, premium=True)
    assert total == 9000
    assert local_shop.orders['O1']['total'] == 9000
    assert local_shop.stock['A'] == 10


def test_o_ship_01_ship_placed_order_changes_status_only(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3
    assert shop.orders['O1']['total'] == 5000


def test_o_ship_02_unknown_order_raises_key_error(shop):
    before_stock = dict(shop.stock)
    with pytest.raises(KeyError):
        shop.ship('missing')
    assert shop.stock == before_stock
    assert shop.orders == {}


def test_o_ship_03_terminal_states_reject_ship_without_side_effects(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.cancel('O1')
    before_stock = dict(shop.stock)
    with pytest.raises(ValueError):
        shop.ship('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock == before_stock

    shop.place('O2', 'B', 1, 1000)
    shop.ship('O2')
    before_stock = dict(shop.stock)
    with pytest.raises(ValueError):
        shop.ship('O2')
    assert shop.orders['O2']['status'] == 'SHIPPED'
    assert shop.stock == before_stock


def test_o_cancel_01_cancel_placed_order_restores_stock(shop):
    shop.place('O1', 'A', 2, 2000)
    assert shop.stock['A'] == 3
    shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock['A'] == 5


def test_o_cancel_02_unknown_order_raises_key_error(shop):
    before_stock = dict(shop.stock)
    with pytest.raises(KeyError):
        shop.cancel('missing')
    assert shop.stock == before_stock
    assert shop.orders == {}


def test_o_cancel_03_shipped_order_rejected_without_stock_restore(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3
    with pytest.raises(ValueError):
        shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3


def test_o_cancel_04_cancelled_order_rejected_without_double_restore(shop):
    shop.place('O1', 'A', 2, 2000)
    shop.cancel('O1')
    assert shop.stock['A'] == 5
    with pytest.raises(ValueError):
        shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock['A'] == 5
