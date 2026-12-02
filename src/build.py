"""Build the database, validate inputs, export BI facts and render a local dashboard."""
from pathlib import Path
import argparse,csv,json,sqlite3
from generate import generate,cents
ROOT=Path(__file__).resolve().parents[1]
TABLES=['departments','tools','daily_usage','monthly_seats','monthly_budgets','vendor_invoices']

def check(c):
    assert c.execute('PRAGMA foreign_key_check').fetchall()==[]
    rates={r[0]:r[1:] for r in c.execute('SELECT tool_id,input_eur_per_million,output_eur_per_million FROM tools WHERE billing_type="usage"')}
    for tool,ti,to,cost in c.execute('SELECT tool_id,input_tokens,output_tokens,cost_cents FROM daily_usage'):
        assert tool in rates and cost==cents(ti,to,*rates[tool]),'Token rate mismatch'
    assert c.execute('SELECT COUNT(*) FROM monthly_seats s JOIN tools t USING(tool_id) WHERE t.billing_type<>"seat" OR s.cost_cents<>s.purchased_seats*t.seat_price_cents').fetchone()[0]==0
    assert c.execute('SELECT COUNT(*) FROM v_monthly_tool m LEFT JOIN monthly_budgets b USING(month,department_id) WHERE b.month IS NULL').fetchone()[0]==0
    allocated=c.execute('SELECT SUM(cost_cents) FROM v_monthly_tool').fetchone()[0]
    assert allocated==c.execute('SELECT SUM(actual_cents) FROM v_monthly_department').fetchone()[0]
    assert allocated==c.execute('SELECT SUM(allocated_cents) FROM v_reconciliation').fetchone()[0]

def records(c,query):
    cur=c.execute(query); cols=[d[0] for d in cur.description]; return [dict(zip(cols,r)) for r in cur]

def export(c,out,name,query):
    cur=c.execute(query)
    with (out/f'{name}.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow([d[0] for d in cur.description]); w.writerows(cur)

def build(root=ROOT,seed=42):
    raw=root/'data/raw'; out=root/'data/processed'; out.mkdir(parents=True,exist_ok=True); generate(raw,seed)
    db=out/'ai_costs.sqlite'; db.unlink(missing_ok=True)
    with sqlite3.connect(db) as c:
        c.executescript((root/'sql/schema.sql').read_text())
        for table in TABLES:
            with (raw/f'{table}.csv').open(newline='',encoding='utf-8') as f:
                r=csv.reader(f); header=next(r); marks=','.join('?' for _ in header)
                c.executemany(f'INSERT INTO {table} ({",".join(header)}) VALUES ({marks})',r)
        check(c)
        exports={'departments':'SELECT * FROM departments ORDER BY department_id','tools':'SELECT * FROM tools ORDER BY tool_id','monthly_department':'SELECT * FROM v_anomalies ORDER BY month,department_id','monthly_tool':'SELECT * FROM v_monthly_tool ORDER BY month,department_id,tool_id','reconciliation':'SELECT * FROM v_reconciliation ORDER BY month,tool_id'}
        for name,query in exports.items(): export(c,out,name,query)
        data={name:records(c,query) for name,query in exports.items()}
        data['months']=sorted({r['month'] for r in data['monthly_department']})
        export(c,out,'months',"SELECT DISTINCT month FROM monthly_budgets ORDER BY month")
        template=(root/'dashboard/template.html').read_text(); (root/'dashboard/index.html').write_text(template.replace('__DATA__',json.dumps(data,separators=(',',':'))),encoding='utf-8')
        c.commit()
        print('Validation passed. Raw usage rows:',c.execute('SELECT COUNT(*) FROM daily_usage').fetchone()[0]); print('Allocated cost EUR:',c.execute('SELECT SUM(actual_cents)/100.0 FROM v_monthly_department').fetchone()[0])
    return db

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,default=42);args=p.parse_args();build(seed=args.seed)
