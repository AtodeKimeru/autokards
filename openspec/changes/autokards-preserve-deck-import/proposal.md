# Proposal

## Why

When users import generated .apkg packages into Anki, existing cards in the target deck must retain their original review history, scheduling state, and due dates. Currently, the import process only handles deck targeting by name but does not explicitly account for or validate review history preservation, which is critical for users maintaining long-term spaced repetition schedules. This work is blocked by FR-8 (apkg generation) and FR-7 (deck targeting by name), both of which are now implemented.

## What Changes

- Create a new capability to manage deck import preservation
- Implement review history integrity validation and preservation
- Add test cases for verifying existing card preservation during import
- Document the preservation behavior in the specification

## Capabilities

### New Capabilities
- `deck-import-preservation`: Defines and validates that existing deck cards and their review history are preserved when importing generated .apkg packages into target Anki decks

### Modified Capabilities
None

## Impact

- New spec file: `openspec/specs/deck-import-preservation/spec.md`
- New code for test deck setup and verification
- Integration with existing `.apkg` generation flow
- No changes to user-facing API or endpoints