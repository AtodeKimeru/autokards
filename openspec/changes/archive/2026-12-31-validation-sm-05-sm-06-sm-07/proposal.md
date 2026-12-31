# Proposal

## Why

Validate the quality of generated flashcards (FR-4) against three card-quality criteria (SM-05, SM-06, SM-07) to ensure generated output is study-ready. The current FlashcardGenerator stub implementation produces cards but does not guarantee non-empty fields, single retrieval targets on Fronts, or grounded Backs. These validation tasks confirm the implementation satisfies the quality baseline before any LLM provider integration.

## What Changes

- **New capability: flashcard-quality** — Introduces quality requirements for generated flashcards covering:
  - SM-05: Structured card data validation (non-empty Front and Back on every record)
  - SM-06: Front validity validation (exactly one identifiable retrieval target per Front)
  - SM-07: Back validity and grounding validation (Back answers Front; all factual claims trace to source text)
- **Test reinforcement** — Add focused test cases to verify each validation scenario against the FlashcardGenerator stub and the Flashcard domain model
- **No breaking changes** — Only verification and documentation; existing Flashcard model already enforces non-empty front/back

## Capabilities

### New Capabilities
- `flashcard-quality`: Quality requirements for generated flashcards — non-empty fields, single retrieval target on Front, grounded Back content

### Modified Capabilities
- (none — no existing spec-level behavior changes; existing Flashcard domain model already validates non-empty front/back but this is the first formal spec for generation quality)

## Impact

- **Code areas**: `backend/src/application/services/flashcard_generator.py` (stub implementation), `backend/src/domain/models/flashcard.py` (domain model), `backend/tests/unit/domain/test_flashcard.py`, `backend/tests/unit/application/test_generate_flashcards_use_case.py`, `backend/tests/integration/api/test_flashcards_generate.py`
- **Dependencies**: No new dependencies; uses existing genanki, pytest
- **APIs**: No API contract changes; validation is internal to generation workflow