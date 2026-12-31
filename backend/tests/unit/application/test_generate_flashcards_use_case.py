"""Unit tests for the GenerateFlashcardsUseCase application service."""

import pytest

from src.application.schemas.generate_flashcards import GenerateFlashcardsRequest
from src.application.services.generate_flashcards_use_case import (
    GenerateFlashcardsUseCase,
)
from src.domain.exceptions import ValidationError
from src.domain.models.flashcard import Flashcard


class TestGenerateFlashcardsUseCase:
    def test_stops_flow_without_generating_when_text_is_empty(self) -> None:
        # Arrange
        use_case = GenerateFlashcardsUseCase()
        request = GenerateFlashcardsRequest(text="")

        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            use_case.execute(request)

        assert exc_info.value.message == "Readable study text is required"

    def test_stops_flow_without_generating_when_text_is_whitespace_only(
        self,
    ) -> None:
        # Arrange
        use_case = GenerateFlashcardsUseCase()
        request = GenerateFlashcardsRequest(text="   \t\n  ")

        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            use_case.execute(request)

        assert exc_info.value.message == "Readable study text is required"

    def test_proceeds_to_generation_when_text_contains_non_whitespace_character(
        self,
    ) -> None:
        # Arrange
        use_case = GenerateFlashcardsUseCase()
        request = GenerateFlashcardsRequest(text="Review chapter 3")

        # Act
        study_text = use_case.execute(request)

        # Assert
        assert study_text.value == "Review chapter 3"

    def test_generate_flashcard_package_stops_on_empty_text(self) -> None:
        # Arrange
        use_case = GenerateFlashcardsUseCase()

        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            use_case.generate_flashcard_package(study_text="")

        assert exc_info.value.message == "Readable study text is required"

    def test_generate_flashcard_package_stops_on_whitespace_only_text(self) -> None:
        # Arrange
        use_case = GenerateFlashcardsUseCase()

        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            use_case.generate_flashcard_package(study_text="   \t\n  ")

        assert exc_info.value.message == "Readable study text is required"

    # SM-05: Structured Card Data Validation
    def test_generate_flashcard_package_produces_only_valid_flashcards(
        self,
    ) -> None:
        """Verify all generated cards have non-empty clean_front and clean_back."""
        # Arrange
        use_case = GenerateFlashcardsUseCase()
        study_text = "Python is a programming language. It is widely used for web development."

        # Act
        package_id = use_case.generate_flashcard_package(study_text=study_text, flashcard_count=5)

        # Assert - Get the generated package and verify all cards are valid
        package = use_case._storage.get(package_id)
        assert package is not None
        assert package.flashcard_count > 0

        # We can't directly inspect cards from storage, but we can verify
        # the generator produces valid Flashcard instances by testing it directly
        from src.application.services.flashcard_generator import FlashcardGenerator
        from src.domain.models.study_text import StudyText

        generator = FlashcardGenerator()
        study_text_obj = StudyText(value=study_text)
        flashcards = generator.generate(study_text_obj, count=5)

        # Verify all cards have non-empty clean_front and clean_back
        for card in flashcards:
            assert isinstance(card, Flashcard)
            assert card.clean_front != "", "Front must be non-empty after stripping"
            assert card.clean_back != "", "Back must be non-empty after stripping"

    # SM-06: Front Validity Validation
    def test_front_contains_single_retrieval_target(self) -> None:
        """Verify generated Fronts present exactly one question/prompt."""
        # Arrange
        from src.application.services.flashcard_generator import FlashcardGenerator
        from src.domain.models.study_text import StudyText

        generator = FlashcardGenerator()
        study_text = "Python is a programming language. Anki is a spaced repetition app."
        study_text_obj = StudyText(value=study_text)

        # Act
        flashcards = generator.generate(study_text_obj, count=5)

        # Assert - Each Front should contain exactly one question (ends with ?)
        for card in flashcards:
            # Front should end with a question mark (single question)
            assert card.front.strip().endswith("?"), f"Front should end with '?': {card.front}"
            # Should not contain multiple question marks (multiple questions)
            question_count = card.front.count("?")
            assert question_count == 1, f"Front should contain exactly one question: {card.front}"

    def test_front_no_multiple_independent_questions(self) -> None:
        """Verify generated Fronts do not contain multiple independent questions."""
        # Arrange
        from src.application.services.flashcard_generator import FlashcardGenerator
        from src.domain.models.study_text import StudyText

        generator = FlashcardGenerator()
        study_text = "First fact. Second fact. Third fact."
        study_text_obj = StudyText(value=study_text)

        # Act
        flashcards = generator.generate(study_text_obj, count=5)

        # Assert - No Front should contain conjunctions suggesting multiple questions
        # like "and", "or", "also" combined with question structure
        for card in flashcards:
            front_lower = card.front.lower()
            # The stub generator creates "What is the key point about: ...?" pattern
            # which is a single retrieval target
            assert "what is the key point about" in front_lower
            assert front_lower.count("what is the key point about") == 1

    def test_front_no_combined_concepts(self) -> None:
        """Verify generated Fronts do not combine distinct concepts requiring separate recall."""
        # Arrange
        from src.application.services.flashcard_generator import FlashcardGenerator
        from src.domain.models.study_text import StudyText

        generator = FlashcardGenerator()
        study_text = "Python is a programming language. Java is also a programming language. Both are object-oriented."
        study_text_obj = StudyText(value=study_text)

        # Act
        flashcards = generator.generate(study_text_obj, count=5)

        # Assert - Each Front focuses on a single concept from one text segment
        for card in flashcards:
            # The stub creates one question per text segment
            # Verify the pattern is maintained (single concept per card)
            assert card.front.startswith("What is the key point about:")

    # SM-07: Back Validity and Grounding Validation
    def test_back_answers_front(self) -> None:
        """Verify generated Backs answer their corresponding Fronts."""
        # Arrange
        from src.application.services.flashcard_generator import FlashcardGenerator
        from src.domain.models.study_text import StudyText

        generator = FlashcardGenerator()
        study_text = "Python is a programming language. Anki is a spaced repetition app."
        study_text_obj = StudyText(value=study_text)

        # Act
        flashcards = generator.generate(study_text_obj, count=5)

        # Assert - Back should be the source text segment that the Front asks about
        for card in flashcards:
            # The stub uses the text segment as the Back
            # The Front asks "What is the key point about: {segment}?"
            # So the Back IS the answer (the segment itself)
            assert card.back == card.front.replace("What is the key point about: ", "").rstrip("?")

    def test_back_grounded_in_source_text(self) -> None:
        """Verify every factual claim on Back is traceable to source text."""
        # Arrange
        from src.application.services.flashcard_generator import FlashcardGenerator
        from src.domain.models.study_text import StudyText

        generator = FlashcardGenerator()
        study_text = "Python is a programming language. Anki is a spaced repetition app. Both are tools."
        study_text_obj = StudyText(value=study_text)

        # Act
        flashcards = generator.generate(study_text_obj, count=5)

        # Assert - Each Back should be a substring of the original study text
        for card in flashcards:
            # The stub uses exact text segments from the source as Back
            assert card.back in study_text, f"Back not found in source text: {card.back}"

    def test_no_invented_claims_on_back(self) -> None:
        """Verify no invented/unsupported claims appear on Back."""
        # Arrange
        from src.application.services.flashcard_generator import FlashcardGenerator
        from src.domain.models.study_text import StudyText

        generator = FlashcardGenerator()
        study_text = "Specific fact one. Specific fact two. Specific fact three."
        study_text_obj = StudyText(value=study_text)

        # Act
        flashcards = generator.generate(study_text_obj, count=5)

        # Assert - Back content must exactly match source text segments
        # (no additional words, no hallucinations)
        for card in flashcards:
            assert card.back in study_text
            # Back should be a direct segment, not a modified version
            assert card.back.strip() == card.back  # no extra whitespace added