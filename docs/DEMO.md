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

- **Data limitations** box first: part-year periods, unaudited figures,
  missing values. "The app tells you what it doesn't know before it tells
  you anything else."
- **Charts** compare only periods of the same length (9 months with 9
  months). Loans to deposits shows **n/a (missing data)** for 2024, not a zero.
- **Figures table:** reported numbers vs. ratios calculated by Python. Hover
  a ratio to see its formula.
- **Sources:** every figure names its document and page.

## 4. AI analysis: open JKH or DIAL (2 minutes)

- Explain the three agents: Bull Analyst (case for), Bear Analyst (case
  against), Judge (weighs both).
- **Judge's verdict:** "which case the data supports better", never buy,
  sell or hold. The footer says so.
- **Confidence** with its explanation. If it says "Adjusted by the app",
  Python lowered the AI's confidence because the data is draft, unaudited
  or part-year.
- **Key findings** each show the exact figures they rely on (the grey chips).
- Open a Bull or Bear point: every claim cites metric ids, and Python
  checked that every number in the sentence matches a cited value.
- **Rejected points**, if any: points that failed the check are shown with
  the reason, not hidden.
- Saved runs on the left: every run is stored and has its own link (`?run=3`).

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
