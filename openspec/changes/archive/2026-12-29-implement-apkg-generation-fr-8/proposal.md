# Proposal

## Why

FR-8 is a Must Have requirement for the MVP that has not been implemented. Users cannot import flashcard data into Anki Desktop because the system does not generate valid .apkg packages. This blocks AUTK-11 (FR-10) which requires .apkg download functionality.

## What Changes

- Create a new capability for Anki package generation
- Generate valid .apkg packages from Python flashcard data structures
- Package must be accepted by Anki Desktop 26.09.4 standard import workflow
- Bind generated cards to target deck by name (with `::` subdeck hierarchy)
- Support basic front/back card layout with no rich media or custom fields
- Add download endpoint to serve generated .apkg files after successful generation

## Capabilities

### New Capabilities
- `anki-package-generation`: Generate valid Anki .apkg packages from flashcard data structures, binding cards to deck names with `::` subdeck hierarchy, for import into Anki Desktop 26.09.4.

### Modified Capabilities
None (this introduces new functionality)

## Impact

- **New files**: Anki package generation module using anapkg or similar library
- **Modified files**: 
  - `backend/src/presentation/api/flashcards_router.py` - add download endpoint
  - `backend/src/application/services/` - add package generation service
  - `backend/src/domain/models/` - add package model if needed
  - Tests: `backend/tests/` - add tests for package generation and download

- **Dependencies**: Requires anapkg or compatible Python library for .apkg generation
- **API changes**: New GET endpoint `/api/v1/flashcards/{id}/download` for .apkg download