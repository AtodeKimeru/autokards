# Tasks

## 1. Test Implementation

- [x] 1.1 Enhance AcceptingGenerationPort to record received text and verify test passes with test_valid_text_returns_202_with_submission_id
- [x] 1.2 Add SM-01 specific test that verifies generation_port.submit() receives exact text: test_sm01_text_reaches_generation_port_byte_for_byte

## 2. Verification

- [x] 2.1 Run full test suite and confirm all tests pass (pytest tests/api/test_submissions.py tests/input/test_policy.py)
- [x] 2.2 Verify no existing tests broke with the enhanced test double

## 3. Integration

- [x] 3.1 Update Jira ticket AUTK-12 to "En curso" status
- [x] 3.2 Create PR with changes
- [x] 3.3 Add PR link to AUTK-12 and move to "En revisión" status