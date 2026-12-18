import unittest
import numpy as np
from common import pixels, stimulus, smooth_bound, transition, TAU
from derive import decompose, bootstrap_metrics
from sklearn.metrics import roc_auc_score, average_precision_score


class ControlFixtures(unittest.TestCase):
    def setUp(self):
        self.x = np.arange(256,dtype=np.uint8).reshape(16,16,1).repeat(3,2).astype(np.float32)/255

    def test_reference_roundtrip(self):
        np.testing.assert_array_equal(pixels(self.x,'reference_1.00')[0],np.arange(256,dtype=np.uint8).reshape(16,16,1).repeat(3,2))

    def test_smooth_continuity_and_monotonicity(self):
        x = np.linspace(-2,3,10001,dtype=np.float32)
        y = smooth_bound(x)
        self.assertTrue(np.all(np.diff(y)>=0))
        self.assertTrue(y.min()>=0 and y.max()<=1)
        np.testing.assert_allclose(smooth_bound(np.array([.2,.8],dtype=np.float32)),[.2,.8],atol=1e-7)

    def test_mean_matching_uses_pixels(self):
        target = np.clip(1.4*self.x,0,1).mean()
        for c in ['ctrl_b140_headroom','ctrl_b140_mean_smooth']:
            value,_,_,hard,_ = stimulus(self.x,c)
            self.assertFalse(hard)
            self.assertAlmostEqual(float(value.mean()),float(target),places=6)

    def test_floor_is_at_most_one_level(self):
        for control,target in [('ctrl_b140_floor','brightness_1.40'),('ctrl_ref_floor','reference_1.00')]:
            delta = pixels(self.x,control)[0].astype(int)-pixels(self.x,target)[0].astype(int)
            self.assertTrue(np.all((delta == 0)|(delta == -1)))

    def test_darkening_introduces_no_clipping(self):
        bounded, raw, _, _, _ = stimulus(self.x,'brightness_0.60')
        self.assertTrue(np.all((raw>=0)&(raw<=1)))
        self.assertEqual(int(((pixels(self.x,'brightness_0.60')[0]==255)&(self.x<1)).sum()),0)

    def test_fixed_decision_semantics(self):
        self.assertEqual(transition(0,TAU-1,TAU),'new_false_positive')
        self.assertEqual(transition(1,TAU,TAU-1),'new_false_negative')

    def test_decomposition_with_negative_A_and_positive_B(self):
        result = decompose(np.array([[5,4,1]],dtype=np.float32),np.array([[3,6,1]],dtype=np.float32))
        self.assertEqual(float(result['A'][0]),-2)
        self.assertEqual(float(result['B'][0]),3)
        self.assertEqual(float(result['s1'][0]-result['s0'][0]),1)

    def test_first_tie_and_no_selection_contribution(self):
        result = decompose(np.array([[5,5,1]],dtype=np.float32),np.array([[6,6,1]],dtype=np.float32))
        self.assertEqual(int(result['p0'][0]),0)
        self.assertEqual(int(result['p1'][0]),0)
        self.assertEqual(float(result['B'][0]),0)

    def test_bootstrap_ranking_handles_ties(self):
        y = np.r_[np.zeros(89),np.ones(781)]
        scores = (np.arange(870)%7).astype(float)
        result = bootstrap_metrics(scores,np.arange(870).reshape(1,-1))
        self.assertAlmostEqual(float(result['auroc'][0]),roc_auc_score(y,scores))
        self.assertAlmostEqual(float(result['average_precision'][0]),average_precision_score(y,scores))


if __name__ == '__main__': unittest.main()
