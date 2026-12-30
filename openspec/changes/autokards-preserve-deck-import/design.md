# Design

## Context

See proposal.md - Why for motivation.

The existing .apkg generation (FR-8, FR-10) is already implemented and archived in `openspec/changes/archive/2026-12-29-implement-apkg-generation-fr-8/`. The deck targeting by name (FR-7) is also implemented via the AUTK-2 deck-targeting spec. This work focuses on testing and validating that review history preservation works correctly during import, as well as documenting the preservation behavior.

The key insight from the AUTK-2 spike findings is that Anki's native import behavior preserves existing cards' review history when importing into an existing deck by name. This design formalizes the testing approach and ensures the preservation is verified through integration tests that simulate real-world import scenarios.

## Goals / Non-Goals

**Goals:**
- Create integration tests that verify existing review history preservation during .apkg import
- Create test fixtures representing pre-existing decks with various scheduling states
- Document validation approach for deck import preservation behavior
- Ensure control deck isolation is verified

**Non-Goals:**
- Modify the package generation code (already implemented)
- Add new API endpoints
- Implement deck-name lookup or collection access
- Handle rich media or cloze deletion
- Support mobile-only or cloud sync scenarios

## Decisions

- **Test Architecture**: Create integration tests in `backend/tests/integration/import_preservation/` that use Anki Desktop test profiles or the Anki test framework to verify actual import behavior. Tests will compare pre-import and post-import state of test decks.
- **Test Data**: Create test fixtures with decks containing cards in all scheduling states (new, learning, review, relearning) with varying review counts, intervals, and due dates
- **Verification Approach**: Tests will record deck state before import (card count, review history, scheduling state, due dates) and compare with post-import state to verify preservation

## Risks / Trade-offs

- [Risk] Anki behavior changes between versions → Mitigation: Pin to Anki Desktop 26.09.4 validation targets and document version compatibility
- [Risk] Test environment flakiness with actual Anki instances → Mitigation: Create isolated test profiles and ensure hermetic test data
- [Risk] Review history format may vary between Anki versions → Mitigation: Use Anki's native export/import verification rather than comparing raw database states

## Open Questions

- Should tests run against multiple Anki versions, or just the pinned 26.09.4?
- Are there any edge cases with note type changes that could affect review history preservation?