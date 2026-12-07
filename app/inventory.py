"""A tiny inventory domain used for the Claude Code labs.

Read SPEC.md for the rules this module is supposed to follow.
(Spoiler: it doesn't follow all of them yet. That's on purpose.)
"""

from dataclasses import dataclass


@dataclass
class Item:
    sku: str
    name: str
    price_cents: int
    quantity: int


class UnknownItem(Exception):
    """Raised when a SKU does not exist."""


class OutOfStock(Exception):
    """Raised when there is not enough stock to remove."""


class Inventory:
    def __init__(self) -> None:
        self._items: dict[str, Item] = {}

    def add(self, item: Item) -> None:
        if item.sku in self._items:
            raise ValueError(f"SKU already exists: {item.sku}")
        self._items[item.sku] = item

    def get(self, sku: str) -> Item:
        try:
            return self._items[sku]
        except KeyError:
            raise UnknownItem(sku) from None

    def list_items(self) -> list[Item]:
        return sorted(self._items.values(), key=lambda i: i.sku)

    def remove_stock(self, sku: str, quantity: int) -> Item:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        item = self.get(sku)
        if quantity > item.quantity:
            raise OutOfStock(
                f"cannot remove {quantity} of {sku}: only {item.quantity} in stock"
            )
        item.quantity -= quantity
        return item

    def total_value_cents(self) -> int:
        return sum(item.price_cents * item.quantity for item in self._items.values())

    def average_price_cents(self) -> int:
        """Mean price per SKU (quantity ignored), halves rounded up, integer-only."""
        count = len(self._items)
        if count == 0:
            return 0
        total = sum(item.price_cents for item in self._items.values())
        return (2 * total + count) // (2 * count)
