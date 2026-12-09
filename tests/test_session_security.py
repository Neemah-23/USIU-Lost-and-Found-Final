"""Session lifecycle tests for logout and switching roles at login."""


def test_dashboard_is_inaccessible_after_logout(client, login_as):
    login_as()
    assert client.get("/student").status_code == 200

    client.get("/logout")

    assert client.get("/student").status_code == 302


def test_new_login_replaces_previous_session_identity(client, login_as):
    login_as(role="student", user_id="100200", name="Jane Wanjiru")

    client.post(
        "/login",
        data={
            "role_selection": "security",
            "user_id": "123456789",
            "password": "Security@123",
        },
    )

    with client.session_transaction() as session:
        assert session["role"] == "security"
        assert session["user_id"] == "123456789"
    assert client.get("/student").status_code == 403
