# Tasks

## 1. SM-05: Structured Card Data Validation (flashcard-quality capability)

- [x] 1.1 Verify `Flashcard.__post_init__` rejects empty Front with `ValueError("Front text must be non-empty")` — run `backend/tests/unit/domain/test_flashcard.py::TestFlashcard::test_rejects_empty_front_text_when_no_characters_provided`
- [x] 1.2 Verify `Flashcard.__post_init__` rejects whitespace-only Front with `ValueError("Front text must be non-empty")` — run `backend/tests/unit/domain/test_flashcard.py::TestFlashcard::test_rejects_whitespace_only_front_text_when_no_characters_provided`
- [x] 1.3 Verify `Flashcard.__post_init__` rejects empty Back with `ValueError("Back text must be non-empty")` — run `backend/tests/unit/domain/test_flashcard.py::TestFlashcard::test_rejects_empty_back_text_when_no_characters_provided`
- [x] 1.4 Verify `Flashcard.__post_init__` rejects whitespace-only Back with `ValueError("Back text must be non-empty")` — run `backend/tests/unit/domain/test_flashcard.py::TestFlashcard::test_rejects_whitespace_only_back_text_when_no_characters_provided`
- [x] 1.5 Verify `FlashcardGenerator.generate()` produces only valid Flashcard instances (no partial/invalid cards) — run `backend/tests/unit/application/test_generate_flashcards_use_case.py` (add test verifying all generated cards have non-empty clean_front and clean_back)

## 2. SM-06: Front Validity Validation (flashcard-quality capability)

- [x] 2.1 Add test: `FlashcardGenerator.generate()` produces Fronts with exactly one question/prompt — run `backend/tests/unit/application/test_generate_flashcards_use_case.py` (new test `test_front_contains_single_retrieval_target`)
- [x] 2.2 Add test: Generated Fronts do not contain multiple independent questions — run `backend/tests/unit/application/test_generate_flashcards_use_case.py` (new test `test_front_no_multiple_independent_questions`)
- [x] 2.3 Add test: Generated Fronts do not combine distinct concepts requiring separate recall — run `backend/tests/unit/application/test_generate_flashcards_use_case.py` (new test `test_front_no_combined_concepts`)
- [x] 2.4 Verify existing integration test covers Front quality for valid text — run `backend/tests/integration/api/test_flashcards_generate.py::test_proceeds_with_202_when_text_is_valid` (inspect generated package cards)

## 3. SM-07: Back Validity and Grounding Validation (flashcard-quality capability)

- [x] 3.1 Add test: `FlashcardGenerator.generate()` produces Backs that answer their corresponding Fronts — run `backend/tests/unit/application/test_generate_flashcards_use_case.py` (new test `test_back_answers_front`)
- [x] 3.2 Add test: Every factual claim on Back is traceable to source text (stub uses source segment as Back) — run `backend/tests/unit/application/test_generate_flashcards_use_case.py` (new test `test_back_grounded_in_source_text`)
- [x] 3.3 Add test: No invented/unsupported claims appear on Back — run `backend/tests/unit/application/test_generate_flashcards_use_case.py` (new test `test_no_invented_claims_on_back`)
- [x] 3.4 Verify integration test validates Back content against source — run `backend/tests/integration/api/test_flashcards_generate.py` (add assertions checking Back content in generated package)

## 4. Cross-cutting Verification

- [x] 4.1 Run full backend test suite and verify all tests pass — run `cd backend && source .venv/bin/activate && python -m pytest tests/ -v`
- [x] 4.2 Run root test suite and verify all tests pass — run `uv run pytest tests/ -v`
- [x] 4.3 Run OpenSpec validation — run `openspec validate --all`

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.