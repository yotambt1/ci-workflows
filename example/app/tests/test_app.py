from app import route


def test_health():
    assert route("/healthz") == (200, {"status": "ok"})


def test_root_has_version():
    status, body = route("/")
    assert status == 200 and "version" in body


def test_unknown_path():
    assert route("/nope")[0] == 404


def test_http_server_end_to_end():
    import json
    import threading
    import urllib.error
    import urllib.request
    from http.server import HTTPServer

    from app import Handler

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with urllib.request.urlopen(f"{base}/healthz") as r:
            assert r.status == 200 and json.load(r) == {"status": "ok"}
        try:
            urllib.request.urlopen(f"{base}/missing")
            raise AssertionError("expected 404")
        except urllib.error.HTTPError as e:
            assert e.code == 404
    finally:
        server.shutdown()
