from app import route


def test_health():
    assert route("/healthz") == (200, {"status": "ok"})


def test_root_has_version():
    status, body = route("/")
    assert status == 200 and "version" in body


def test_unknown_path():
    assert route("/nope")[0] == 404
