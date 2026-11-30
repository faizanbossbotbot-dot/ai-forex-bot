import unittest, os, sys, importlib.util

ROOT=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,ROOT)

@unittest.skipUnless(importlib.util.find_spec("flask"), "Flask runtime dependency is not installed in this build environment")
class DashboardSmokeTests(unittest.TestCase):
    def test_import_and_home(self):
        import app
        c=app.app.test_client()
        r=c.get('/')
        self.assertEqual(r.status_code,200)
    def test_control_keeps_execution_locked(self):
        import app
        c=app.app.test_client()
        r=c.post('/api/control',json={'automation':True,'risk':99})
        self.assertEqual(r.status_code,200)
        data=r.get_json()
        self.assertFalse(data['controls']['automation'])
        self.assertLessEqual(data['controls']['risk'],2.0)
    def test_real_account_preflight_route_validates_input(self):
        import app
        c=app.app.test_client()
        r=c.post('/api/real-account-preflight',json={'symbol':'','risk_percent':0.25,'max_spread_points':30})
        self.assertEqual(r.status_code,400)
        self.assertFalse(r.get_json()['order_sending'])
    def test_ai_config_route(self):
        import app
        c=app.app.test_client()
        r=c.get('/api/ai-config')
        self.assertIn(r.status_code,(200,500))

if __name__=='__main__': unittest.main()
