"""Integration tests for the flashcard generation API endpoint."""

from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def test_returns_400_with_validation_error_when_text_is_empty() -> None:
    # Arrange
    payload = {"text": ""}

    # Act
    response = client.post("/api/v1/flashcards/generate", json=payload)

    # Assert
    assert response.status_code == 400
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert body["error"]["message"] == "Readable study text is required"
    assert body["error"]["details"] == []
    assert ".apkg" not in response.text


def test_returns_400_with_validation_error_when_text_is_whitespace_only() -> None:
    # Arrange
    payload = {"text": "   \t\n  "}

    # Act
    response = client.post("/api/v1/flashcards/generate", json=payload)

    # Assert
    assert response.status_code == 400
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert body["error"]["message"] == "Readable study text is required"
    assert body["error"]["details"] == []
    assert ".apkg" not in response.text


def test_proceeds_with_202_when_text_is_valid() -> None:
    # Arrange
    payload = {"text": "Review chapter 3"}

    # Act
    response = client.post("/api/v1/flashcards/generate", json=payload)

    # Assert
    assert response.status_code == 202
    body = response.json()
    assert body["success"] is True
    assert body["data"]["text"] == "Review chapter 3"
    assert body["data"]["status"] == "accepted"
    assert "package_id" in body["data"]
    assert isinstance(body["data"]["package_id"], str)


def test_generates_package_with_deck_name_when_provided() -> None:
    # Arrange
    payload = {
        "text": "Python is a programming language",
        "deck_name": "Programming::Python",
    }

    # Act
    response = client.post("/api/v1/flashcards/generate", json=payload)

    # Assert
    assert response.status_code == 202
    body = response.json()
    assert body["success"] is True
    assert body["data"]["deck_name"] == "Programming::Python"
    package_id = body["data"]["package_id"]

    # Verify package status endpoint works
    status_response = client.get(f"/api/v1/flashcards/{package_id}/status")
    assert status_response.status_code == 200
    status_body = status_response.json()
    assert status_body["data"]["deck_name"] == "Programming::Python"
    assert status_body["data"]["status"] == "completed"


def test_returns_404_for_package_status_not_found() -> None:
    # Arrange
    non_existent_id = "00000000-0000-0000-0000-000000000000"

    # Act
    response = client.get(f"/api/v1/flashcards/{non_existent_id}/status")

    # Assert
    assert response.status_code == 404


def test_returns_apkg_package_for_download() -> None:
    # Arrange - First generate a package
    payload = {"text": "Flashcard question?", "deck_name": "Test Deck"}
    generate_response = client.post("/api/v1/flashcards/generate", json=payload)
    package_id = generate_response.json()["data"]["package_id"]

    # Act - Download the package
    response = client.get(f"/api/v1/flashcards/{package_id}/download")

    # Assert
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/anki-apkg"
    assert "attachment" in response.headers["content-disposition"]
    assert response.content.startswith(b"\x50\x4b\x03\x04")  # ZIP header (APKG is a ZIP)


def test_returns_404_for_package_download_not_found() -> None:
    # Arrange
    non_existent_id = "00000000-0000-0000-0000-000000000000"

    # Act
    response = client.get(f"/api/v1/flashcards/{non_existent_id}/download")

    # Assert
    assert response.status_code == 404


def test_generates_valid_anki_package_with_collection_database() -> None:
    """Verify the APKG has valid structure recognized by Anki Desktop 26.09.4.

    Anki requires:
    - Valid ZIP container
    - collection.anki2 SQLite database file
    - media directory for media files
    """
    import zipfile
    import io

    # Arrange - Generate a package
    payload = {"text": "What is OpenSource?", "deck_name": "Tech"}
    generate_response = client.post("/api/v1/flashcards/generate", json=payload)
    package_id = generate_response.json()["data"]["package_id"]

    # Act - Download the package
    response = client.get(f"/api/v1/flashcards/{package_id}/download")

    # Assert - Valid ZIP header
    assert response.status_code == 200
    assert response.content.startswith(b"\x50\x4b\x03\x04")  # ZIP header

    # Parse as ZIP file
    with zipfile.ZipFile(io.BytesIO(response.content)) as apkg:
        file_list = apkg.namelist()

        # Must contain collection.anki2 (Anki's SQLite database)
        assert "collection.anki2" in file_list

        # Verify it's a valid SQLite file (magic header check)
        collection_content = apkg.read("collection.anki2")
        assert collection_content.startswith(b"SQLite format 3\x00")

        # Must contain media directory (even if empty)
        assert "media" in file_list