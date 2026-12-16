# Adaptive DSA Tutor

An MVP scaffold for Studio1 Buildathon PS-03.

## Stack
- React + Vite (JavaScript)
- FastAPI
- SQLite + SQLAlchemy
- Geniffy Python SDK (server-side only)

## Prerequisites
- Node.js 18+
- Python 3.10+
- A Geniffy API key
- An LLM API key (the AI endpoint is deliberately left as a provider adapter)

## Run the backend
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env
# Add GENIFFY_API_KEY to .env
uvicorn app.main:app --reload
```

Backend: http://localhost:8000  
API docs: http://localhost:8000/docs

## Run the frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend: http://localhost:5173

## MVP routes
- `GET /health`
- `POST /api/attempts` — save an attempt and its reasoning; currently accepts a tutor-assessed misconception for deterministic MVP testing.
- `POST /api/tutor/next` — retrieves Geniffy briefing before returning a memory-aware next-step prompt.
- `GET /api/students/{student_id}/memory` — inspect remembered context (demo view).
- `POST /api/students/{student_id}/forget` — erase the student's Geniffy space.

## Important implementation notes
1. The frontend sends a demo `student_id`; replace this with an authenticated server-side identity before production. Never trust a user-supplied ID for real student isolation.
2. Geniffy calls are isolated in `backend/app/memory.py`. The API key is never sent to the browser.
3. The scaffold does not pretend an LLM has assessed a misconception. The attempt endpoint takes an explicit `misconception` field for testing; next step is to connect an LLM assessment provider and validate its structured output.
4. `correct()` needs the exact memory ID returned by Geniffy. The mastery endpoint is not wired until we confirm the SDK's returned source/memory identifiers from a real account response.
5. SQLite stores attempts and mastery counters; Geniffy stores student learning memories.
6. Only synthetic/demo learning data should be used until consent and authentication are implemented.

## Geniffy SDK
The integration uses the documented `Geniffy()` client, `client.space(...)`, `space.briefing(...)`, `space.memories.add(...)`, and `client.forget_space(...)` entry points. Verify exact response object fields against your installed SDK version before wiring memory correction.
