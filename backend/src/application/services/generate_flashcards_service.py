"""Service for generating flashcard packages with deck name targeting.

This service handles the complete workflow:
1. Generates flashcards from study text
2. Creates Anki .apkg packages with deck name binding
3. Stores packages with metadata for download access
"""

from __future__ import annotations

import time
import uuid
from typing import Optional

from src.application.services.anki_package_generator import AnkiPackageGenerator
from src.application.services.flashcard_generator import FlashcardGenerator
from src.application.storage.flashcard_storage import (
    FlashcardPackage,
    FlashcardStorage,
)
from src.domain.models.flashcard import Flashcard
from src.domain.models.study_text import StudyText


class GenerateFlashcardsService:
    """Service for generating Anki .apkg packages from study text.

    Provides the complete workflow for flashcard generation and package creation
    with deck name targeting (FR-8).
    """

    def __init__(
        self,
        flashcard_generator: FlashcardGenerator,
        anki_package_generator: AnkiPackageGenerator,
        storage: FlashcardStorage,
    ) -> None:
        """Initialize the service with dependencies.

        Args:
            flashcard_generator: Service for generating flashcards from study text.
            anki_package_generator: Service for generating Anki .apkg packages.
            storage: Storage for saving and retrieving generated packages.
        """
        self._flashcard_generator = flashcard_generator
        self._anki_package_generator = anki_package_generator
        self._storage = storage

    def generate_package(
        self,
        study_text: str,
        target_deck_name: Optional[str] = None,
        flashcard_count: int = 10,
    ) -> str:
        """Generate a complete Anki .apkg package.

        This is the core workflow for FR-8:
        1. Generate flashcards from study text
        2. Create .apkg package with deck name binding
        3. Store package with metadata
        4. Return package ID

        Args:
            study_text: The raw study text to generate flashcards from.
            target_deck_name: Optional target Anki deck name with :: subdeck hierarchy.
            flashcard_count: Maximum number of flashcards to generate.

        Returns:
            The unique package ID for this generated package.

        Raises:
            ValueError: If deck name validation fails or other input issues.
        """
        # Create StudyText object which will validate the input
        study_text_obj = StudyText(value=study_text)

        # Generate flashcards from the study text
        flashcards: list[Flashcard] = self._flashcard_generator.generate(
            study_text_obj, count=flashcard_count
        )

        # Determine deck name (use default if not provided)
        deck_name = target_deck_name or "DefaultDeck"

        # Generate the .apkg package
        apkg_bytes = self._anki_package_generator.generate(flashcards, deck_name)

        # Create package metadata
        package_id = str(uuid.uuid4())
        package = FlashcardPackage(
            package_id=package_id,
            deck_name=deck_name,
            apkg_bytes=apkg_bytes,
            generated_at=time.time(),
            flashcard_count=len(flashcards),
        )

        # Store the package
        self._storage.save(package)

        return package_id

    def get_package(self, package_id: str) -> Optional[FlashcardPackage]:
        """Retrieve a generated package from storage.

        Args:
            package_id: The unique identifier of the package to retrieve.

        Returns:
            FlashcardPackage if found, None otherwise.
        """
        return self._storage.get(package_id)

    def get_package_bytes(self, package_id: str) -> Optional[bytes]:
        """Get the .apkg package bytes for download.

        Args:
            package_id: The unique identifier of the package.

        Returns:
            The .apkg bytes if found, None otherwise.
        """
        package = self.get_package(package_id)
        if package:
            return package.apkg_bytes
        return None

    def get_package_metadata(self, package_id: str) -> Optional[dict]:
        """Get metadata for a package (for status checks).

        Args:
            package_id: The unique identifier of the package.

        Returns:
            Dict with package metadata if found, None otherwise.
        """
        package = self.get_package(package_id)
        if package:
            return {
                "package_id": package.package_id,
                "deck_name": package.deck_name,
                "flashcard_count": package.flashcard_count,
                "generated_at": package.generated_at,
                "status": "completed",
            }
        return None