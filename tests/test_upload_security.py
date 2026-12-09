"""Upload validation tests for double extensions and stored file names."""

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


def report_with_photo(client, filename):
    return client.post(
        "/items/report",
        data={**VALID_ITEM, "item_photo": (BytesIO(PNG_HEADER), filename)},
        content_type="multipart/form-data",
    )


def test_double_extension_executable_is_rejected(
    client, login_as, database, upload_folder
):
    login_as()

    report_with_photo(client, "photo.png.exe")

    assert database.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0
    assert not list(upload_folder.glob("*"))


def test_uppercase_image_extension_is_accepted_and_stored(
    client, login_as, database, upload_folder
):
    login_as()

    response = report_with_photo(client, "PHOTO.PNG")

    assert response.status_code == 302
    row = database.execute("SELECT image_path FROM items").fetchone()
    assert row["image_path"].endswith("_PHOTO.PNG")
    assert (upload_folder / row["image_path"].removeprefix("uploads/")).is_file()
