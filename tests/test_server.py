import json
import threading
import urllib.request

import pytest
from http.server import ThreadingHTTPServer

from property_assistant.server import AssistantHandler


def test_health_endpoint():
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 0), AssistantHandler)
    except PermissionError:
        pytest.skip("environment does not allow binding a local socket")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/health"
        with urllib.request.urlopen(url) as response:
            payload = json.loads(response.read())
        assert payload["status"] == "ok"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
