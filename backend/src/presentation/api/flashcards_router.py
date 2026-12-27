"""Flashcard generation API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel

from src.application.schemas.generate_flashcards import GenerateFlashcardsRequest
from src.application.services.generate_flashcards_use_case import (
    GenerateFlashcardsUseCase,
    get_flashcards_use_case,
)

router = APIRouter(prefix="/api/v1/flashcards", tags=["flashcards"])


class GenerateResponse(BaseModel):
    """Response for flashcard generation."""

    success: bool
    data: dict[str, str | None | int]
    message: str


class PackageStatusResponse(BaseModel):
    """Response for package status check."""

    success: bool
    data: dict[str, str | int | float]


# Simple dependency provider
def provide_use_case() -> GenerateFlashcardsUseCase:
    """Provide a GenerateFlashcardsUseCase instance."""
    return get_flashcards_use_case()


@router.post(
    "/generate",
    status_code=202,
    response_model=GenerateResponse,
)
async def generate_flashcards(
    request: GenerateFlashcardsRequest,
    use_case: Annotated[GenerateFlashcardsUseCase, Depends(provide_use_case)],
) -> GenerateResponse:
    """Generate flashcards from submitted study text.

    Invalid (empty or whitespace-only) input raises ``ValidationError``
    which the global exception handler maps to HTTP 400. No ``.apkg``
    download is produced or offered for invalid input.

    Valid input returns 202 Accepted with a package_id for subsequent download.
    """
    # Generate the flashcard package
    package_id = use_case.generate_flashcard_package(
        study_text=request.text,
        target_deck_name=request.deck_name,
    )

    return GenerateResponse(
        success=True,
        data={
            "text": request.text,
            "status": "accepted",
            "package_id": package_id,
            "deck_name": request.deck_name,
        },
        message="Flashcard generation accepted. Download package when ready.",
    )


@router.get(
    "/{package_id}/status",
    response_model=PackageStatusResponse,
)
async def get_package_status(
    package_id: str,
    use_case: Annotated[GenerateFlashcardsUseCase, Depends(provide_use_case)],
) -> PackageStatusResponse:
    """Check the generation status of a flashcard package.

    Args:
        package_id: The unique identifier of the package to check.

    Returns:
        Package metadata including status, deck name, and flashcard count.

    Raises:
        HTTPException: 404 if package not found.
    """
    metadata = use_case.get_package_status(package_id)
    if metadata is None:
        raise HTTPException(
            status_code=404,
            detail=f"Package {package_id} not found",
        )
    return PackageStatusResponse(
        success=True,
        data=metadata,
    )


@router.get("/{package_id}/download")
async def download_flashcard_package(
    package_id: str,
    use_case: Annotated[GenerateFlashcardsUseCase, Depends(provide_use_case)],
) -> Response:
    """Download the generated Anki .apkg package.

    Args:
        package_id: The unique identifier of the package to download.

    Returns:
        The .apkg file as a downloadable attachment.

    Raises:
        HTTPException: 404 if package not found.
    """
    apkg_bytes = use_case.get_package_bytes(package_id)
    if apkg_bytes is None:
        raise HTTPException(
            status_code=404,
            detail=f"Package {package_id} not found",
        )

    return Response(
        content=apkg_bytes,
        media_type="application/anki-apkg",
        headers={
            "Content-Disposition": f"attachment; filename=flashcards_{package_id}.apkg",
            "Content-Length": str(len(apkg_bytes)),
        },
    )