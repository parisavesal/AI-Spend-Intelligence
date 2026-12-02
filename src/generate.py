"""Generate reproducible, fictional enterprise AI usage and budget records."""
from pathlib import Path
import csv, random, calendar
from decimal import Decimal, ROUND_HALF_UP

DEPARTMENTS = [('ENG','Engineering',1.65),('FIN','Finance',0.80),('OPS','Operations',1.10),('MKT','Marketing',0.90),('HR','People & HR',0.55)]
TOOLS = [('LLM','General LLM API','usage',3.0,15.0,0),('CODE','Coding API','usage',2.5,10.0,0),('ASSIST','AI Assistant','seat',0,0,2900),('DEV','Developer Copilot','seat',0,0,1900)]
MONTHS = [f'{y}-{m:02d}' for y,m in [(2025,11),(2025,12)]+[(2026,i) for i in range(1,11)]]

def cents(tokens_in,tokens_out,rate_in,rate_out):
    amount=(Decimal(tokens_in)*Decimal(str(rate_in))+Decimal(tokens_out)*Decimal(str(rate_out)))/Decimal(10000)
    return int(amount.quantize(Decimal('1'),rounding=ROUND_HALF_UP))

def write_csv(path, fields, rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(fields); w.writerows(rows)

def generate(out: Path, seed=42):
    out.mkdir(parents=True,exist_ok=True); rng=random.Random(seed)
    usage=[]; seats=[]; budgets=[]; invoices={}
    def charge(month,tool,cost): invoices[month,tool]=invoices.get((month,tool),0)+cost
    for idx,month in enumerate(MONTHS):
        year,mo=map(int,month.split('-')); days=calendar.monthrange(year,mo)[1]
        for dept,_,scale in DEPARTMENTS:
            # Budget is planned independently of realized spend; no look-ahead.
            budget=round(100*(scale*(3450+idx*120)+350))
            budgets.append((month,dept,budget))
            for tool,_,kind,ri,ro,sp in TOOLS:
                if kind=='usage':
                    factor=(1.0 if tool=='LLM' else (0.85 if dept=='ENG' else 0.30))
                    for day in range(1,days+1):
                        weekday=calendar.weekday(year,mo,day)<5
                        n=max(1,round(1850*scale*factor*(1+idx*.035)*(1 if weekday else .33)*rng.uniform(.73,1.25)))
                        # Inject a sustained Engineering experiment and a short Marketing burst.
                        if dept=='ENG' and month=='2026-09' and tool=='LLM': n=round(n*2.0)
                        if dept=='MKT' and month=='2026-06' and tool=='LLM' and day<=12: n=round(n*2.6)
                        ti=n*rng.randint(2100,4200); to=n*rng.randint(500,1100)
                        cost=cents(ti,to,ri,ro)
                        usage.append((f'{month}-{day:02d}',dept,tool,n,ti,to,cost)); charge(month,tool,cost)
                else:
                    bought=max(4,round((42 if tool=='ASSIST' else (40 if dept=='ENG' else 13))*scale*(1+idx*.025)))
                    rate=rng.uniform(.67,.95)
                    if dept=='HR' and tool=='ASSIST' and idx>=7: rate=.50
                    active=round(bought*rate); cost=bought*sp
                    seats.append((month,dept,tool,bought,active,cost)); charge(month,tool,cost)
    # Fictional vendor totals: one unresolved extra invoice line for investigation.
    invoices['2026-09','LLM']+=12500
    write_csv(out/'departments.csv',['department_id','department_name'],[(a,b) for a,b,_ in DEPARTMENTS])
    write_csv(out/'tools.csv',['tool_id','tool_name','billing_type','input_eur_per_million','output_eur_per_million','seat_price_cents'],TOOLS)
    write_csv(out/'daily_usage.csv',['day','department_id','tool_id','requests','input_tokens','output_tokens','cost_cents'],usage)
    write_csv(out/'monthly_seats.csv',['month','department_id','tool_id','purchased_seats','active_seats','cost_cents'],seats)
    write_csv(out/'monthly_budgets.csv',['month','department_id','budget_cents'],budgets)
    write_csv(out/'vendor_invoices.csv',['month','tool_id','invoice_cents'],[(m,t,v) for (m,t),v in sorted(invoices.items())])
