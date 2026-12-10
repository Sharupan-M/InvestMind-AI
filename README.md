# InvestMind AI

AI-powered research for companies listed on the Colombo Stock Exchange (CSE).
Three AI agents (a Bull Analyst, a Bear Analyst and a Judge) debate a company's
financial performance using ratios calculated in Python, then produce a
balanced, evidence-based research report.

> Educational project. Not investment advice.

**Status:** in development (backend foundation).

## Tech stack

- **Backend:** Python, FastAPI, Pydantic, Pandas, SQLAlchemy + SQLite
- **AI:** Google Gemini API
- **Frontend:** React, Vite, Tailwind CSS, Recharts (planned)
- **Testing:** Pytest

## Backend setup

Requires Python 3.14.

```bash
# from the project root
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

cd backend
cp .env.example .env      # then fill in your values
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs for the API documentation.

## Gemini setup

1. Create an API key at [Google AI Studio](https://aistudio.google.com).
2. In `backend/.env`, set `GEMINI_API_KEY`, `GEMINI_MODEL` and, optionally,
   `GEMINI_FALLBACK_MODEL` (used automatically when the main model is
   overloaded or retired).
3. Check the connection:

```bash
cd backend
python -m scripts.check_gemini
```

## Check company data

```bash
cd backend
python -m scripts.show_metrics DIAL
```

## Run the Bull and Bear analysts

Makes two real Gemini calls. Every point must cite metric ids calculated by
Python; points citing unknown or empty metrics, or quoting figures that do
not match, are rejected and shown separately.

```bash
cd backend
python -m scripts.run_agents DIAL
```

## Run tests

```bash
cd backend
pytest
```
