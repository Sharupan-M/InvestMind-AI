# InvestMind AI

AI-powered research for companies listed on the Colombo Stock Exchange (CSE).
Four AI agents (a News Researcher, a Bull Analyst, a Bear Analyst and a Judge)
gather recent news and debate a company's financial performance using ratios
calculated in Python, then produce a balanced, evidence-based research report.

> Educational project. Not investment advice.

**Status:** version 1.1: company data, charts, AI analysis with recent
news, saved history, and light and dark themes all work end to end. See the [demo script](docs/DEMO.md) for a
5-minute walkthrough.

## What it does

- **Company pages:** the figures copied from each company's reports, ratios
  and growth **calculated in Python** (never by the AI), charts that compare
  only periods of the same length, and the source document for every number.
- **Data limitations shown up front:** draft or unverified data, unaudited or
  part-year periods, and missing figures are listed before any analysis.
- **AI analysis:** a Bull Analyst and a Bear Analyst each build a case, and
  every point must cite the calculated figures it relies on. Python checks
  each citation and rejects points with unknown figures or numbers that don't
  match. A Judge then weighs both cases.
- **Recent news, with sources:** before the analysts start, a News Researcher
  asks Gemini to search Google for recent company and market news. Python keeps
  only news backed by a web page Google returned, the analysts may cite it
  (`news:2`), and every news item links to its source. News is labelled as
  media reporting, never as audited data.
- **Verdict, then a labelled outlook:** the Judge says which case the data
  supports better (or that the evidence is insufficient), then gives a
  **Buy / Hold / Sell outlook**: an AI prediction from the saved figures and
  the day's web search, always shown with its reasoning, checks to make and a
  not-investment-advice disclaimer. The app caps the Judge's confidence when
  the data is draft, unaudited or part-year, and flags buy/sell language
  anywhere outside the outlook.
- **Market today and market news:** the home page shows the latest ASPI and
  S&P SL20 levels and the latest CSE news, found with Google Search (at most
  every 6 hours, plus a Refresh button), each with a source link. The index
  chart gains one real point per trading day the app finds; nothing is
  filled in.
- **Saved history:** every run is stored in SQLite, with the news it used,
  and can be reopened or shared by link.
- **Professional interface:** company search (press `/`), a News page, light
  and dark themes, and live progress while the agents work.

## Screenshots

**AI research in point form:** the Judge's takeaways, key findings and both
cases as short bullets; click any point to see its detail and the figures
behind it.

![AI research for Hayleys: verdict, takeaways, key findings, Bull and Bear points](docs/screenshots/analysis.png)

| Live agents | On a phone |
|---|---|
| ![Agent timeline while an analysis runs](docs/screenshots/live-agents.png) | ![AI research on a 390 px wide screen](docs/screenshots/mobile-analysis.png) |

| Companies | Company page |
|---|---|
| ![Company list with the latest AI verdicts](docs/screenshots/companies.png) | ![Company page with key figures, data notes and charts](docs/screenshots/company.png) |

**A bank:** COMB is analysed with bank ratios (loan and deposit growth,
capital ratio, cost to income) instead of the ones used for other companies.

![AI analysis of Commercial Bank of Ceylon with bank-specific evidence](docs/screenshots/analysis-bank.png)

## Tech stack

- **Backend:** Python, FastAPI, Pydantic, Pandas, SQLAlchemy + SQLite
- **AI:** Google Gemini API
- **Frontend:** React, Vite, Tailwind CSS, React Router, Recharts
- **Testing:** Pytest (backend), oxlint (frontend)

## How it works

```mermaid
flowchart LR
    PDF["Company reports<br/>(PDF)"] -- "copied by hand,<br/>with page refs" --> JSON["datasets/companies/<br/>TICKER.json"]
    JSON --> CALC["Python<br/>ratios & growth"]
    WEB["Google Search"] --> NEWS["News Researcher<br/>(Gemini)"]
    NEWS -- "only items with<br/>a source" --> BULL
    NEWS --> BEAR
    CALC --> BULL["Bull Analyst<br/>(Gemini)"]
    CALC --> BEAR["Bear Analyst<br/>(Gemini)"]
    BULL --> CHECK{"Citation check<br/>(Python)"}
    BEAR --> CHECK
    CHECK -- "accepted points" --> JUDGE["Judge<br/>(Gemini)"]
    JUDGE --> RULES{"Judge rules<br/>(Python)"}
    RULES --> DB[("SQLite<br/>saved runs")]
    DB --> UI["React app"]
    CALC --> UI
```

