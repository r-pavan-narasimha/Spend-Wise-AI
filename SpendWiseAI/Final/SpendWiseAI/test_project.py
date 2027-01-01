from pathlib import Path
import os, unittest, json
from concurrent.futures import ThreadPoolExecutor
os.environ['RULES_ONLY']='1'
from fastapi.testclient import TestClient
from app import app, catalog, forecast
from planner import allocate

class Checks(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)

    def test_forecast(self):
        for p in catalog:
            self.assertEqual(forecast(p)['pred'],p['pred'])
            self.assertLessEqual(p['low'],p['pred'])
            self.assertGreaterEqual(p['high'],p['pred'])

    def test_constraints(self):
        with self.assertRaises(ValueError):
            allocate(catalog,1000,pinned=['C001'])
        self.assertFalse(allocate(catalog,1))
        a,b=catalog[:2]
        self.assertEqual(allocate([dict(a,pred=1000),dict(b,pred=1)],max(a['cost'],b['cost']))[0]['id'],a['id'])
        self.assertEqual(allocate([dict(a,pred=1),dict(b,pred=1000)],max(a['cost'],b['cost']))[0]['id'],b['id'])

    def test_api(self):
        for messages in [[],[' '],['budget -500'],['include C999']]:
            self.assertEqual(self.client.post('/plan',json=dict(messages=messages)).status_code,422)

    def test_parallel(self):
        def check(i):
            result=self.client.post('/plan',json=dict(messages=['sunscreen',f'cut to {i} lakh and avoid risk'])).json()
            self.assertEqual(result['budget'],i*100000)
            self.assertLessEqual(result['spend'],result['budget'])
            self.assertFalse(any(p['flag'] for p in result['picks']))
        with ThreadPoolExecutor(4) as executor:
            list(executor.map(check,range(1,13)))

    def test_decisions(self):
        def request(*messages):
            return self.client.post('/plan',json=dict(messages=list(messages))).json()
        base=request('sunscreen 10 lakh')
        alt=request('sunscreen 10 lakh','Why C049?')
        self.assertEqual(base['picks'],alt['picks'])
        self.assertIn('C049',alt['switch']['removed'])
        self.assertEqual(len(alt['strategies']),3)
        for message in ['Cut by 40%', 'Reduce budget by 4 lakh','Cut to 6 lakh']:
            self.assertEqual(request('sunscreen 10 lakh',message)['budget'],600000)

    def test_replay(self):
        results=json.loads(Path('outcomes.json').read_text())
        stats=json.loads(Path('metrics.json').read_text())
        self.assertEqual(sum(results[r['id']] for r in allocate(catalog,1000000)),stats['planner']['views'])

if __name__=='__main__':
    unittest.main()

