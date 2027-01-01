"""Integration tests for the flashcard generation API endpoint."""

import io
import json
import os
import sqlite3
import tempfile
import zipfile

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
    import hashlib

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

        # Verify deck information in the database is correctly named for import
        # This ensures Anki will merge into the correct existing deck by name
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(collection_content)
            tmp_path = tmp.name

        try:
            conn = sqlite3.connect(tmp_path)
            cursor = conn.cursor()

            # Deck data is stored as JSON in the 'decks' column of the 'col' table
            # Keys are deck IDs, values contain deck metadata including 'name'
            cursor.execute("SELECT decks FROM col")
            decks_json = cursor.fetchone()[0]
            decks_data = json.loads(decks_json)

            # Calculate expected deterministic deck ID for "Tech"
            md5_hash = hashlib.md5("Tech".encode("utf-8")).hexdigest()
            expected_deck_id = str(int(md5_hash[:8], 16))

            # The primary deck (id=1) is the 'Default' deck, we have our 'Tech' deck too
            # Find the deck with name 'Tech' in the values
            deck_name_found = False
            for deck_id, deck_info in decks_data.items():
                if isinstance(deck_info, dict) and deck_info.get("name") == "Tech":
                    deck_name_found = True
                    # Verify the deck ID matches the deterministic calculation
                    assert deck_id == expected_deck_id, (
                        f"Deck ID mismatch: expected {expected_deck_id}, got {deck_id}"
                    )
                    break

            assert deck_name_found, "Deck 'Tech' not found in generated package"
            conn.close()
        finally:
            os.unlink(tmp_path)

        # Must contain media directory (even if empty)
        assert "media" in file_list


def _extract_cards_from_apkg(apkg_bytes: bytes) -> list[tuple[str, str]]:
    """Helper to extract (front, back) pairs from an APKG package."""
    import json
    import tempfile
    import zipfile

    with zipfile.ZipFile(io.BytesIO(apkg_bytes)) as apkg:
        collection_content = apkg.read("collection.anki2")
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(collection_content)
            tmp_path = tmp.name

        try:
            conn = sqlite3.connect(tmp_path)
            cursor = conn.cursor()

            # Notes are in the 'notes' table; fields are stored as a single string
            # separated by 0x1f (unit separator). First field = front, second = back.
            cursor.execute("SELECT flds FROM notes")
            rows = cursor.fetchall()
            conn.close()

            cards = []
            for row in rows:
                fields = row[0].split("\x1f")
                if len(fields) >= 2:
                    front = fields[0]
                    back = fields[1]
                    cards.append((front, back))
            return cards
        finally:
            os.unlink(tmp_path)


# SM-06: Front Validity Validation
def test_generated_fronts_have_single_retrieval_target() -> None:
    """Verify generated Fronts present exactly one question/prompt (SM-06)."""
    # Arrange
    payload = {"text": "Python is a programming language. Anki is a spaced repetition app."}

    # Act
    generate_response = client.post("/api/v1/flashcards/generate", json=payload)
    package_id = generate_response.json()["data"]["package_id"]
    download_response = client.get(f"/api/v1/flashcards/{package_id}/download")

    # Assert
    cards = _extract_cards_from_apkg(download_response.content)
    assert len(cards) > 0, "Should generate at least one card"

    for front, back in cards:
        # Each Front should be a single question ending with ?
        assert front.strip().endswith("?"), f"Front should end with '?': {front}"
        assert front.count("?") == 1, f"Front should contain exactly one question: {front}"
        # Should follow the expected pattern
        assert "What is the key point about:" in front


# SM-07: Back Validity and Grounding Validation
def test_generated_backs_answer_front_and_grounded_in_source() -> None:
    """Verify Backs answer Fronts and all claims trace to source text (SM-07)."""
    # Arrange
    source_text = "Python is a programming language. Anki is a spaced repetition app. Both are tools."
    payload = {"text": source_text}

    # Act
    generate_response = client.post("/api/v1/flashcards/generate", json=payload)
    package_id = generate_response.json()["data"]["package_id"]
    download_response = client.get(f"/api/v1/flashcards/{package_id}/download")

    # Assert
    cards = _extract_cards_from_apkg(download_response.content)
    assert len(cards) > 0, "Should generate at least one card"

    for front, back in cards:
        # Back should answer the Front (stub uses source segment as Back)
        # Front asks "What is the key point about: {segment}?"
        expected_back = front.replace("What is the key point about: ", "").rstrip("?")
        assert back == expected_back, f"Back does not answer Front. Front: {front}, Back: {back}"

        # Back should be a substring of the source text (grounded)
        assert back in source_text, f"Back not found in source text: {back}"

        # No invented claims - Back should exactly match source segment
        assert back.strip() == back, "Back should not have extra whitespace"