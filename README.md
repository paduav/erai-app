# erAI 

erAI is a full-stack Japanese learning app built around flashcards, spaced repetition, and long-term retention. It combines:

- FastAPI + SQLite for authentication, flashcard storage, deck management, study tracking, and spaced repetition
- React + Vite for a clean, mobile-friendly study interface
- OpenAI-powered flashcard generation from pasted notes, text files, or PDFs

## What is included

- Bidirectional flashcard study: `JP -> EN` and `EN -> JP`
- Anki-inspired review buttons: `Again`, `Hard`, `Good`, `Easy`
- Per-card SRS tracking:
  - ease factor
  - interval
  - next review date
- Dashboard with:
  - Beginner to Advanced learning paths
  - JLPT paths (`N5` to `N1`)
  - due counts, learned counts, accuracy, and daily streak
- Custom decks and flashcards
- Tagging support for custom cards
- Keyboard shortcuts in study mode:
  - `Space` to flip
  - `1-4` for `Again` through `Easy`
- AI generation flow with review/edit before saving
- Browser-based Japanese pronunciation playback with the Web Speech API

## Project structure

```text
backend/
  app/
    api/
    core/
    services/
    main.py
frontend/
  src/
    api/
    components/
    contexts/
    pages/
    styles/
README.md
```

## Backend setup

1. Create and activate a virtual environment:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Create your environment file:

```powershell
Copy-Item .env.example .env
```

4. Optional: add your OpenAI key to `backend/.env`:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

5. Start the API:

```powershell
python -m uvicorn app.main:app --reload
```

The API runs on [http://localhost:8000](http://localhost:8000).

## Frontend setup

1. Install dependencies:

```powershell
cd frontend
npm install
```

2. Create your frontend environment file:

```powershell
Copy-Item .env.example .env
```

3. Start the frontend:

```powershell
npm run dev
```

The frontend runs on [http://localhost:5173](http://localhost:5173).

## Notes on AI generation

- AI generation is enabled only when `OPENAI_API_KEY` is set on the backend.
- Uploaded PDFs are parsed server-side before being sent to the model.
- Generated cards are returned as drafts so the user can edit them before saving.
- The backend uses the OpenAI Python SDK Responses API with structured parsing. Official docs: [OpenAI Responses API](https://platform.openai.com/docs/api-reference/responses) and [Structured outputs](https://platform.openai.com/docs/guides/structured-outputs).

## Extending the app

The codebase is organized so these areas can evolve independently:

- `backend/app/services/srs.py` for review scheduling logic
- `backend/app/services/ai_flashcards.py` for model/provider changes
- `backend/app/api/` for adding study analytics, reminders, or notifications
- `frontend/src/pages/` and `frontend/src/components/` for new study modes or richer dashboards

## Current implementation notes

- Prebuilt decks are seeded automatically on first backend startup.
- The default database is SQLite for easy local development.
- Reminder notifications are not yet implemented, but the study data model is ready for that next step.
