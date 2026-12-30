# Tasks

## 1. Setup and Dependencies

- [x] 1.1 Add genanki to backend dependencies (backend/pyproject.toml) and verify `uv sync` succeeds
- [x] 1.2 Create package generation service module in backend/src/application/services/

## 2. Core Implementation

- [x] 2.1 Implement AnkiPackageGenerator as a service class with method `generate(flashcards, target_deck_name)`
- [x] 2.2 Implement conversion of flashcard data structures to genanki Note format
- [x] 2.3 Add deck name validation and sanitization (rejects empty names, empty `::` segments)
- [x] 2.4 Generate valid .apkg bytes from the genanki package
- [x] 2.5 Add unit tests for package generation with fixture data

## 3. Integration

- [x] 3.1 Update GenerateFlashcardsRequest schema to include optional `deck_name`
- [x] 3.2 Modify GenerateFlashcardsUseCase to instantiate and use AnkiPackageGenerator
- [x] 3.3 Add new GET endpoint `/api/v1/flashcards/{id}/download` for .apkg download
- [x] 3.4 Store generated package metadata (file path, package ID) after generation
- [x] 3.5 Add endpoint to check generation status and serve download link

## 4. Verification

- [x] 4.1 Run all existing tests to verify no regressions
- [x] 4.2 Add integration tests for download endpoint and file serving
- [x] 4.3 Verify generated .apkg imports successfully into Anki Desktop 26.09.4

## Workflow follow-up

- Archive the change after PR review and merge.