1. **Data:** figures are copied by hand from each company's published
   reports into one JSON file per company, with the document, page and any
   notes on how a figure was read. Pydantic validates every file.
2. **Metrics:** Python (Pandas) calculates ratios and growth. Every result
   has an id such as `net_profit_margin@9M Sep 2026` and a status:
   reported, calculated, missing data or not meaningful.
3. **News:** the News Researcher asks Gemini, with Google Search switched
   on, for recent company and market news, one line per item. Python keeps a
   line only if Google returned a source page supporting it. If the search
   fails (quota, outage), the analysis continues with the figures only.
4. **Bull and Bear:** each analyst gets the same metrics and news and writes
   each point as a short headline plus detail, citing metric ids and news
   ids. Python rejects points with unknown ids, missing values or numbers
   that match neither a cited value nor a number in the cited news.
5. **Judge:** weighs the accepted points only and gives three to five short
   takeaways. Python then caps its confidence according to data quality and
   flags recommendation language.
6. **Live progress:** the website starts the analysis as a background job and
   shows each step (Python, News, Bull, Bear, Judge) as it happens.
7. **Saved runs:** the whole report, including its news, is stored as JSON in
   SQLite, so a run can be reopened exactly as it was produced.

### Project structure

```
backend/
  app/
    routes/      API endpoints (thin: call a service, return the result)
    services/    company data, metric calculations, saved runs, source check
    agents/      News Researcher, Bull, Bear, Judge; citation check; Judge rules; Gemini client
    workflows/   run_research(): News -> Bull -> Bear -> Judge
    schemas/     Pydantic models for every input and output
    models/      SQLAlchemy table (research_runs)
  datasets/companies/   one JSON file per company
  scripts/       command-line tools (check data, run agents, check sources)
  tests/         pytest, no real Gemini calls
frontend/src/
  pages/         Companies, Company, AI analysis, News, About
  components/    charts, tables, report cards, news, search, theme button
  theme.js       light / dark theme
  api/           fetch wrapper and the useApi hook
```

## Design decisions

- **Python calculates, the AI interprets.** Language models make arithmetic
  mistakes and can invent figures. Every number comes from Python, and every
  number the AI writes is checked against the values it cites.
- **Reject, don't repair.** A point that fails the citation check is shown
  as rejected, with the reasons, instead of being silently fixed or hidden.
- **The outlook is kept in one place.** Buy / Hold / Sell appears only in the
  Judge's outlook, with a disclaimer; the verdict, findings and analysts stay
  free of it (Python flags it elsewhere). The prompt asks for "hold" when the
  data is thin or unaudited. When there is nothing to judge, Python returns
  "insufficient evidence" and no outlook, without calling Gemini.
- **Market data from the web is labelled.** Share prices, P/E ratios and
  index levels come from Google Search with a source, never from Python's
  calculations, and are marked "Market data".
- **Drawn illustrations, no copied photos.** News cards show the publisher's
  logo and a drawn topic illustration; article photos would need scraping
  and are usually copyrighted.
- **Confidence follows data quality.** Draft, unaudited or part-year data
  can never give "high" confidence, whatever the model says.
- **Like with like.** Growth and charts only compare periods of the same
  length (9 months with 9 months), never a half-year with a full year.
- **Manual data, cited.** No scraping: every period names its source
  document and page, and missing figures stay `null` rather than estimated.
- **News only with a source, and labelled.** News comes from Gemini's Google
  Search grounding, not from scraping. A news line without a returned source
  page is dropped. News points are marked "News", link to their sources, and
  never affect the confidence cap.
- **Dark theme by swapping colours, not classes.** The dark theme redefines
  the colour variables (white, the slate scale, ink, accents) under one
  `.dark` class, so every component follows without a second set of styles.
  Chart colours were validated separately for each theme.
