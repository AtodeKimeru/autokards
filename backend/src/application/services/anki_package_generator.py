"""Service for generating Anki .apkg packages from flashcards.

Provides the capability to create valid Anki deck packages that can be
imported into Anki Desktop 26.09.4 and other compatible versions.
"""

from __future__ import annotations

import io

import genanki

from src.domain.models.flashcard import Flashcard


class DeckNameValidationError(Exception):
    """Raised when deck name validation fails."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class AnkiPackageGenerator:
    """Generates Anki .apkg packages from flashcard data structures.

    Creates valid Anki packages using the genanki library, binding
    generated cards to the specified deck name with `::` subdeck hierarchy.
    """

    def __init__(self, model: genanki.Model | None = None) -> None:
        """Initialize the generator with an optional custom model.

        Args:
            model: A genanki Model instance. Defaults to BASIC_MODEL
                which provides a standard Front/Back card layout.
        """
        self._model = model or genanki.BASIC_MODEL

    def generate(
        self,
        flashcards: list[Flashcard],
        target_deck_name: str,
    ) -> bytes:
        """Generate a valid .apkg package from flashcards.

        Args:
            flashcards: List of Flashcard objects to include in the package.
            target_deck_name: The deck name to target (supports `::` subdeck hierarchy).

        Returns:
            Bytes containing the complete .apkg package file.

        Raises:
            DeckNameValidationError: When deck name is invalid (empty or
                contains empty segments after splitting by `::`).
            ValueError: When flashcards is empty.
        """
        self._validate_deck_name(target_deck_name)

        if not flashcards:
            raise ValueError("Cannot generate package from empty flashcard list")

        deck = genanki.Deck(
            # Use a deterministic ID based on deck name for consistency
            deck_id=self._generate_deck_id(target_deck_name),
            name=target_deck_name,
        )

        for flashcard in flashcards:
            note = genanki.Note(
                model=self._model,
                fields=[flashcard.clean_front, flashcard.clean_back],
            )
            deck.add_note(note)

        package = genanki.Package(deck)

        # Use a fixed timestamp for deterministic output (hermetic builds)
        # This ensures the same input always produces the same .apkg bytes
        frozen_timestamp = 1700000000.0  # Fixed timestamp for reproducibility

        # Write to a BytesIO buffer to get the bytes without creating a file
        buffer = io.BytesIO()
        package.write_to_file(buffer, timestamp=frozen_timestamp)
        return buffer.getvalue()

    def _validate_deck_name(self, deck_name: str) -> None:
        """Validate the deck name for Anki import.

        Deck names must be non-empty and not contain empty segments
        after splitting by `::` (which represents subdeck hierarchy).

        Args:
            deck_name: The deck name to validate.

        Raises:
            DeckNameValidationError: If the deck name is invalid.
        """
        if not deck_name or not deck_name.strip():
            raise DeckNameValidationError("Deck name must be non-empty")

        stripped_name = deck_name.strip()

        # Check for empty segments (e.g., "::Spanish" or "Cards::")
        if "::" in stripped_name:
            segments = stripped_name.split("::")
            for segment in segments:
                if not segment.strip():
                    raise DeckNameValidationError(
                        f"Deck name contains empty segment: '{deck_name}'"
                    )

    def _generate_deck_id(self, deck_name: str) -> int:
        """Generate a deterministic 32-bit deck ID from the deck name.

        This ensures the same deck name always maps to the same deck ID,
        which is important for Anki's import behavior (deck merging).

        Args:
            deck_name: The deck name to generate an ID for.

        Returns:
            A 32-bit integer deck ID.
        """
        import hashlib
        
        # Use MD5 hash for deterministic ID generation across Python sessions
        # This ensures consistent deck IDs for import preservation
        md5_hash = hashlib.md5(deck_name.encode('utf-8')).hexdigest()
        # Take first 8 hex chars and convert to integer, ensure positive 32-bit
        return int(md5_hash[:8], 16)