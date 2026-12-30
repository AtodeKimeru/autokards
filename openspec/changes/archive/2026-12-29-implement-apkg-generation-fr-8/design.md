# Design

## Context

The current flashcard generation flow validates input but does not yet implement `.apkg` generation or download (FR-8, FR-10). The backend is built with FastAPI. We need to integrate an Anki package generation capability that adheres to the documented requirements (FR-8).

## Goals / Non-Goals

**Goals:**
- Implement a service/component to generate valid `.apkg` files.
- Integrate Anki deck-name targeting (FR-7) into the generation process.
- Ensure compliance with requirements for Front/Back layout (FR-4).
- Ensure the package is accepted by Anki Desktop 26.09.4.

**Non-Goals:**
- In-app card editing or previewing (out of scope).
- Custom rich-media fields or cloze deletion support (out of scope).
- Automatic synchronization with an Anki web account.

## Decisions

- **Package Generation Library**: Use the `genanki` Python library for generating valid `.apkg` files. It is the standard for Anki package creation, ensuring compliance with Anki import workflows.
- **Deck Name Integration**: The target deck name will be passed as part of the generation request, and the package metadata will reflect this name as the import target, following the findings of the AUTK-2 spike.
- **Data Structure**: Map the flashcard content into the `genanki` model format (Note/Card/Deck).

## Risks / Trade-offs

- [Risk] Package structure changes in newer Anki versions might affect import compatibility → Mitigation: Pin to Anki Desktop 26.09.4 validation targets.
- [Risk] Large input sizes could exhaust memory during package serialization → Mitigation: Monitor input size and use streaming if necessary (though MVP limits should keep this within reasonable bounds).
