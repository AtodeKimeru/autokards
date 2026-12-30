"""Application use case for generating flashcards from study text.

Validates the submitted study text at the generation entry point and
stops the flow without invoking generation when input is invalid
(FR-3). Valid input proceeds by returning the validated ``StudyText``
for downstream flashcard generation (FR-4, separate change).

For FR-8, this use case now supports generating complete Anki .apkg
packages with deck name binding and provides a package ID for download.
"""

from typing import Optional
import uuid

from pydantic import ValidationError

from src.application.schemas.generate_flashcards import GenerateFlashcardsRequest
from src.application.services.anki_package_generator import AnkiPackageGenerator
from src.application.services.flashcard_generator import FlashcardGenerator
from src.application.storage.flashcard_storage import (
    FlashcardPackage,
    FlashcardStorage,
    get_default_storage,
)
from src.domain.models.flashcard import Flashcard
from src.domain.models.study_text import StudyText


def get_flashcards_use_case(
    flashcard_generator: Optional[FlashcardGenerator] = None,
    anki_package_generator: Optional[AnkiPackageGenerator] = None,
    storage: Optional[FlashcardStorage] = None,
) -> "GenerateFlashcardsUseCase":
    """Dependency factory providing a ``GenerateFlashcardsUseCase`` instance.

    Args:
        flashcard_generator: Service for generating flashcards from study text.
            Defaults to a new FlashcardGenerator() if not provided.
        anki_package_generator: Service for generating Anki .apkg packages.
            Defaults to a new AnkiPackageGenerator() if not provided.
        storage: Storage for saving and retrieving generated packages.
            Defaults to the singleton FlashcardStorage() if not provided.

    Returns:
        A ``GenerateFlashcardsUseCase`` instance wired with dependencies.
    """
    return GenerateFlashcardsUseCase(
        flashcard_generator=flashcard_generator or FlashcardGenerator(),
        anki_package_generator=anki_package_generator or AnkiPackageGenerator(),
        storage=storage or get_default_storage(),
    )


class GenerateFlashcardsUseCase:
    """Orchestrates input validation and flashcard generation workflow."""

    def __init__(
        self,
        flashcard_generator: Optional[FlashcardGenerator] = None,
        anki_package_generator: Optional[AnkiPackageGenerator] = None,
        storage: Optional[FlashcardStorage] = None,
    ) -> None:
        """Initialize with required services.

        Args:
            flashcard_generator: Service for generating flashcards from study text.
            anki_package_generator: Service for generating Anki .apkg packages.
            storage: Storage for saving and retrieving generated packages.

        Note:
            Dependencies default to new instances if not provided. This supports
            both production DI (via get_flashcards_use_case) and backward-compatible
            test instantiation (GenerateFlashcardsUseCase()).
        """
        from src.domain.models.flashcard import Flashcard  # Local import to avoid cycle

        self._flashcard_generator = flashcard_generator or FlashcardGenerator()
        self._anki_package_generator = anki_package_generator or AnkiPackageGenerator()
        self._storage = storage or get_default_storage()
        self._Flashcard = Flashcard

    def execute(self, request: GenerateFlashcardsRequest) -> StudyText:
        """Validate the request and return study text ready for generation.

        Args:
            request: The request containing study text to generate flashcards from.

        Returns:
            StudyText: The validated study text.

        Raises:
            ValidationError: When the text is empty or whitespace-only.
        """
        study_text = StudyText(value=request.text)
        return study_text

    def generate_flashcard_package(
        self,
        study_text: str,
        target_deck_name: Optional[str] = None,
        flashcard_count: int = 10,
    ) -> str:
        """Generate a complete Anki .apkg package.

        This is the core workflow for FR-8:
        1. Validate input
        2. Generate flashcards from study text
        3. Create .apkg package with deck name binding
        4. Store package with metadata
        5. Return package ID

        Args:
            study_text: The raw study text to generate flashcards from.
            target_deck_name: Optional target Anki deck name with :: subdeck hierarchy.
            flashcard_count: Maximum number of flashcards to generate.

        Returns:
            The unique package ID for this generated package.

        Raises:
            ValidationError: When the text is empty or whitespace-only.
            ValueError: When deck name validation fails or other input issues.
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
            generated_at=0.0,  # Fixed timestamp for deterministic output
            flashcard_count=len(flashcards),
        )

        # Store the package
        self._storage.save(package)

        return package_id

    def get_package_status(self, package_id: str) -> Optional[dict]:
        """Get the status/metadata of a generated package.

        Args:
            package_id: The unique identifier of the package to check.

        Returns:
            Dict with package metadata if found, None otherwise.
        """
        package = self._storage.get(package_id)
        if package:
            return {
                "package_id": package.package_id,
                "deck_name": package.deck_name,
                "flashcard_count": package.flashcard_count,
                "generated_at": package.generated_at,
                "status": "completed",
            }
        return None

    def get_package_bytes(self, package_id: str) -> Optional[bytes]:
        """Get the .apkg package bytes for download.

        Args:
            package_id: The unique identifier of the package.

        Returns:
            The .apkg bytes if found, None otherwise.
        """
        package = self._storage.get(package_id)
        if package:
            return package.apkg_bytes
        return None