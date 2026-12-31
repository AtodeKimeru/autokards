# Design

## Context

See proposal.md - Why.

The current test suite validates HTTP responses but does not verify that `generation_port.submit()` receives the exact submitted text. The `AcceptingGenerationPort` test double just echoes the text back without recording what it received.

## Goals / Non-Goals

**Goals:**
- Add verification that `generation_port.submit()` is called with the exact submitted text (byte-for-byte identical)
- Ensure SM-01 ("Complete text reaches generation") can be validated programmatically

**Non-Goals:**
- No production code changes required (implementation already correct)
- No changes to `GenerationPort` interface or implementation

## Decisions

### Decision 1: Record received text in AcceptingGenerationPort

Enhance the `AcceptingGenerationPort` test double to record the text it receives, making it possible to assert that `submission_port.submit()` was called with the exact submitted text.

**Alternatives:**
- **Spy pattern with mock library**: Use unittest.mock to create a spy. Rejected: adds external dependency, test already uses plain Python class
- **Separate test-only port wrapper**: Create a wrapper that records calls. Rejected: complexity, the test double can be enhanced directly

### Decision 2: Add focused test for SM-01

Add a single, focused test `test_text_reaches_generation_port_byte_for_byte` that:
1. Creates a client with a recordable `AcceptingGenerationPort`
2. Submits text through the API
3. Asserts the port received the exact text

## Risks / Trade-offs

- [Risk] Test double modification could diverge from production behavior → Mitigation: the enhanced double maintains the same interface and behavior, only adds recording
- [Trade-off] Test now has internal state → Mitigation: each test creates a fresh client fixture, so no cross-test state leakage

## Open Questions

None