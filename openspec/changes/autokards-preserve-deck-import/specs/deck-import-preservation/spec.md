# Spec Delta

## Purpose

Ensures existing deck cards and their complete review history are preserved when importing generated .apkg packages into target Anki decks, validating that pre-existing scheduling state remains intact while new cards enter as new.

## IMPLEMENTED Capability: Deck Import Preservation (FR-9)

### Core Implementation

The `AnkiPackageGenerator` service generates valid Anki `.apkg` packages with:

1. **Deterministic Deck IDs**: Deck IDs are generated using MD5 hash of the deck name, ensuring the same deck name always maps to the same deck ID across Python sessions. This enables Anki's native import behavior to correctly merge packages into existing decks by matching deck IDs.

2. **Valid Package Structure**: Generated packages conform to Anki's required structure:
   - Valid ZIP container
   - `collection.anki2` SQLite database file
   - `media` directory (for media files)
   - Cards stored as notes in the target deck

3. **New Cards as New**: Cards generated in a package enter Anki as new cards with no inherited review history or scheduling intervals, regardless of whether the target deck already existed.

## ADDED Requirements

### Requirement: Pre-existing cards remain present after import
The system SHALL ensure that all cards existing in the target deck before import remain present after importing a generated .apkg package.

#### Scenario: Existing cards not deleted on import
- **GIVEN** an Anki deck with pre-existing cards and review history
- **WHEN** a generated .apkg package is imported into that deck
- **THEN** all pre-existing cards remain present in the target deck

### Requirement: Review history entries remain unchanged
The system SHALL preserve all historical review-history entries for pre-existing cards unchanged during import.

#### Scenario: Review history entries preserved
- **GIVEN** pre-existing cards with recorded review history
- **WHEN** a generated package is imported into the target deck
- **THEN** review-history entries remain unchanged

### Requirement: Due dates and scheduling state preserved
The system SHALL preserve due dates, intervals, review counts, lapse counts, and scheduling state (new, learning, review, relearning) for all pre-existing cards.

#### Scenario: Due dates preserved
- **GIVEN** pre-existing cards with non-default due dates
- **WHEN** a generated package is imported into the target deck
- **THEN** due dates remain unchanged

#### Scenario: Intervals preserved
- **GIVEN** pre-existing cards with established intervals
- **WHEN** a generated package is imported into the target deck
- **THEN** intervals remain unchanged

#### Scenario: Review and lapse counts preserved
- **GIVEN** pre-existing cards with recorded review and lapse counts
- **WHEN** a generated package is imported into the target deck
- **THEN** review counts and lapse counts remain unchanged

#### Scenario: Scheduling state preserved
- **GIVEN** pre-existing cards in various scheduling states (new, learning, review, relearning)
- **WHEN** a generated package is imported into the target deck
- **THEN** scheduling state remains unchanged

### Requirement: New cards enter as new without inherited history
The system SHALL ensure that generated cards imported via .apkg enter Anki as new cards with no inherited review history or scheduling intervals.

#### Scenario: New cards have no review history
- **GIVEN** generated cards in a package
- **WHEN** the package is imported into Anki
- **THEN** they enter as new cards
- **AND** have no inherited review history or scheduling intervals

### Requirement: Target deck isolation maintained
The system SHALL ensure that importing a generated package into a target deck does not affect any unrelated control deck.

#### Scenario: Control deck unchanged
- **GIVEN** an unrelated control deck with existing cards
- **WHEN** a generated package is imported into the target deck
- **THEN** the control deck and its cards remain unchanged
- **AND** no generated cards are placed in the control deck
