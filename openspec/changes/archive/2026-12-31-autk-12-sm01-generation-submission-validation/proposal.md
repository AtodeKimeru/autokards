# Proposal

## Why

The `text-input` specification (requirement "Complete text reaches generation") requires verification that raw text submissions reach the generation flow byte-for-byte identical to what was submitted. The current test suite validates HTTP responses but does not verify that `generation_port.submit()` receives the exact submitted text.

## What Changes

- Add a test that verifies `generation_port.submit()` is called with the exact submitted text
- Enhance the `AcceptingGenerationPort` test double to record received text for verification
- No production code changes required (the implementation already forwards the text correctly)

## Capabilities

### New Capabilities
- None (this is a test/validation improvement, not a new capability)

### Modified Capabilities
None (the SM-01 requirement already exists in `text-input` spec; we're just adding verification)

## Impact

- **Tests**: New test in `tests/api/test_submissions.py`
- **No production code changes**: The implementation in `src/autokards/input/policy.py` and `src/autokards/api/app.py` already correctly forwards text to `generation_port.submit()`