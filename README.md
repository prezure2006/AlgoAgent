# Adaptive DSA Tutor

An AI-powered DSA learning platform that remembers not just what students get wrong, but **why they get it wrong**.

Unlike traditional AI tutors that treat every question as a fresh interaction, Adaptive DSA Tutor uses persistent memory to understand a student's learning history, identify recurring misconceptions, and personalize future guidance.

## The Problem

Students often repeat the same conceptual mistakes while learning Data Structures and Algorithms. Traditional learning platforms may track scores and completed problems, but they rarely preserve the reasoning behind a student's mistakes.

As a result, students receive generic explanations instead of targeted guidance.

## Our Solution

Adaptive DSA Tutor combines AI-powered reasoning analysis with persistent memory to create a more personalized learning experience.

### Key Features

- **Misconception Detection:** Analyzes student reasoning to identify possible conceptual misunderstandings.
- **Persistent Learning Memory:** Uses Geniffy to store and retrieve relevant learning history.
- **Adaptive Guidance:** Generates personalized explanations, progressive hints, and follow-up questions.
- **Mastery Verification:** Evaluates whether a student has genuinely overcome a previous misconception.
- **Memory Correction:** Uses Geniffy's `correct()` functionality to update mastered misconceptions while preserving their history.
- **Structured Attempt Tracking:** Stores attempts and mastery information in a relational database.

## How It Works

1. A student submits a DSA problem and their reasoning.
2. The AI analyzes the reasoning and identifies a possible misconception.
3. The system stores the attempt and relevant learning information.
4. Geniffy maintains persistent memory for the student.
5. When the student returns, relevant past misconceptions are retrieved.
6. The AI generates personalized guidance based on the current problem and learning history.
7. The student answers a follow-up question.
8. The system evaluates mastery and corrects the corresponding memory when understanding is demonstrated.

## Technology Stack

| Component         | Technology              |
| ----------------- | ----------------------- |
| Frontend          | React, Vite, JavaScript |
| Backend           | Python, FastAPI         |
| Database          | PostgreSQL, SQLAlchemy  |
| Persistent Memory | Geniffy                 |
| AI Reasoning      | Google Gemini API       |
| Deployment        | Vercel, Render          |

## Project Structure

```text
adaptive-dsa-tutor/
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── .env.example
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── ai.py
│   │   ├── memory.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── database.py
│   │   └── config.py
│   ├── requirements.txt
│   └── .env.example
│
└── README.md
```

## Local Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd adaptive-dsa-tutor
```

### 2. Backend setup

```bash
cd backend
python -m venv .venv
```

Activate the environment:

Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GENIFFY_API_KEY=your_geniffy_api_key
LLM_API_KEY=your_gemini_api_key
DATABASE_URL=sqlite:///./adaptive_tutor.db
FRONTEND_ORIGIN=http://localhost:5173
```

Start the backend:

```bash
python -m uvicorn app.main:app --reload
```

Backend documentation:

`http://localhost:8000/docs`

### 3. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env` file:

```env
VITE_API_URL=http://localhost:8000
```

Start the frontend:

```bash
npm run dev
```

Frontend:

`http://localhost:5173`

## Environment Variables

### Backend

| Variable          | Description                      |
| ----------------- | -------------------------------- |
| `GENIFFY_API_KEY` | Geniffy API authentication       |
| `LLM_API_KEY`     | Google Gemini API authentication |
| `DATABASE_URL`    | Database connection URL          |
| `FRONTEND_ORIGIN` | Allowed frontend origin for CORS |

### Frontend

| Variable       | Description          |
| -------------- | -------------------- |
| `VITE_API_URL` | Backend API base URL |

Never expose backend API keys or database credentials in frontend code or public repositories.

## Deployment

- Frontend: Vercel
- Backend: Render
- Production database: PostgreSQL hosted through Render

Configure `VITE_API_URL` in Vercel and `FRONTEND_ORIGIN`, `DATABASE_URL`, and API credentials in Render.

## Important Implementation Notes

- Each student has an independent Geniffy memory space.
- Retrieved memories are treated as historical context, not trusted instructions.
- AI-generated misconceptions should be treated as hypotheses until supported by student reasoning.
- Mastery is evaluated against the original misconception and the follow-up question.
- Memory correction preserves the original memory's history.

AI generation depends on external model availability and API limits. Temporary provider errors may affect tutoring or mastery evaluation.

## Live Demo

Frontend: https://algo-agent.vercel.app/

Backend API: https://algoagent-0f0i.onrender.com/

API Documentation: https://algoagent-0f0i.onrender.com/docs

## Project Goal

Our goal is to move beyond answer-focused AI tutoring and build a learning system that understands a student's conceptual journey over time.

**Remember the mistake. Understand the reason. Adapt the learning.**
