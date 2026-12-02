PRAGMA foreign_keys = ON;
CREATE TABLE departments (department_id TEXT PRIMARY KEY, department_name TEXT NOT NULL UNIQUE);
CREATE TABLE tools (tool_id TEXT PRIMARY KEY, tool_name TEXT NOT NULL, billing_type TEXT NOT NULL CHECK(billing_type IN ('usage','seat')), input_eur_per_million REAL NOT NULL CHECK(input_eur_per_million>=0), output_eur_per_million REAL NOT NULL CHECK(output_eur_per_million>=0), seat_price_cents INTEGER NOT NULL CHECK(seat_price_cents>=0));
CREATE TABLE daily_usage (day TEXT NOT NULL, department_id TEXT NOT NULL REFERENCES departments, tool_id TEXT NOT NULL REFERENCES tools, requests INTEGER NOT NULL CHECK(requests>=0), input_tokens INTEGER NOT NULL CHECK(input_tokens>=0), output_tokens INTEGER NOT NULL CHECK(output_tokens>=0), cost_cents INTEGER NOT NULL CHECK(cost_cents>=0), PRIMARY KEY(day,department_id,tool_id));
CREATE TABLE monthly_seats (month TEXT NOT NULL, department_id TEXT NOT NULL REFERENCES departments, tool_id TEXT NOT NULL REFERENCES tools, purchased_seats INTEGER NOT NULL CHECK(purchased_seats>0), active_seats INTEGER NOT NULL CHECK(active_seats BETWEEN 0 AND purchased_seats), cost_cents INTEGER NOT NULL CHECK(cost_cents>=0), PRIMARY KEY(month,department_id,tool_id));
CREATE TABLE monthly_budgets (month TEXT NOT NULL, department_id TEXT NOT NULL REFERENCES departments, budget_cents INTEGER NOT NULL CHECK(budget_cents>0), PRIMARY KEY(month,department_id));
CREATE TABLE vendor_invoices (month TEXT NOT NULL, tool_id TEXT NOT NULL REFERENCES tools, invoice_cents INTEGER NOT NULL CHECK(invoice_cents>=0), PRIMARY KEY(month,tool_id));
CREATE INDEX ix_usage_department_day ON daily_usage(department_id,day);
CREATE VIEW v_monthly_tool AS
SELECT substr(day,1,7) AS month, department_id, tool_id, SUM(cost_cents) AS cost_cents, SUM(requests) AS requests, SUM(input_tokens) AS input_tokens, SUM(output_tokens) AS output_tokens, 0 AS purchased_seats, 0 AS active_seats, 0 AS inactive_cost_cents FROM daily_usage GROUP BY 1,2,3
UNION ALL
SELECT s.month,s.department_id,s.tool_id,s.cost_cents,0,0,0,s.purchased_seats,s.active_seats,(s.purchased_seats-s.active_seats)*t.seat_price_cents FROM monthly_seats s JOIN tools t USING(tool_id);
CREATE VIEW v_monthly_department AS
WITH costs AS (SELECT month,department_id,SUM(cost_cents) AS actual_cents,SUM(requests) AS requests,SUM(purchased_seats) AS purchased_seats,SUM(active_seats) AS active_seats,SUM(inactive_cost_cents) AS inactive_cost_cents FROM v_monthly_tool GROUP BY 1,2)
SELECT b.month,b.department_id,d.department_name,b.budget_cents,COALESCE(c.actual_cents,0) AS actual_cents,COALESCE(c.actual_cents,0)-b.budget_cents AS variance_cents,COALESCE(c.requests,0) AS requests,COALESCE(c.purchased_seats,0) AS purchased_seats,COALESCE(c.active_seats,0) AS active_seats,COALESCE(c.inactive_cost_cents,0) AS inactive_cost_cents FROM monthly_budgets b JOIN departments d USING(department_id) LEFT JOIN costs c USING(month,department_id);
CREATE VIEW v_anomalies AS
WITH lagged AS (SELECT *,LAG(actual_cents) OVER(PARTITION BY department_id ORDER BY month) AS previous_cents FROM v_monthly_department)
SELECT *,ROUND(100.0*variance_cents/budget_cents,1) AS budget_variance_pct,ROUND(100.0*(actual_cents-previous_cents)/NULLIF(previous_cents,0),1) AS mom_pct,
CASE WHEN actual_cents>=1.15*budget_cents THEN 1 ELSE 0 END AS budget_flag,
CASE WHEN previous_cents>0 AND actual_cents>=1.30*previous_cents THEN 1 ELSE 0 END AS growth_flag FROM lagged;
CREATE VIEW v_reconciliation AS
WITH costs AS (SELECT month,tool_id,SUM(cost_cents) AS allocated_cents FROM v_monthly_tool GROUP BY 1,2)
SELECT i.month,i.tool_id,t.tool_name,i.invoice_cents,COALESCE(c.allocated_cents,0) AS allocated_cents,i.invoice_cents-COALESCE(c.allocated_cents,0) AS difference_cents FROM vendor_invoices i JOIN tools t USING(tool_id) LEFT JOIN costs c USING(month,tool_id);
