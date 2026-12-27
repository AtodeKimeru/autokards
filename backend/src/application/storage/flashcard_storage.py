"""In-memory storage for generated flashcard packages.

This is a stub implementation for MVP. In production, this would be replaced
with a proper database-backed store (e.g., PostgreSQL with Alembic migrations).

Handles storing and retrieving generated Anki .apkg packages with associated
metadata such as generation timestamps, package IDs, and deck names.
"""

from __future__ import annotations

import uuid
from typing import Dict, Optional

from src.application.services.anki_package_generator import AnkiPackageGenerator

# Module-level singleton storage for in-memory persistence across requests
_default_storage: Optional[FlashcardStorage] = None


def get_default_storage() -> FlashcardStorage:
    """Get the default singleton storage instance.

    Returns:
        The default FlashcardStorage singleton.
    """
    global _default_storage
    if _default_storage is None:
        _default_storage = FlashcardStorage()
    return _default_storage


def reset_default_storage() -> None:
    """Reset the default storage (useful for testing)."""
    global _default_storage
    _default_storage = FlashcardStorage()


class FlashcardPackage:
    """Represents a generated Anki flashcard package with metadata."""

    def __init__(
        self,
        package_id: str,
        deck_name: str,
        apkg_bytes: bytes,
        generated_at: Optional[float] = None,
        flashcard_count: Optional[int] = None,
    ) -> None:
        """Initialize a flashcard package.

        Args:
            package_id: Unique identifier for this generated package.
            deck_name: The target Anki deck name (with :: subdeck hierarchy).
            apkg_bytes: The generated .apkg package as bytes.
            generated_at: Unix timestamp when the package was generated.
            flashcard_count: Number of flashcards included in the package.
        """
        self.package_id = package_id
        self.deck_name = deck_name
        self.apkg_bytes = apkg_bytes
        self.generated_at = generated_at or 0.0
        self.flashcard_count = flashcard_count


class FlashcardStorage:
    """Simple in-memory storage for flashcard generation packages.

    Stores packages in a dictionary keyed by package_id for quick retrieval.
    Thread-safe operations are not guaranteed - use with caution in async context.
    """

    def __init__(self) -> None:
        """Initialize empty storage."""
        self._packages: Dict[str, FlashcardPackage] = {}

    def save(self, package: FlashcardPackage) -> str:
        """Save a generated package to storage.

        Args:
            package: The FlashcardPackage instance to store.

        Returns:
            The package_id that was assigned (or the existing one if re-saving).
        """
        self._packages[package.package_id] = package
        return package.package_id

    def get(self, package_id: str) -> Optional[FlashcardPackage]:
        """Retrieve a package from storage by its ID.

        Args:
            package_id: The unique identifier of the package to retrieve.

        Returns:
            The FlashcardPackage if found, None otherwise.
        """
        return self._packages.get(package_id)

    def exists(self, package_id: str) -> bool:
        """Check if a package exists in storage.

        Args:
            package_id: The unique identifier to check.

        Returns:
            True if the package exists, False otherwise.
        """
        return package_id in self._packages

    def list_all(self) -> list[FlashcardPackage]:
        """List all stored packages.

        Returns:
            List of all FlashcardPackage instances currently in storage.
        """
        return list(self._packages.values())

    def delete(self, package_id: str) -> bool:
        """Delete a package from storage.

        Args:
            package_id: The unique identifier of the package to delete.

        Returns:
            True if the package was deleted, False if it didn't exist.
        """
        if package_id in self._packages:
            del self._packages[package_id]
            return True
        return False