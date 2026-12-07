# Data collection guide

How to fill in `backend/datasets/companies/<TICKER>.json` with real figures.

**Golden rule:** only enter numbers you have read in an official document,
and record where you read them. If you cannot find a figure, enter `null`.
The system will report it as missing instead of guessing.

## 1. Where to find the reports

Each company publishes annual reports on its investor relations page, and the
CSE publishes them under the company's profile on cse.lk (look for "Financials"
or "Annual Reports"). Use the **consolidated** (group) statements, not the
"Company" column.

Collect the **last 3 financial years** per company. Three years give two
growth figures, enough for the agents to discuss a trend.

| Ticker | Type | Financial year usually ends |
|---|---|---|
| DIAL | standard | 31 December |
| CARG | standard | 31 March |
| JKH | standard | 31 March |
| HAYL | standard | 31 March |
| COMB | bank | 31 December |

Check the year-end in each report; this table is only a starting point.

## 2. File layout

```json
{
  "ticker": "DIAL",
  "cse_symbol": "DIAL.N0000",
  "name": "Dialog Axiata PLC",
  "sector": "Telecommunications",
  "industry_type": "standard",
  "overview": "Two or three sentences in your own words, based on the annual report.",
  "currency": "LKR",
  "unit": "LKR millions",
  "data_status": "draft",
  "periods": [
    {
      "label": "FY2024",
      "period_end": "2024-12-31",
      "source": {
        "document": "Dialog Axiata PLC Annual Report 2024",
        "url": "https://link-to-the-pdf",
        "pages": "120-125",
        "published_date": null,
        "collected_date": "2026-12-08"
      },
      "figures": {
        "revenue": null,
        "net_profit": null,
        "total_assets": null,
        "total_liabilities": null,
        "total_equity": null,
        "current_assets": null,
        "current_liabilities": null,
        "total_borrowings": null,
        "eps": null
      }
    }
  ]
}
```

Replace each `null` with the number from the report. Add one block inside
`periods` per year.

### Rules

- **`unit`:** write amounts exactly as the report shows them. Sri Lankan
  reports usually state "Rs. '000" (use `"LKR thousands"`) or "Rs. Mn"
  (use `"LKR millions"`). All amounts in one file must use the same unit.
- **EPS** is always in plain rupees per share, never scaled.
- **Numbers only:** `125430.5`, not `"125,430.5"` and not `"Rs. 125,430"`.
- **Negative values** (a loss) are written with a minus: `-2500`.
  Reports often show losses in brackets, like `(2,500)`.
- **Labels:** use `FY2024` for December year-ends and `FY2024/25` for March
  year-ends. `period_end` is the actual last day of that year.
- **Dates** are written `YYYY-MM-DD`.
- **`data_status`:** set to `"draft"` once you've entered figures, and to
  `"verified"` only after checking every number against the report a
  second time.
- Use the **restated** comparative figure if a later report corrected an
  earlier year, and mention it in `pages`, e.g. `"98 (restated in AR 2024)"`.

## 2b. Interim (quarterly) reports

The MVP uses the latest **interim reports**: smaller, newer, but unaudited.
Each one shows the current period next to the same period a year earlier,
so two reports give three income-statement periods.

For an interim period, add three things to the period block:

```json
{
  "label": "9M Sep 2026",
  "period_end": "2026-09-30",
  "period_type": "interim",
  "months": 9,
  "source": {
    "document": "Interim Financial Statements, nine months ended 30 September 2026",
    "pages": "3-4",
    "audited": false,
    "collected_date": "2026-12-08"
  },
  "figures": { "...": null }
}
```

- **`months`**: how many months the income statement covers (3, 6 or 9).
- **Labels**: `6M Sep 2026`, `9M Sep 2026`, and so on.
- **Balance sheet figures** for the oldest period are often not in the
  reports (interim reports compare against the last year-end instead).
  Leave them `null`.
- Use the **cumulative** columns ("6 months to", "9 months to"), not the
  "3 months" / "quarter" columns.
- Growth is only calculated between periods of the same length, and ROE/ROA
  for part-year periods are marked "not annualised".

## 3. Which line is which

### Standard companies (DIAL, CARG, JKH, HAYL)

| Field | Statement | Line in the report |
|---|---|---|
| `revenue` | Income statement | Revenue / Turnover |
| `net_profit` | Income statement | Profit for the year attributable to equity holders of the parent |
| `eps` | Income statement | Basic earnings per share (Rs.) |
| `total_assets` | Statement of financial position | Total assets |
| `total_liabilities` | Statement of financial position | Total liabilities |
| `total_equity` | Statement of financial position | Equity attributable to equity holders of the parent |
| `current_assets` | Statement of financial position | Total current assets |
| `current_liabilities` | Statement of financial position | Total current liabilities |
| `total_borrowings` | Statement of financial position / notes | All interest-bearing debt: loans and borrowings (current + non-current), short-term borrowings and bank overdrafts. Exclude lease liabilities. |

### Bank (COMB)

| Field | Statement | Line in the report |
|---|---|---|
| `net_interest_income` | Income statement | Net interest income |
| `total_operating_income` | Income statement | Total operating income |
| `operating_expenses` | Income statement | Total operating expenses |
| `net_profit` | Income statement | Profit attributable to equity holders of the bank |
| `eps` | Income statement | Basic earnings per share (Rs.) |
| `total_assets` | Statement of financial position | Total assets |
| `total_liabilities` | Statement of financial position | Total liabilities |
| `total_equity` | Statement of financial position | Equity attributable to equity holders of the bank |
| `gross_loans` | Notes to the financial statements | Gross loans and advances to customers (before impairment) |
| `customer_deposits` | Statement of financial position | Due to depositors |
| `total_capital_ratio` | Capital adequacy section | Total capital ratio (%) under Basel III |

## 4. Check your entry

From the `backend/` folder, with the virtual environment active:

```bash
pytest tests/test_company_service.py   # is the file valid?
python -m scripts.show_metrics DIAL    # do the ratios look sensible?
```

If a ratio looks strange (e.g. a 4000% margin), a unit or a decimal is
probably wrong.
