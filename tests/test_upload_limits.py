"""Upload size limit and HTTP 413 handling tests."""

from io import BytesIO


VALID_ITEM = {
    "category": "Electronics",
    "description": "Silver USB-C charger",
    "identifier": "Initials AN under the plug",
    "location": "SAC cafeteria",
    "date": "2026-07-27",
    "finder_contact": "amina@usiu.ac.ke",
}
PNG_HEADER = b"\x89PNG\r\n\x1a\n"


def photo(size, filename="photo.png"):
    return (BytesIO(PNG_HEADER + b"0" * (size - len(PNG_HEADER))), filename)


def test_oversized_upload_redirects_with_size_feedback(client, login_as):
    login_as()

    response = client.post(
        "/items/report",
        data={**VALID_ITEM, "item_photo": photo(5 * 1024 * 1024 + 1)},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert "panel=finder" in response.headers["Location"]
    with client.session_transaction() as session:
        messages = [message for _category, message in session.get("_flashes", [])]
    assert "The uploaded file is larger than the 5 MB limit." in messages


def test_oversized_upload_creates_no_item_or_file(
    client, login_as, database, upload_folder
):
    login_as()

    client.post(
        "/items/report",
        data={**VALID_ITEM, "item_photo": photo(5 * 1024 * 1024 + 1)},
        content_type="multipart/form-data",
    )

    assert database.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0
    assert not list(upload_folder.glob("*"))


def test_upload_just_under_limit_is_accepted(client, login_as, database):
    login_as()

    response = client.post(
        "/items/report",
        data={**VALID_ITEM, "item_photo": photo(4 * 1024 * 1024, "near.png")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert "panel=finder" not in response.headers["Location"]
    assert database.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 1
