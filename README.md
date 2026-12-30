# autokards

Create custom flashcards for Anki from any text — paste text, get a valid `.apkg` file, import and study.

## Quick Start

```bash
# Install
cd backend && uv sync

# Run server
uv run uvicorn src.main:app --reload --port 8000

# Generate flashcards
curl -X POST http://localhost:8000/api/v1/flashcards/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "Your study text here", "deck_name": "MyDeck::Subdeck"}'

# Poll status
curl http://localhost:8000/api/v1/flashcards/generate/{task_id}/status

# Download .apkg when ready
curl -O -J http://localhost:8000/api/v1/flashcards/generate/{task_id}/download
```

## What It Does

| Input | Output |
|-------|--------|
| Raw text + optional deck name | Valid Anki `.apkg` package |

- **Deck binding by name** — Uses `::` subdeck hierarchy (e.g., `Spanish::Verbs`)
- **Preserves review history** — Existing cards in target deck keep their scheduling
- **New cards enter as new** — No inherited history or intervals
- **Export-only** — Download `.apkg`, import manually in Anki Desktop

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/flashcards/generate` | Submit text for generation |
| `GET` | `/api/v1/flashcards/generate/{id}/status` | Check status |
| `GET` | `/api/v1/flashcards/generate/{id}/download` | Download `.apkg` |

## Development

```bash
cd backend
uv run pytest          # Run tests
uv run ruff check .    # Lint
uv run mypy src        # Type check
```

## Tech Stack

FastAPI • genanki • Pydantic • Uvicorn • pytest • Ruff • uv

;