- **Simple on purpose.** One FastAPI app, one SQLite file, agents run one
  after another. There is no queue, no authentication and no microservices,
  which suits a single-user research tool.
- **Bull and Bear in blue and orange**, not green and red, so the colours
  don't suggest "good" and "bad" or "buy" and "sell".

## Limitations

- Five companies with three or four periods each, mostly unaudited interim
  results. The data is marked `verified` after checking it against the
  reports, but it was copied by hand and may still contain errors.
- The outlook is a prediction from interim, often unaudited figures and a
  web search; it is not investment advice and can be wrong.
- Market data and news depend on what Google Search finds and on Gemini quota.
  When the quota is used up, the app says so and keeps the last saved data.
- An analysis makes four Gemini calls and takes 2-5 minutes; when Google's
  models are overloaded it can fail, and the app asks you to try again.
- The citation check compares numbers, not meaning: it catches invented
  figures, not a misleading interpretation of real ones. It also accepts a
  number regardless of sign ("fell 3%" for a value of -3).
- News summaries are written by the AI. Python checks that each item has a
  source page, not that the sentence matches the article exactly: open the
  link to check. Google Search grounding needs Gemini quota; without it, the
  analysis runs on the figures only and the report says so.
- The source checker needs macOS (it reads PDFs with the built-in PDFKit).

## Backend setup

Requires Python 3.14. Check first with `python3 --version`: macOS's built-in
`python3` is older (3.9), so install 3.14 from python.org, Homebrew or
Anaconda if needed, and use that one to create the virtual environment.

```bash
# from the project root
python3 -m venv .venv     # or: python3.14 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

cd backend
cp .env.example .env      # then fill in your values (see Gemini setup)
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
| POST | `/api/companies/{ticker}/research/jobs` | Starts an analysis in the background and returns a job at once (202); used by the website |
| GET | `/api/research/jobs/{job_id}` | Live progress of a job: each step (Python, News, Bull, Bear, Judge, save) with its status and result |
| GET | `/api/companies/{ticker}/research/job` | The job running for this company right now, or `null` |
| POST | `/api/companies/{ticker}/research` | Runs News, Bull, Bear and Judge in one request (four Gemini calls, 2-5 minutes) and saves the result |
| GET | `/api/companies/{ticker}/research` | The company's saved research runs, newest first |
| GET | `/api/research/{id}` | One saved report, exactly as produced (no AI call) |
| GET | `/api/companies/{ticker}/news` | The news found by the company's latest analysis, or `null` (no new search) |
| GET | `/api/news` | Each company's news from its latest analysis (no new search) |
| GET | `/api/market` | Latest index levels, market news and index history; starts a background search if the data is over 6 hours old |
| POST | `/api/market/refresh` | Searches for the latest market data now (202) |

Errors always return `{"detail": "..."}`:

| Status | When |
|---|---|
| 404 | Unknown or invalid ticker, unknown saved research id, or unknown job (jobs are kept in memory and forgotten when the server restarts) |
| 500 | A company data file is invalid (details in the server log) |
| 502 | Gemini failed or returned an unusable answer; try again |
| 503 | Gemini is not configured in `backend/.env` |

Try it with the server running:

```bash
curl http://localhost:8000/api/companies
curl http://localhost:8000/api/companies/DIAL/metrics
curl -X POST http://localhost:8000/api/companies/DIAL/research/jobs   # then GET /api/research/jobs/<id>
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

### Check figures against the source PDFs

Every period's `source` names its PDF file and pages. This script reads each
PDF and looks for every figure in it (macOS only: it uses the built-in PDFKit
through `scripts/pdf_text.swift`, so nothing extra to install). The PDFs are
not stored in the project.

```bash
cd backend
python -m scripts.check_sources                     # all companies
python -m scripts.check_sources COMB --reports-dir ~/Downloads/cse-reports
```

Each figure is marked `ok` (printed on the stated page), `see notes` (added
up or restated, as explained in the period's notes), `OTHER PAGE` (check the
page reference) or `NOT FOUND` (check it by hand). It is a data-entry aid,
not proof: change `data_status` to `verified` only after checking the figures
yourself.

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

Frontend checks:

```bash
cd frontend
npm run lint     # code checks
npm run build    # make sure the production build works
```
