# Demo script (about 5 minutes)

A walkthrough for presenting InvestMind AI. Start both servers first
(see the README), then open http://localhost:5173.

Before the demo: run an analysis or two in advance. A live run takes
1-4 minutes and depends on Gemini being available, so show a saved run and
start a new one only if there is time.

## 1. The problem (30 seconds)

> "Company reports on the Colombo Stock Exchange are long PDFs. I wanted a
> tool that turns them into clear figures and a balanced, evidence-based
> discussion, without the AI making up numbers or giving buy/sell advice."

## 2. Company list (30 seconds)

- Five CSE companies, including one bank (COMB), which uses bank-specific
  ratios such as cost-to-income and loans-to-deposits.
- Point at the **Verified** badge and the period details (interim,
  unaudited): data quality is shown everywhere, not hidden.

## 3. Company page: open COMB (1 minute)

- **Key figures** at the top: the latest value of the four headline
  measures, with the growth Python calculated.
- **Data notes**: part-year periods, unaudited figures, missing values.
  "The app tells you what it doesn't know before it tells you anything else."
- **Charts** compare only periods of the same length (9 months with 9
  months). Loans to deposits shows **n/a (missing data)** for 2024, not a zero.
- **Financials:** reported numbers vs. ratios calculated by Python. Hover
  a ratio to see its formula.
- **Sources:** every figure names its document and page.

## 4. AI research: open HAYL (2 minutes)

- Explain the three agents: Bull Analyst (case for), Bear Analyst (case
  against), Judge (weighs both).
- **Judge's verdict and takeaways:** three to five short bullets, readable in
  ten seconds. "Which case the data supports better", never buy, sell or hold.
- **Confidence meter:** HAYL can reach "high" because its data is verified
  and includes an audited full year; the other companies are capped at
  "medium" because all their periods are unaudited interim results.
- **Point form:** key findings and both cases are one-line headlines. Click
  one to open the detail and the exact figures it relies on (calculated by
  Python, not written by the AI).
- **Rejected points**, if any: points that failed the citation check are
  shown with the reason, not hidden.
- **Live agents** (if there is time): click "Run new analysis" and watch the
  timeline: Python, Bull, Bear and Judge each report their real result, such
  as "4 points passed the citation check".
- Saved runs on the left: every run is stored and has its own link (`?run=7`).
- **News:** the timeline's News Researcher step searches Google for recent
  news. Points that use news carry a "News" label; open one to see the
  article links. "News the agents used" lists everything they were given.
  The **News** page in the header collects the latest news per company.
- **Theme and search:** the button at the top right switches light / dark;
  press `/` to search for a company.

## 5. How it is built (1 minute)

Show the diagram in the README ("How it works").

> "Python does every calculation. The AI only interprets numbers it is
> given, and Python checks its citations afterwards. FastAPI backend, React
> frontend, SQLite for saved runs, 131 automated tests that never call the
> real AI."

## Likely questions

**How do you stop the AI from inventing numbers?**
Every point must cite metric ids. Python rejects a point if an id doesn't
exist, the metric has no value, or any number in the sentence doesn't match
a cited value (allowing rounding and units such as "28.5 billion").

**Why not let the AI calculate the ratios?**
Language models make arithmetic mistakes. Python's results are exact,
tested and the same every time.

**What if the AI is unavailable?**
The client retries, then switches to a fallback model for the rest of the
run. If both fail, the user sees a clear "try again in a minute" message and
nothing half-finished is saved.

**How do you know the data is right?**
Figures are copied by hand with page references. `scripts/check_sources.py`
reads the PDFs and confirms every figure appears on its stated page; it
found and fixed wrong page references for COMB. A company is marked
"verified" only after that check and a review by a person.

**Why is confidence mostly "medium"?**
Most periods are unaudited interim results. Python caps confidence by data
quality, whatever the model says: only Hayleys, which has an audited
full-year period, can reach "high".

**What would you add next?**
Annual (audited) reports, more companies, verified data, and a check that
the direction of a claim ("rose" or "fell") matches the sign of the value.
