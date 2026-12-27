"""Pydantic request schema for flashcard generation input."""

from pydantic import BaseModel, Field


class GenerateFlashcardsRequest(BaseModel):
    """Request body for generating flashcards from study text.

    Carries the submitted `text` that the domain layer will validate
    before generation proceeds. Optionally includes a `deck_name`
    to specify the target Anki deck for the generated flashcards.
    """

    text: str = Field(..., description="Study text used to generate flashcards")
    deck_name: str | None = Field(
        default=None,
        description="Target Anki deck name (supports :: for subdeck hierarchy)",
        examples=["Spanish::Verbs", "Biology 101"],
    )
