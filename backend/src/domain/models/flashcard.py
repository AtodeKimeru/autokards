"""Flashcard domain value object.

Represents a single flashcard with front and back content
that follows the basic flashcard layout (FR-4).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Flashcard:
    """Immutable value object representing a single flashcard.

    Each flashcard has a front (question/prompt) and back (answer/explanation).
    The content should be concise and fit the basic front/back card layout.
    """

    front: str
    back: str

    def __post_init__(self) -> None:
        """Validate that front and back are non-empty after stripping whitespace."""
        if not self.front or not self.front.strip():
            raise ValueError("Front text must be non-empty")
        if not self.back or not self.back.strip():
            raise ValueError("Back text must be non-empty")

    @property
    def clean_front(self) -> str:
        """Return the front text stripped of leading/trailing whitespace."""
        return self.front.strip()

    @property
    def clean_back(self) -> str:
        """Return the back text stripped of leading/trailing whitespace."""
        return self.back.strip()