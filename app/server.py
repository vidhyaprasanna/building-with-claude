"""A minimal HTTP API over the inventory, using only the Python standard library.

Run it with:   python3 -m app.server          (listens on http://127.0.0.1:8000)
Change port:   PORT=9000 python3 -m app.server
"""

import json
import os
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer

from app.inventory import Inventory, Item, UnknownItem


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

    def log_message(self, *args) -> None:  # keep the terminal quiet
        pass


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    print(f"Inventory API on http://127.0.0.1:{port}  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
