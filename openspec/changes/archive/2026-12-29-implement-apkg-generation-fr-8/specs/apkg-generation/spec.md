# Spec Delta

## Purpose

Enables the generation of standard Anki package files (.apkg) containing flashcard data, allowing for seamless import into Anki Desktop.

## ADDED Requirements

### Requirement: Generate valid Anki deck package
The system SHALL generate a valid Anki deck package (`.apkg`) from generated flashcard data structures.

#### Scenario: Valid package generated from flashcards
- **WHEN** flashcard data is processed
- **THEN** the system generates a valid `.apkg` file
- **THEN** the package structure complies with Anki 26.09.4 standards

### Requirement: Bind generated cards to target deck by name
The system SHALL bind imported cards to the user-specified Anki deck name (including `::` subdeck hierarchy) within the generated `.apkg`.

#### Scenario: Cards bound to specified deck name
- **WHEN** a target deck name is provided (e.g., `Spanish::Verbs`)
- **THEN** the generated `.apkg` targets that deck name
- **THEN** Anki's importer routes cards to that deck

### Requirement: Contain standard Front/Back content
The system SHALL ensure the generated package contains the generated Front/Back notes using basic front/back card layout.

#### Scenario: Package contains notes in basic layout
- **WHEN** a package is generated
- **THEN** notes are formatted with Front as question side and Back as answer side
- **THEN** the package contains no unintended rich-media or card types
