"""Unit tests for the Flashcard domain model."""

import pytest

from src.domain.models.flashcard import Flashcard


class TestFlashcard:
    def test_creates_instance_when_both_front_and_back_are_valid_strings(self) -> None:
        # Arrange / Act
        flashcard = Flashcard(front="What is Python?", back="A programming language")

        # Assert
        assert flashcard.front == "What is Python?"
        assert flashcard.back == "A programming language"

    def test_rejects_empty_front_text_when_no_characters_provided(self) -> None:
        # Arrange / Act / Assert
        with pytest.raises(ValueError) as exc_info:
            Flashcard(front="", back="Some answer")

        assert exc_info.value.args[0] == "Front text must be non-empty"

    def test_rejects_whitespace_only_front_text_when_no_characters_provided(self) -> None:
        # Arrange / Act / Assert
        with pytest.raises(ValueError) as exc_info:
            Flashcard(front="   \t\n  ", back="Some answer")

        assert exc_info.value.args[0] == "Front text must be non-empty"

    def test_rejects_empty_back_text_when_no_characters_provided(self) -> None:
        # Arrange / Act / Assert
        with pytest.raises(ValueError) as exc_info:
            Flashcard(front="Some question", back="")

        assert exc_info.value.args[0] == "Back text must be non-empty"

    def test_rejects_whitespace_only_back_text_when_no_characters_provided(self) -> None:
        # Arrange / Act / Assert
        with pytest.raises(ValueError) as exc_info:
            Flashcard(front="Some question", back="   \t\n  ")

        assert exc_info.value.args[0] == "Back text must be non-empty"

    def test_strips_whitespace_from_front_and_back_when_creating_instance(self) -> None:
        # Arrange / Act
        flashcard = Flashcard(
            front="  What is Python?  ",
            back="  A programming language  ",
        )

        # Assert
        assert flashcard.front == "  What is Python?  "
        assert flashcard.back == "  A programming language  "
        assert flashcard.clean_front == "What is Python?"
        assert flashcard.clean_back == "A programming language"

    def test_is_immutable_when_attempting_to_reassign_front(self) -> None:
        # Arrange
        flashcard = Flashcard(front="Question?", back="Answer")

        # Act / Assert
        with pytest.raises(AttributeError):
            flashcard.front = "Different question"

    def test_is_immutable_when_attempting_to_reassign_back(self) -> None:
        # Arrange
        flashcard = Flashcard(front="Question?", back="Answer")

        # Act / Assert
        with pytest.raises(AttributeError):
            flashcard.back = "Different answer"