import pytest

from app.inventory import Inventory, Item, UnknownItem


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


def test_total_value_counts_quantity(inv):
    # 50c * 10 apples + 25c * 4 bananas
    assert inv.total_value_cents() == 600
