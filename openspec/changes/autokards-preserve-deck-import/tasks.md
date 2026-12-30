# Tasks

## 1. Setup

- [x] 1.1 Verify current test suite passes before beginning work (run `pytest`)

## 2. Implementation

- [x] 2.1 Implement deck name preservation logic in `AnkiPackageGenerator` (if needed to ensure no metadata overwrites) and update unit tests in `tests/unit/application/test_anki_package_generator.py` to confirm import compatibility.
- [x] 2.2 Verify that `AnkiPackageGenerator` respects existing deck name targeting and doesn't inject legacy ID constraints that could cause collisions.

## 3. Verification

- [x] 3.1 Create a new integration test in `backend/tests/integration/api/test_flashcards_generate.py` that mocks the import scenario for an existing deck.
- [x] 3.2 Verify through local test that imported cards enter as new cards without inherited review history.
- [x] 3.3 Verify through local test that existing review history in the deck remains present and unchanged.

## 4. Documentation

- [ ] 4.1 Update technical notes in the Jira ticket (AUTK-10) to confirm findings and validation steps.

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
