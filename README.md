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

## Frontend setup

Requires Node.js 20 or newer. Keep the backend running in another terminal.

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. During development Vite forwards every request
to `/api/...` to the backend at http://127.0.0.1:8000 (see
`frontend/vite.config.js`).

Other commands: `npm run build` (production build into `frontend/dist`) and
`npm run lint` (code checks).

## API endpoints

| Method | Path | Returns |
|---|---|---|
| GET | `/health` | Server status |
| GET | `/api/companies` | All companies (ticker, name, sector, latest period, data status) |
| GET | `/api/companies/{ticker}` | One company with every reported figure and its source |
| GET | `/api/companies/{ticker}/metrics` | Ratios and growth calculated by Python, plus missing information |
| POST | `/api/companies/{ticker}/research` | Runs Bull, Bear and Judge (three Gemini calls, usually 30-120 s) and saves the result |
| GET | `/api/companies/{ticker}/research` | The company's saved research runs, newest first |
| GET | `/api/research/{id}` | One saved report, exactly as produced (no AI call) |

Errors always return `{"detail": "..."}`:

| Status | When |
|---|---|
| 404 | Unknown or invalid ticker, or unknown saved research id |
| 500 | A company data file is invalid (details in the server log) |
| 502 | Gemini failed or returned an unusable answer; try again |
| 503 | Gemini is not configured in `backend/.env` |

Try it with the server running:

```bash
curl http://localhost:8000/api/companies
curl http://localhost:8000/api/companies/DIAL/metrics
curl -X POST http://localhost:8000/api/companies/DIAL/research
```

Or use the "Try it out" buttons at http://localhost:8000/docs.

## Database

Research runs are saved in SQLite, in `backend/investmind.db` (created
automatically when the server starts, ignored by git). One table,
`research_runs`, stores the ticker, date, verdict, confidence and the
complete report as JSON, including the metrics exactly as the agents saw
them. To start with an empty history, stop the server and delete the file.

If Gemini is overloaded, each call times out after 60 s (2 attempts) and
the fallback model is used for the rest of that run. The server terminal
shows how long each Gemini call took.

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

## Run the full research (Bull, Bear and Judge)

Makes three real Gemini calls. The Judge weighs both cases and says which
one the data supports better, or that the evidence is insufficient. It never
gives buy/sell/hold advice. Python caps the Judge's confidence by data
quality (unverified, interim or unaudited data cannot give "high"), checks
its citations and flags any recommendation language.

```bash
cd backend
python -m scripts.run_research COMB
```

## Run tests

```bash
cd backend
pytest
```
