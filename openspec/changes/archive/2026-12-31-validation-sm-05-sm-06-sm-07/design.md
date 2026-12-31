# Design

## Context

See proposal.md - Why. This change validates three card-quality requirements (SM-05, SM-06, SM-07) against the existing flashcard generation implementation (FR-4). The core components already exist:

- **Flashcard domain model** (`backend/src/domain/models/flashcard.py`) — Immutable value object with `front` and `back` fields; validates non-empty on construction
- **FlashcardGenerator** (`backend/src/application/services/flashcard_generator.py`) — Stub implementation that splits text by punctuation and creates Q&A pairs
- **GenerateFlashcardsUseCase** (`backend/src/application/services/generate_flashcards_use_case.py`) — Orchestrates validation and generation, stores packages
- **Integration tests** (`backend/tests/integration/api/test_flashcards_generate.py`) — End-to-end API tests

No new components are introduced. This design documents how the existing pieces satisfy the quality validation tasks and where test coverage may need reinforcement.

## Goals / Non-Goals

**Goals:**
- Confirm SM-05: Every generated flashcard has non-empty Front and Back fields (already enforced by Flashcard model `__post_init__`)
- Confirm SM-06: Every Front presents exactly one identifiable retrieval target (stub generator may need improvement; validate via test)
- Confirm SM-07: Every Back answers its Front and all factual claims trace to source text (stub generator uses source text as Back; validate via test)

**Non-Goals:**
- Replacing the stub FlashcardGenerator with an LLM-based implementation (that is FR-4 proper)
- Changing the Flashcard domain model (already validates non-empty front/back)
- Adding new validation logic in the domain layer (Flashcard already raises ValueError on empty)
- Modifying the API contract or response formats

## Decisions

### Decision: No code changes needed for SM-05 (non-empty fields)
**Rationale**: The `Flashcard.__post_init__` method already raises `ValueError("Front text must be non-empty")` and `ValueError("Back text must be non-empty")` for empty or whitespace-only inputs. The generator cannot produce invalid Flashcard instances — it would fail at construction.

**Alternatives considered**: Adding a pre-validation step in the generator — rejected because the domain model is the single source of truth; duplicate validation would be redundant.

### Decision: Test-based verification for SM-06 (single retrieval target)
**Rationale**: The stub `FlashcardGenerator._make_question()` creates questions like `"What is the key point about: {answer[:50]}?"` which by construction yields exactly one retrieval target per card. The validation approach is to add test cases that verify this property holds for the generated output.

**Alternatives considered**: Adding a formal "single target" validator in the domain model — rejected because "exactly one retrieval target" is a semantic quality judgment not reducible to a syntactic check; better enforced by generator design and verified by test.

### Decision: Test-based verification for SM-07 (Back answers Front, grounded in source)
**Rationale**: The stub generator uses the source text segment directly as the Back (`answer = parts[i]`) and derives the Front from it. This means every Back is literally a substring of the source text (grounded by construction), and the Front is derived from that same substring (answers it by construction). The validation approach is to add test cases that verify this traceability.

**Alternatives considered**: Adding a semantic "answers" checker — rejected because for the stub implementation, the property holds by construction; a checker would duplicate the generator logic. For the future LLM-based generator, this will need a different validation strategy (e.g., LLM-as-judge or embedding similarity), but that is out of scope for this MVP validation change.

### Decision: No new test fixtures needed
**Rationale**: Existing integration tests use simple text inputs like "Python is a programming language" and "What is OpenSource?". These are sufficient for validating the stub generator's output properties. No complex test fixtures are needed.

## Risks / Trade-offs

| Risk | Mitigation |
|------|------------|
| Stub generator's simplistic splitting may produce cards with compound Fronts in edge cases | Add focused test cases covering edge cases (multiple sentences, no punctuation, etc.) |
| "Exactly one retrieval target" is subjective and hard to automate | Test cases use clear pass/fail examples; manual review supplements automated tests |
| Future LLM generator will need different validation strategy | Document this limitation; this change only validates the stub |

## Migration Plan

No migration needed — this is validation of existing behavior. If any gaps are found during test reinforcement, fixes will be applied as part of this change's implementation tasks.

## Open Questions

None — the implementation is complete; only test verification and documentation remain.