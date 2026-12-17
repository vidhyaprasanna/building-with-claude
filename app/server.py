"""A minimal HTTP API over the inventory, using only the Python standard library.

Run it with:   python3 -m app.server          (listens on http://127.0.0.1:8000)
Change port:   PORT=9000 python3 -m app.server
"""

import json
import os
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer

from app.inventory import Inventory, Item, OutOfStock, UnknownItem


def seed() -> Inventory:
    inv = Inventory()
    inv.add(Item("APL-1", "Apple", 50, 100))
    inv.add(Item("BAN-1", "Banana", 25, 40))
    inv.add(Item("CHR-1", "Cherry", 400, 0))
    return inv


INVENTORY = seed()


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802 (name required by BaseHTTPRequestHandler)
        if self.path == "/health":
            return self._send(
                200, {"status": "UP", "items": len(INVENTORY.list_items())}
            )
        if self.path == "/items":
            return self._send(200, [asdict(i) for i in INVENTORY.list_items()])
        if self.path.startswith("/items/"):
            sku = self.path.split("/")[2]
            try:
                return self._send(200, asdict(INVENTORY.get(sku)))
            except UnknownItem:
                return self._send(404, {"error": f"unknown sku {sku}"})
        return self._send(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802 (name required by BaseHTTPRequestHandler)
        # Always read the body first, even for paths we reject: replying while
        # unread bytes sit on the socket can make the client see a reset.
        raw = self._read_body()
        parts = self.path.split("/")  # "/items/APL-1/sell" -> ["", "items", "APL-1", "sell"]
        if len(parts) == 4 and parts[1] == "items" and parts[3] == "sell":
            return self._sell(parts[2], raw)
        return self._send(404, {"error": "not found"})

    def _read_body(self):
        """Return the raw request bytes, or None if Content-Length is not a valid size."""
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return None
        if length < 0:  # rfile.read(-n) would block until the client hangs up
            return None
        return self.rfile.read(length)

    def _sell(self, sku: str, raw) -> None:
        quantity = self._parse_quantity(raw)
        if quantity is None:
            return self._send(
                400, {"error": "body must be JSON like {\"quantity\": <positive integer>}"}
            )
        try:
            item = INVENTORY.remove_stock(sku, quantity)
        except ValueError as e:
            return self._send(400, {"error": str(e)})
        except UnknownItem:
            return self._send(404, {"error": f"unknown sku {sku}"})
        except OutOfStock as e:
            return self._send(409, {"error": str(e)})
        return self._send(200, asdict(item))

    @staticmethod
    def _parse_quantity(raw):
        """Return the integer "quantity" from the JSON body, or None if it is malformed."""
        if raw is None:
            return None
        try:
            body = json.loads(raw)
        except ValueError:  # bad JSON, bad UTF-8, or empty body
            return None
        if not isinstance(body, dict):
            return None
        quantity = body.get("quantity")
        # bool is a subclass of int in Python, so True would otherwise count as 1.
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            return None
        return quantity

    def log_message(self, *args) -> None:  # keep the terminal quiet
        pass


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    print(f"Inventory API on http://127.0.0.1:{port}  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
