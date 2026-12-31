# flashcard-quality Specification

## Purpose

Defines quality requirements for generated flashcards to ensure every card is study-ready: each record has non-empty Front and Back fields, every Front presents exactly one identifiable retrieval target, and every Back answers its Front with all factual claims grounded in the source text.

## Requirements

### Requirement: Every generated flashcard has non-empty Front and Back
The system SHALL ensure that every flashcard produced by the generation workflow contains a non-empty Front field and a non-empty Back field. A card with an empty or whitespace-only Front or Back is a generation failure.

#### Scenario: Generated flashcards pass non-empty field validation
- **WHEN** the system generates flashcards from valid study text
- **THEN** every flashcard in the result has a Front field containing at least one non-whitespace character
- **AND** every flashcard in the result has a Back field containing at least one non-whitespace character
- **AND** no partially populated cards are included in the output

### Requirement: Every Front presents exactly one identifiable retrieval target
The system SHALL ensure that each flashcard's Front content represents exactly one question, prompt, or retrieval target. A Front containing multiple independent questions, combined concepts requiring separate recall, or ambiguous compound prompts is a generation failure.

#### Scenario: Front contains exactly one retrieval target
- **WHEN** the system generates flashcards from valid study text
- **THEN** each Front can be clearly mapped to a single question or prompt
- **AND** no Front contains multiple independent questions separated by conjunctions or punctuation
- **AND** no Front combines distinct concepts that would require separate recall acts

### Requirement: Every Back answers its Front and grounds factual claims in source text
The system SHALL ensure that each flashcard's Back content directly answers the corresponding Front prompt, and every factual claim made on the Back is supported by the submitted source text. A Back that does not answer the Front or contains unsupported/invented information is a generation failure.

#### Scenario: Back answers the Front prompt
- **WHEN** the system generates flashcards from valid study text
- **THEN** for each card, the Back content provides a direct answer or explanation to the Front question/prompt
- **AND** the Back does not introduce a different topic or fail to address the Front

#### Scenario: Factual claims on Back are traceable to source text
- **WHEN** the system generates flashcards from valid study text
- **THEN** every factual assertion on the Back can be traced to a corresponding statement in the submitted source text
- **AND** no invented, hallucinated, or unsupported factual claims appear on any Back
