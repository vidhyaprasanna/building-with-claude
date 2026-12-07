import pytest

from app.inventory import Inventory, Item, OutOfStock, UnknownItem


@pytest.fixture
def inv() -> Inventory:
    i = Inventory()
    i.add(Item("APL-1", "Apple", 50, 10))
    i.add(Item("BAN-1", "Banana", 25, 4))
    return i


def test_get_returns_item(inv):
    assert inv.get("APL-1").name == "Apple"


def test_get_unknown_sku_raises(inv):
    with pytest.raises(UnknownItem):
        inv.get("NOPE")


def test_add_duplicate_sku_raises(inv):
    with pytest.raises(ValueError):
        inv.add(Item("APL-1", "Another apple", 60, 1))


def test_remove_stock_reduces_quantity(inv):
    inv.remove_stock("APL-1", 3)
    assert inv.get("APL-1").quantity == 7


def test_remove_stock_rejects_zero(inv):
    with pytest.raises(ValueError):
        inv.remove_stock("APL-1", 0)


def test_remove_stock_more_than_available_raises_and_keeps_stock(inv):
    with pytest.raises(OutOfStock):
        inv.remove_stock("BAN-1", 5)
    assert inv.get("BAN-1").quantity == 4


def test_remove_stock_can_take_exactly_all(inv):
    inv.remove_stock("BAN-1", 4)
    assert inv.get("BAN-1").quantity == 0


def test_total_value_counts_quantity(inv):
    # 50c * 10 apples + 25c * 4 bananas
    assert inv.total_value_cents() == 600


def test_average_price_cents_rounds_half_up(inv):
    # (50 + 25) / 2 = 37.5 -> 38
    result = inv.average_price_cents()
    assert result == 38
    assert isinstance(result, int)


def test_average_price_cents_ignores_quantity(inv):
    inv.add(Item("CHR-1", "Cherry", 15, 1000))
    # (50 + 25 + 15) / 3 = 30, regardless of stock levels
    assert inv.average_price_cents() == 30


def test_average_price_cents_rounds_below_half_down(inv):
    inv.add(Item("CHR-1", "Cherry", 26, 1))
    inv.add(Item("DAT-1", "Date", 0, 1))
    # (50 + 25 + 26 + 0) / 4 = 25.25 -> 25
    assert inv.average_price_cents() == 25


def test_average_price_cents_empty_inventory_returns_zero():
    assert Inventory().average_price_cents() == 0
