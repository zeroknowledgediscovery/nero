import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train_10k import partial_vector, groups_for, splits, LETTERS, FEATURE_COUNT
from engine import feature_vector

class ShortTextTests(unittest.TestCase):
    def profiles(self):
        return {a: [0.7 + i * .01 + j * .001 for j in range(41)] for i, a in enumerate(LETTERS)}

    def test_complete_matches_original(self):
        p = self.profiles()
        np.testing.assert_array_equal(partial_vector(p), feature_vector(p)[0])

    def test_incomplete_does_not_redefine_q02(self):
        p = self.profiles()
        p["q"] = [None] * 41
        v = partial_vector(p)
        self.assertEqual(len(v), FEATURE_COUNT)
        self.assertTrue(np.isnan(v[:61]).all())
        self.assertTrue(np.isfinite(v[61:]).any())

    def test_group_links_transitive(self):
        rows = [
            dict(cv_group="1",window_sha256="a"),
            dict(cv_group="1",window_sha256="b"),
            dict(cv_group="2",window_sha256="b"),
            dict(cv_group="3",window_sha256="c")
        ]
        g=groups_for(rows)
        self.assertEqual(g[0], g[1])
        self.assertEqual(g[1], g[2])
        self.assertNotEqual(g[2], g[3])

    def test_rotation_no_group_leakage(self):
        y=np.tile([0,1],50)
        g=np.repeat(np.arange(50),2)
        visited=np.zeros(len(y),int)
        for _,train,cal,test in splits(y,g,42):
            self.assertFalse(set(g[train]) & set(g[cal]))
            self.assertFalse(set(g[train]) & set(g[test]))
            self.assertFalse(set(g[cal]) & set(g[test]))
            self.assertTrue(np.all(train.astype(int)+cal.astype(int)+test.astype(int)==1))
            visited+=test
        self.assertTrue(np.all(visited==1))

if __name__=="__main__":
    unittest.main()
