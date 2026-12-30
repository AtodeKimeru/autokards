"""Service for generating flashcards from study text.

This is a stub implementation for MVP. The actual LLM-based generation
will be implemented as part of FR-4 (Flashcard Content Generation).

For now, we use a simple deterministic approach that creates flashcards
from sentence-like structures in the text.
"""

from src.domain.models.flashcard import Flashcard
from src.domain.models.study_text import StudyText


class FlashcardGenerator:
    """Generates flashcards from study text.

    This is a simple stub implementation for MVP that creates flashcards
    from the study text. The actual implementation will use an LLM
    provider to extract Q&A pairs from the study text.
    """

    def generate(
        self,
        study_text: StudyText,
        count: int = 10,
    ) -> list[Flashcard]:
        """Generate flashcards from study text.

        Args:
            study_text: The validated study text to generate flashcards from.
            count: Maximum number of flashcards to generate.

        Returns:
            List of Flashcard objects with front/back content.
        """
        # Simple stub - split text by punctuation and create Q&A pairs
        content = study_text.value
        parts = self._split_into_parts(content)

        flashcards = []
        for i in range(min(count, len(parts))):
            question = self._make_question(parts[i])
            answer = parts[i]
            flashcards.append(Flashcard(front=question, back=answer))

        return flashcards

    def _split_into_parts(self, text: str) -> list[str]:
        """Split text into extractable parts for flashcards."""
        # Simple approach: split by newlines and punctuation
        parts = []
        current = []

        for char in text:
            current.append(char)
            if char in ".!?":
                part = "".join(current).strip()
                if len(part) > 10:  # Only keep meaningful parts
                    parts.append(
                        part[:-1]  # Remove the punctuation
                    )
                current = []

        # Add remaining text
        if current:
            part = "".join(current).strip()
            if len(part) > 10:
                parts.append(part)

        return parts

    def _make_question(self, answer: str) -> str:
        """Create a question from an answer."""
        return f"What is the key point about: {answer[:50]}?"