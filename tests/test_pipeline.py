import sys, tempfile, unittest, sqlite3, shutil, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import build, check
from generate import cents

class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.root=Path(cls.tmp.name)
        shutil.copytree(ROOT/'sql',cls.root/'sql'); shutil.copytree(ROOT/'dashboard',cls.root/'dashboard')
        cls.c=sqlite3.connect(build(cls.root))
    @classmethod
    def tearDownClass(cls):
        cls.c.close(); cls.tmp.cleanup()
    def scalar(self,query): return self.c.execute(query).fetchone()[0]
    def test_integrity_and_pricing(self): check(self.c)
    def test_counts(self):
        for table,n in [('daily_usage',3650),('monthly_seats',120),('monthly_budgets',60),('vendor_invoices',48),('v_monthly_tool',240)]:
            self.assertEqual(self.scalar(f'SELECT COUNT(*) FROM {table}'),n)
    def test_exact_cost_calculation(self):
        self.assertEqual(cents(1000000,1000000,3,15),1800)
        self.assertEqual(cents(5000,0,3,15),2)
        self.assertEqual(self.scalar('SELECT SUM(actual_cents) FROM v_monthly_department'),20733536)
    def test_reconciliation(self):
        self.assertEqual(self.c.execute('SELECT month,tool_id,difference_cents FROM v_reconciliation WHERE difference_cents<>0').fetchall(),[('2026-09','LLM',12500)])
    def test_rule_alerts(self):
        self.assertEqual(self.c.execute('SELECT month,department_id,budget_flag,growth_flag FROM v_anomalies WHERE budget_flag=1 OR growth_flag=1 ORDER BY month').fetchall(),[('2026-06','MKT',0,1),('2026-09','ENG',1,0)])
    def test_first_month_has_no_growth_flag(self):
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM v_anomalies WHERE month='2025-11' AND (mom_pct IS NOT NULL OR growth_flag<>0)"),0)
    def test_budget_grain(self):
        self.assertEqual(self.scalar('SELECT SUM(budget_cents) FROM v_monthly_department'),26760000)
    def test_license_economics(self):
        self.assertEqual(self.scalar('SELECT SUM(inactive_cost_cents) FROM v_monthly_department'),2148100)
        self.assertEqual(self.scalar('SELECT SUM(active_seats) FROM v_monthly_department'),3531)
        self.assertEqual(self.scalar('SELECT SUM(purchased_seats) FROM v_monthly_department'),4360)
    def test_dashboard_embedded(self):
        html=(self.root/'dashboard/index.html').read_text(); self.assertNotIn('__DATA__',html); data=json.loads(html.split('const DATA=',1)[1].split(';const $=',1)[0]); self.assertEqual(sum(r['actual_cents'] for r in data['monthly_department']),20733536)

if __name__=='__main__': unittest.main()
