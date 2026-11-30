import math
import unittest
import numpy as np
from walk_forward_engine import run_walk_forward

class WalkForwardTests(unittest.TestCase):
    def setUp(self):
        # Deterministic synthetic price path; no external data or broker dependency.
        x=np.arange(1200)
        self.rates={'close':100 + 0.01*x + 2*np.sin(x/17), 'spread':np.full(1200,2)}
    def test_folds_are_chronological_and_complete(self):
        r=run_walk_forward(self.rates,fast=10,slow=30,folds=5,point=.01)
        self.assertEqual(len(r['folds']),5)
        self.assertEqual(sum(f['bars'] for f in r['folds']),r['evaluation_bars'])
        self.assertTrue(all(r['folds'][i]['end_index_exclusive']==r['folds'][i+1]['start_index'] for i in range(4)))
    def test_costs_reduce_or_equal_return(self):
        a=run_walk_forward(self.rates,fast=10,slow=30,folds=4,point=.01)
        b=run_walk_forward(self.rates,fast=10,slow=30,folds=4,point=.01,slippage_points=5,commission_pct_per_side=.01)
        self.assertLessEqual(b['mean_fold_return_pct'],a['mean_fold_return_pct'])
    def test_invalid_fold_rejected(self):
        with self.assertRaises(ValueError): run_walk_forward(self.rates,folds=1)

if __name__=='__main__': unittest.main()
