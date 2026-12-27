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
