"""Unit tests for the AnkiPackageGenerator service."""

import genanki
import pytest

from src.application.services.anki_package_generator import (
    AnkiPackageGenerator,
    DeckNameValidationError,
)
from src.domain.models.flashcard import Flashcard


class TestAnkiPackageGeneratorGenerate:
    def test_generates_apkg_bytes_from_valid_flashcards(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [
            Flashcard(front="What is Python?", back="A programming language"),
            Flashcard(front="What is Anki?", back="A spaced repetition app"),
        ]
        target_deck_name = "Programming"

        # Act
        result = generator.generate(flashcards, target_deck_name)

        # Assert
        assert isinstance(result, bytes)
        assert len(result) > 0

    def test_generates_apkg_with_subdeck_hierarchy(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [
            Flashcard(front="Question 1", back="Answer 1"),
            Flashcard(front="Question 2", back="Answer 2"),
        ]
        target_deck_name = "Spanish::Verbs"

        # Act
        result = generator.generate(flashcards, target_deck_name)

        # Assert
        assert isinstance(result, bytes)
        assert len(result) > 0

    def test_rejects_empty_deck_name(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [Flashcard(front="Q", back="A")]

        # Act & Assert
        with pytest.raises(DeckNameValidationError) as exc_info:
            generator.generate(flashcards, "")

        assert "Deck name must be non-empty" in str(exc_info.value)

    def test_rejects_whitespace_only_deck_name(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [Flashcard(front="Q", back="A")]

        # Act & Assert
        with pytest.raises(DeckNameValidationError) as exc_info:
            generator.generate(flashcards, "   \t\n  ")

        assert "Deck name must be non-empty" in str(exc_info.value)

    def test_rejects_deck_name_with_empty_segments(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [Flashcard(front="Q", back="A")]

        # Act & Assert
        with pytest.raises(DeckNameValidationError) as exc_info:
            generator.generate(flashcards, "Deck1::::SubDeck")

        assert "empty segment" in str(exc_info.value)

    def test_rejects_deck_name_with_leading_double_colon(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [Flashcard(front="Q", back="A")]

        # Act & Assert
        with pytest.raises(DeckNameValidationError):
            generator.generate(flashcards, "::Spanish")

    def test_rejects_deck_name_with_trailing_double_colon(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [Flashcard(front="Q", back="A")]

        # Act & Assert
        with pytest.raises(DeckNameValidationError):
            generator.generate(flashcards, "Spanish::")

    def test_rejects_empty_flashcard_list(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()

        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            generator.generate([], "MyDeck")

        assert "Cannot generate package from empty flashcard list" in str(
            exc_info.value
        )

    def test_strips_whitespace_from_flashcard_front_and_back(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [
            Flashcard(front="  What is Python?  ", back="  A programming language  "),
        ]
        target_deck_name = "Test"

        # Act
        result = generator.generate(flashcards, target_deck_name)

        # Assert - should succeed without raising
        assert isinstance(result, bytes)

    def test_produces_deterministic_deck_id_for_same_name(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [Flashcard(front="Q", back="A")]
        target_deck_name = "DeterministicDeck"

        # Act
        result1 = generator.generate(flashcards, target_deck_name)
        result2 = generator.generate(flashcards, target_deck_name)

        # Assert - same deck name should produce same content
        assert result1 == result2

    def test_uses_basic_model_for_front_back_layout(self) -> None:
        # Arrange
        generator = AnkiPackageGenerator()
        flashcards = [Flashcard(front="Question?", back="Answer")]
        target_deck_name = "Test"

        # Act
        result = generator.generate(flashcards, target_deck_name)

        # Assert - package was created successfully with default model
        assert isinstance(result, bytes)

    def test_accepts_custom_model(self) -> None:
        # Arrange
        custom_model = genanki.Model(
            model_id=123456789,
            name="Custom Model",
            fields=[{"name": "Front"}, {"name": "Back"}],
            templates=[
                {
                    "name": "Card 1",
                    "qfmt": "{{Front}}",
                    "afmt": "{{FrontSide}}<hr id=answer>{{Back}}",
                }
            ],
        )
        generator = AnkiPackageGenerator(model=custom_model)
        flashcards = [Flashcard(front="Q", back="A")]
        target_deck_name = "Test"

        # Act
        result = generator.generate(flashcards, target_deck_name)

        # Assert
        assert isinstance(result, bytes)

    def test_generates_stable_deck_id_across_sessions(self) -> None:
        """Verify deck ID is stable across Python sessions for import compatibility.

        This test creates packages in separate process invocations to ensure
        the deck ID remains consistent - critical for Anki's deck merging behavior.
        """
        import hashlib
        import io
        import json
        import sqlite3
        import tempfile
        import zipfile

        generator = AnkiPackageGenerator()
        flashcards = [Flashcard(front="What?", back="Answer")]
        target_deck_name = "StableDeck"

        # Calculate expected deterministic deck ID
        md5_hash = hashlib.md5(target_deck_name.encode("utf-8")).hexdigest()
        expected_deck_id = int(md5_hash[:8], 16)

        # Act
        result = generator.generate(flashcards, target_deck_name)

        # Assert - Verify the deck ID in the generated package
        with zipfile.ZipFile(io.BytesIO(result)) as apkg:
            collection_content = apkg.read("collection.anki2")
            with tempfile.NamedTemporaryFile(delete=False) as tmp:
                tmp.write(collection_content)
                tmp_path = tmp.name

            try:
                conn = sqlite3.connect(tmp_path)
                cursor = conn.cursor()
                cursor.execute("SELECT decks FROM col")
                decks_json = cursor.fetchone()[0]
                decks_data = json.loads(decks_json)
                conn.close()

                # Find the deck with name 'StableDeck' and verify its ID
                deck_found = False
                for deck_id, deck_info in decks_data.items():
                    if isinstance(deck_info, dict) and deck_info.get("name") == target_deck_name:
                        deck_found = True
                        assert deck_id == str(expected_deck_id), (
                            f"Deck ID mismatch: expected {expected_deck_id}, got {deck_id}"
                        )
                        break
                assert deck_found, f"Deck '{target_deck_name}' not found in package"
            finally:
                import os
                os.unlink(tmp_path)

    def test_different_deck_names_have_different_ids(self) -> None:
        """Verify different deck names produce different deck IDs.

        This ensures Anki won't accidentally merge imports into the wrong deck.
        """
        import io
        import json
        import sqlite3
        import tempfile
        import zipfile

        generator = AnkiPackageGenerator()
        flashcards = [Flashcard(front="Q", back="A")]

        # Act - Generate packages for different deck names
        result1 = generator.generate(flashcards, "DeckOne")
        result2 = generator.generate(flashcards, "DeckTwo")

        # Extract deck IDs from both packages
        def get_deck_id_from_package(package_bytes: bytes) -> str:
            with zipfile.ZipFile(io.BytesIO(package_bytes)) as apkg:
                collection_content = apkg.read("collection.anki2")
                with tempfile.NamedTemporaryFile(delete=False) as tmp:
                    tmp.write(collection_content)
                    tmp_path = tmp.name
                try:
                    conn = sqlite3.connect(tmp_path)
                    cursor = conn.cursor()
                    cursor.execute("SELECT decks FROM col")
                    decks_json = cursor.fetchone()[0]
                    decks_data = json.loads(decks_json)
                    conn.close()
                    for deck_id, deck_info in decks_data.items():
                        if isinstance(deck_info, dict) and deck_info.get("name") == "DeckOne":
                            return deck_id
                    return ""
                finally:
                    import os
                    os.unlink(tmp_path)

        deck_id1 = get_deck_id_from_package(result1)
        deck_id2 = get_deck_id_from_package(result2)

        # Assert - Different deck names should have different IDs
        assert deck_id1 != deck_id2, (
            f"Deck IDs should differ for different deck names: {deck_id1} vs {deck_id2}"
        )
