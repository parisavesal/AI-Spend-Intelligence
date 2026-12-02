# Power BI Desktop implementation

This directory provides the source data model, import function and DAX measures. **It is not a PBIX file**. Build and save the report in Power BI Desktop on Windows. The HTML dashboard is already runnable independently.

## Import
Use Get Data > Text/CSV for the six processed CSVs listed below; alternatively use `import.pq` with a `DataFolder` parameter and one query per CSV. Set identifier/month columns to Text, cent/count/flag columns to Whole Number, rate and percentage columns to Decimal Number. `mom_pct` is blank for the first month (retain as null).

| CSV | Power BI table |
|---|---|
| months.csv | Months |
| departments.csv | Departments |
| tools.csv | Tools |
| monthly_department.csv | MonthlyDepartment |
| monthly_tool.csv | MonthlyTool |
| reconciliation.csv | Reconciliation |

## Model
Create one-to-many, single-direction relationships from dimension to fact:

- `Months[month]` → month in all three fact tables.
- `Departments[department_id]` → department_id in MonthlyDepartment and MonthlyTool.
- `Tools[tool_id]` → tool_id in MonthlyTool and Reconciliation.

Do not relate facts directly. Do not aggregate budget by tool: the budget grain is department-month, and a tool filter must not change department budgets. Use month and department slicers on the cost overview; keep the invoice page company-wide (month/tool slicers only). Month text `YYYY-MM` sorts chronologically.

## Report pages
1. **Executive overview**: four KPI cards (allocated spend, budget variance, utilization, inactive seat cost); line/clustered-column chart for monthly spend vs budget; department matrix; month/department slicers.
2. **Product economics**: bar chart of Tool Spend EUR by tool, API requests and EUR per 1K Requests; seat counts by product, and inactive seat costs from MonthlyTool (create separate measure `DIVIDE(SUM(MonthlyTool[inactive_cost_cents]),100)`).
3. **Controls**: table of month, department, budget_variance_pct, mom_pct and flags; filter either flag to 1, plus invoice exceptions table on a separate page or visual with month-only filtering. For flags use a calculated column `Alert = IF(MonthlyDepartment[budget_flag]=1 || MonthlyDepartment[growth_flag]=1,1,0)` and filter Alert=1. Set percentage measures to percentage format, EUR to currency; the source percentage columns are already multiplied by 100, so format those as decimal numbers, not Power BI percentages.

Create the measures individually from `measures.dax`. Apply `theme.json` using View > Themes > Browse for themes. Save as `AI-Spend-Intelligence.pbix` once you have implemented and verified the report. Add screenshots of your actual report to the repository after creation.

The monthly facts were exported from tested SQL views; compare Power BI totals with the README and the HTML dashboard. The DAX and Power Query files are supplied as implementation source and have not been executed in Power BI Desktop in this environment.
