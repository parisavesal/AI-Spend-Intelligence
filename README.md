# AI Spend Intelligence | FinOps Analytics

An end-to-end portfolio case study for tracking enterprise AI expenditure, analyzing departmental budgets, identifying underused software licenses, and reconciling vendor invoices. Built around a fictional company; no private, employer, or real vendor billing data is used.

**Stack:** Python · SQLite · SQL (CTEs, window functions, joins) · CSV · HTML/JavaScript · Power BI implementation (DAX & Power Query)

## Business problem

As teams adopt AI products, usage-based API costs and subscription licenses become difficult to compare. Finance and IT need a shared view of actual versus planned spending, cost allocation, utilization, and unresolved invoice differences. This project models those controls in a reproducible analytics pipeline.

## Dashboard

Open [`dashboard/index.html`](dashboard/index.html) in a browser for the interactive report. Use the month and department filters to explore budget performance, product costs, seat utilization, and exceptions. No web server or external libraries are needed. To publish a live demo, enable GitHub Pages from the main branch and root folder, then use `/dashboard/` on your Pages site.

![Dashboard preview](dashboard/preview.png)

### Interactive decision lab and pilot

The dashboard includes a license-cost scenario slider, filtered CSV export and guided analyst tasks. It is intentionally based on fictional data; the scenario is a conditional estimate, not realized savings.

- Try Engineering in September 2026: identify the budget overrun.
- Try Marketing in June 2026: identify the spending-growth alert.
- Try the September invoice view: identify the unexplained difference.
- Set the recoverable share of inactive seat spend to 25%: compare projected spending with the current budget.

After publishing via GitHub Pages, use the dashboard feedback link to collect voluntary pilot feedback. Feedback is public on GitHub and requires an account; do not include confidential information. No user adoption, time savings or survey results have been measured yet. See [pilot protocol](docs/pilot.md).

## Key findings (default seed 42)

| Metric | Result |
|---|---:|
| Reporting period | Nov 2025–Oct 2026 |
| Allocated AI spend | €207,335.36 |
| Total budget | €267,600.00 |
| Budget variance (actual minus plan) | −€60,264.64 (−22.52%) |
| Active / purchased seat-months | 3,531 / 4,360 (81.0%) |
| Inactive seat cost | €21,481.00 |
| API requests | 4,880,241 |
| Department-month exceptions | 2 |
| Unresolved invoice difference | €125.00 |

- Engineering accounted for €83,451.09, roughly 40% of allocated spend. Review the September 2026 experiment, when Engineering exceeded its budget by 15.6%.
- Marketing's June 2026 spend increased by 31.8% month over month even though it stayed below budget. Growth and budget alerts catch different types of risk.
- €21,481 in inactive license spend is an upper-bound review opportunity, not confirmed savings. Verify contractual commitments and actual user needs before reducing seats.
- The September General LLM API invoice includes €125 that cannot be reconciled to department records. Investigate the extra charge rather than distributing it arbitrarily.

These findings are generated from deliberately simulated patterns and illustrate analytical methods, not claims about a real company.

## Data architecture

```mermaid
flowchart LR
    A[Python synthetic generator] --> B[Raw CSVs]
    B --> C[SQLite normalized tables]
    C --> D[SQL analytics and validation]
    D --> E[Monthly BI fact exports]
    E --> F[Interactive HTML dashboard]
    E --> G[Power BI Desktop implementation]
```

| Source table | Grain |
|---|---|
| departments | One row per cost center |
| tools | One row per AI product |
| daily_usage | Day × department × usage-billed product |
| monthly_seats | Month × department × seat-billed product |
| monthly_budgets | Month × department |
| vendor_invoices | Month × product |

5 departments, 4 fictional AI products, 3,650 daily usage records, 120 license records, 60 budgets and 48 invoice records. Prices are illustrative, not live market rates. Vendor invoice totals are derived from simulated charges with one intentionally injected difference; this is a reconciliation demonstration, not independent real-world billing evidence.

Monetary values are stored as integer euro cents; usage charges are rounded to cents at the day/department/product grain using Decimal half-up rounding. Seat utilization is calculated from summed active and purchased seat-months, not averaged department percentages. Cost per 1,000 API requests excludes license charges. Alert thresholds: actual cost ≥115% of budget or ≥130% of previous-month cost; no prior-month alert for the first month. These are transparent rules, not machine-learning anomaly detection.

## Run locally

Python 3.10+; no third-party dependencies.

```bash
python src/build.py
python -m unittest discover -s tests -v
```

This regenerates all data and outputs deterministically (default seed 42), creates the SQLite database, checks integrity and pricing, exports BI facts and renders the offline dashboard. To explore SQL, open `data/processed/ai_costs.sqlite` in DB Browser for SQLite or use the SQLite CLI:

```bash
sqlite3 -header -column data/processed/ai_costs.sqlite < sql/analysis.sql
```

## Power BI

See [`powerbi/README.md`](powerbi/README.md) for the relationship model, CSV import instructions, DAX measures, and report page design. A theme and Power Query function are included. The HTML report is complete; a native `.pbix` report is not included and requires implementation and validation in Power BI Desktop.

## Repository structure

```text
src/              Reproducible generator and build pipeline
sql/              Relational schema, views and analytical queries
data/raw/         Synthetic source CSVs
data/processed/   SQLite database and BI-ready fact/dimension CSVs
dashboard/        Interactive report and source template
powerbi/          DAX, Power Query, theme and implementation guide
tests/            Automated data and business-rule checks
```

## Limitations and extensions

This is a synthetic, local analytics prototype, not a deployed cloud platform. Future extensions could include cloud object storage and scheduled ingestion, real invoice connectors, access controls, and forecasting on a longer historical period. Before using the project in an interview, reproduce the outputs, understand the SQL and formulas, and explain your own contributions and any AI assistance accurately.
