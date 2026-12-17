import json
import threading
import urllib.error
import urllib.request
from http.server import HTTPServer

import pytest

from app import server


@pytest.fixture
def base_url():
    httpd = HTTPServer(("127.0.0.1", 0), server.Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()


def test_health_reports_status_and_item_count(base_url):
    with urllib.request.urlopen(base_url + "/health", timeout=3) as r:
        status, body = r.status, json.loads(r.read())
    assert status == 200
    # The server seeds APL-1, BAN-1 and CHR-1.
    assert body == {"status": "UP", "items": 3}
    assert isinstance(body["items"], int)


# --- POST /items/{sku}/sell ---------------------------------------------------


@pytest.fixture(autouse=True)
def fresh_inventory(monkeypatch):
    # Selling changes stock, so give every test its own freshly seeded inventory.
    monkeypatch.setattr(server, "INVENTORY", server.seed())


def post(base_url, path, body):
    """POST and return (status, parsed JSON), including for 4xx responses."""
    data = body if isinstance(body, bytes) else json.dumps(body).encode()
    req = urllib.request.Request(
        base_url + path,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:  # urllib raises on 4xx/5xx
        return e.code, json.loads(e.read())


def test_sell_returns_updated_item_and_reduces_stock(base_url):
    status, body = post(base_url, "/items/APL-1/sell", {"quantity": 3})
    assert status == 200
    assert body == {"sku": "APL-1", "name": "Apple", "price_cents": 50, "quantity": 97}
    assert server.INVENTORY.get("APL-1").quantity == 97


def test_sell_entire_stock_is_allowed(base_url):
    status, body = post(base_url, "/items/BAN-1/sell", {"quantity": 40})
    assert status == 200
    assert body["quantity"] == 0


@pytest.mark.parametrize(
    "body",
    [
        {"quantity": 0},
        {"quantity": -1},
        {"quantity": 1.5},
        {"quantity": "2"},
        {"quantity": True},
        {"quantity": None},
        {},
        [1],
        b"not json",
        b"",
    ],
)
def test_sell_invalid_quantity_returns_400_and_keeps_stock(base_url, body):
    status, resp = post(base_url, "/items/APL-1/sell", body)
    assert status == 400
    assert "error" in resp
    assert server.INVENTORY.get("APL-1").quantity == 100


def test_sell_unknown_sku_returns_404(base_url):
    status, resp = post(base_url, "/items/NOPE/sell", {"quantity": 1})
    assert status == 404
    assert "error" in resp


def test_sell_more_than_stock_returns_409_and_keeps_stock(base_url):
    status, resp = post(base_url, "/items/BAN-1/sell", {"quantity": 41})
    assert status == 409
    assert "error" in resp
    assert server.INVENTORY.get("BAN-1").quantity == 40


def test_sell_out_of_stock_item_returns_409(base_url):
    # CHR-1 is seeded with 0 in stock.
    status, resp = post(base_url, "/items/CHR-1/sell", {"quantity": 1})
    assert status == 409
    assert "error" in resp
    assert server.INVENTORY.get("CHR-1").quantity == 0


@pytest.mark.parametrize(
    "path", ["/items", "/items/APL-1", "/items/APL-1/buy", "/items/APL-1/sell/x"]
)
def test_post_to_other_paths_returns_404(base_url, path):
    status, resp = post(base_url, path, {"quantity": 1})
    assert status == 404
    assert resp == {"error": "not found"}
    assert server.INVENTORY.get("APL-1").quantity == 100


def raw_post(base_url, content_length):
    """Send a POST with a hand-written Content-Length header; return (status, JSON)."""
    import socket
    from urllib.parse import urlsplit

    host, port = urlsplit(base_url).hostname, urlsplit(base_url).port
    with socket.create_connection((host, port), timeout=3) as s:
        s.sendall(
            (
                "POST /items/APL-1/sell HTTP/1.1\r\n"
                f"Host: {host}\r\n"
                f"Content-Length: {content_length}\r\n"
                "Connection: close\r\n\r\n"
                '{"quantity": 1}'
            ).encode()
        )
        data = b""
        while chunk := s.recv(4096):
            data += chunk
    head, _, body = data.partition(b"\r\n\r\n")
    return int(head.split()[1]), json.loads(body)


@pytest.mark.parametrize("content_length", ["-5", "abc"])
def test_sell_bad_content_length_returns_400_without_hanging(base_url, content_length):
    status, resp = raw_post(base_url, content_length)
    assert status == 400
    assert "error" in resp
    assert server.INVENTORY.get("APL-1").quantity == 100
