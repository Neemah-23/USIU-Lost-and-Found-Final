"""Application configuration and session cookie tests."""


def test_factory_uses_isolated_paths_and_creates_upload_folder(app, tmp_path):
    assert app.config["DATABASE_PATH"] == str(tmp_path / "test.db")
    assert (tmp_path / "test.db").is_file()
    assert (tmp_path / "uploads").is_dir()
    assert app.config["MAX_CONTENT_LENGTH"] == 5 * 1024 * 1024


def test_session_cookie_is_http_only_and_same_site_lax(client, add_user):
    add_user(user_id="100200", password="Student@123")

    response = client.post(
        "/login",
        data={
            "role_selection": "student",
            "user_id": "100200",
            "password": "Student@123",
        },
    )

    session_cookie = next(
        header
        for header in response.headers.getlist("Set-Cookie")
        if header.startswith("session=")
    )
    assert "HttpOnly" in session_cookie
    assert "SameSite=Lax" in session_cookie
