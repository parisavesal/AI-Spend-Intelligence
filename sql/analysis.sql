-- Run with SQLite (or use the Python build script to export all views).
-- 1. Monthly financial performance, on an allocated-cost basis.
SELECT month, ROUND(SUM(actual_cents)/100.0,2) AS actual_eur,
       ROUND(SUM(budget_cents)/100.0,2) AS budget_eur,
       ROUND(100.0*SUM(variance_cents)/SUM(budget_cents),2) AS variance_pct
FROM v_monthly_department GROUP BY month ORDER BY month;
-- 2. Department shares of total allocated cost (window function).
WITH totals AS (SELECT department_name,SUM(actual_cents) AS cost FROM v_monthly_department GROUP BY 1)
SELECT department_name,ROUND(cost/100.0,2) AS cost_eur,
       ROUND(100.0*cost/SUM(cost) OVER(),2) AS cost_share_pct
FROM totals ORDER BY cost DESC;
-- 3. Budget and month-over-month anomalies.
SELECT month,department_name,budget_variance_pct,mom_pct,budget_flag,growth_flag
FROM v_anomalies WHERE budget_flag=1 OR growth_flag=1 ORDER BY month,department_name;
-- 4. Inactive license cost: upper-bound opportunity, not guaranteed savings.
SELECT m.month,d.department_name,t.tool_name,m.purchased_seats,m.active_seats,
       ROUND(100.0*m.active_seats/m.purchased_seats,1) AS utilization_pct,
       ROUND(m.inactive_cost_cents/100.0,2) AS inactive_cost_eur
FROM v_monthly_tool m JOIN departments d USING(department_id) JOIN tools t USING(tool_id)
WHERE m.purchased_seats>0 ORDER BY m.inactive_cost_cents DESC;
-- 5. Usage-only unit economics (seat costs deliberately excluded).
SELECT month,tool_id,ROUND(1000.0*SUM(cost_cents)/100/NULLIF(SUM(requests),0),2) AS eur_per_1000_requests
FROM v_monthly_tool WHERE requests>0 GROUP BY month,tool_id ORDER BY month,tool_id;
-- 6. Vendor invoice reconciliation; unresolved costs are not force-allocated.
SELECT month,tool_name,ROUND(difference_cents/100.0,2) AS unexplained_eur
FROM v_reconciliation WHERE difference_cents<>0 ORDER BY month,tool_name;
