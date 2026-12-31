# Proposal

## Why

AUTK-3 (Epic 1: Raw Text Ingestion) covers FR-1 (raw text input submission with no arbitrary product-defined length limit) and FR-3 (empty input handling — reject empty/whitespace-only text, stop the generation flow, and never produce or offer a `.apkg` download for invalid input). Both child stories AUTK-6 (FR-1) and AUTK-7 (FR-3) are already in "Listo" status, and the corresponding behavior is already implemented and tested. This change records that AUTK-3's requirements are fully covered, with no spec-level behavior change required, so the epic can be verified and closed out.

## What Changes

- Confirm existing capability `text-input` covers FR-1 (complete text reaches generation, no product-defined length limit, explicit failure on infrastructure/provider limits, no unlimited-capacity claims, non-empty input guard).
- Confirm existing capability `input-validation` covers FR-3 (reject empty text, reject whitespace-only text, accept valid text, no `.apkg` produced/offered for invalid input).
- Confirm implementation is complete: `StudyText` domain value object, `GenerateFlashcardsRequest` Pydantic schema, `GenerateFlashcardsUseCase` entry-point validation, `POST /api/v1/flashcards/generate` route, and unit/integration tests.
- No new code, no modified code, no new specs, no modified specs.
- Opt out of specs (`skip_specs: true`) because no spec-level behavior changes — behavior is already implemented and covered by existing specs.

## Capabilities

### New Capabilities

None. The existing `text-input` and `input-validation` capabilities already cover FR-1 and FR-3 respectively; no new capability is introduced.

### Modified Capabilities

None. No spec-level requirement changes; implementation already matches existing specs.

## Impact

- No code changes required; behavior already implemented in `backend/src/` (domain, application, presentation layers).
- No new specs required under `openspec/specs/`.
- No new dependencies; uses the existing backend stack (Python 3.11+, FastAPI, Pydantic v2, pytest).
- Epic AUTK-3 can be transitioned to Done once this change is verified and archived.
