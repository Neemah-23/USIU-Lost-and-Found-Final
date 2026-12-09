"""Error response tests for unknown routes and unsupported HTTP methods."""


def test_unknown_route_returns_404(client):
    assert client.get("/no-such-page").status_code == 404


def test_post_only_report_route_rejects_get_with_405(client, login_as):
    login_as()

    assert client.get("/items/report").status_code == 405


def test_post_only_login_route_rejects_get_with_405(client):
    assert client.get("/login").status_code == 405
