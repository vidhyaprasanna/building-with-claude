import json
import threading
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
