import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from sklearn.metrics import roc_auc_score
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import train_length_bands as m

class BandsTest(unittest.TestCase):
    def test_boundaries_and_natural_length(self):
        self.assertEqual([m.band(n) for n in (1,5000,5001,10000,10001,60000,60001,80000)],
            ["0_5k","0_5k","5_10k","5_10k","10_60k","10_60k","gt_60k","gt_60k"])
        with self.assertRaises(ValueError): m.band(0)
        self.assertEqual(m.lengths_for(7250,(100,5000,8000,10000)),[100,5000,7250])
        self.assertEqual(m.lengths_for(8000,(100,5000,8000)),[100,5000,8000])

    def test_document_weights(self):
        np.testing.assert_allclose(m.weights(np.array(["a","a","b"])),[.5,.5,1])
        self.assertAlmostEqual(m.fit_weights(np.array(["a","a","b"])).mean(),1)

    def test_ties_and_weighted_calibration(self):
        h=np.linspace(0,1,200); ai=np.full(20,.999)
        s=np.r_[h,ai]; y=np.r_[np.zeros(len(h)),np.ones(len(ai))]
        ids=np.array([str(i) for i in range(len(y))]); w=np.ones(len(y))
        result=m.calibrate(s,y,w,ids,.99)
        self.assertAlmostEqual(result["cal_specificity"],.99)
        self.assertTrue(np.sum(h>result["threshold"])<=2)
        s[198:200]=s[197]
        self.assertGreaterEqual(m.calibrate(s,y,w,ids,.99)["cal_specificity"],.99)

    def test_weighted_auc_and_coverage(self):
        rows=[dict(document=d,group=g,label=y,score=s,decision=dec,status="ok")
              for d,g,y,s,dec in [("a",0,0,.1,0),("a",0,0,.5,0),("b",1,0,.5,0),
                                   ("c",2,1,.5,1),("d",3,1,.9,1),("e",4,1,None,None)]]
        r=m.report(rows,20,42)
        expected=roc_auc_score([0,0,0,1,1],[.1,.5,.5,.5,.9],sample_weight=[.5,.5,1,1,1])
        self.assertAlmostEqual(r["auc"],expected)
        self.assertAlmostEqual(r["coverage"],.8)
        self.assertAlmostEqual(r["sensitivity"],1)
        self.assertAlmostEqual(r["correct_ai_per_attempt"],2/3)
        for z in rows: z["score"]=z["decision"]=None
        r=m.report(rows,0,42)
        self.assertTrue(np.isnan(r["auc"]))
        self.assertEqual(r["coverage"],0)

    def test_joint_group_assignment(self):
        docs=[dict(document=str(i),label=i%2,group_id=str(i),raw_sha256=f"raw{i}",
                   archive_window_sha256=f"orig{i}") for i in range(100)]
        index=[dict(document=str(i),window_sha256="same" if i in (0,2) else f"crop{i}") for i in range(100)]
        a=m.group_folds(docs,index,42)
        self.assertEqual(a["0"],a["2"])
        self.assertEqual(len(a),100)
        self.assertEqual({f for g,f in a.values()},set(range(5)))

    def test_archive_and_cached_prefix_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp); (out/"profiles").mkdir(); reuse=out/"reuse"; reuse.mkdir()
            raw=b"abc def ghi jkl mno pqr stu vwx yz"*10
            p=out/"text";p.write_bytes(raw)
            profiles={a:[.9]*41 for a in m.LETTERS}
            chk=out/"archive.json";chk.write_text(json.dumps({"profiles":profiles}))
            row=dict(document="d",label=0,cohort="human",generator="human",source_path=str(p),
                     kind="normalized",raw_sha256=m.digest(raw),normalized_length=len(raw),
                     archive_length=len(raw),archive_start=0,archive_window_sha256=m.digest(raw),checkpoint=str(chk))
            ident,key=m.key_for("d",100,m.digest(raw[:100]))
            m.save_json(reuse/key,dict(ident,profiles=profiles))
            with patch.object(m,"score_window",side_effect=AssertionError("must not reconstruct")):
                index=m.one_doc(row,[100],[],None,5,out,[reuse])
            self.assertEqual(len(index),2)
            self.assertTrue(all(r["status"]=="ok" for r in index))
            self.assertTrue(all((out/"profiles"/r["profile_key"]).is_file() for r in index))
            m.verify_index([row],[100],index)

    def test_synthetic_fit_rotation_and_candidate(self):
        rng=np.random.default_rng(42)
        n=900
        labels=np.r_[np.zeros(650,dtype=int),np.ones(250,dtype=int)]
        docs=[dict(document=str(i),label=int(labels[i]),group_id=str(i),raw_sha256=f"r{i}",
                   archive_window_sha256=f"h{i}") for i in range(n)]
        rows=[dict(document=d["document"],label=d["label"],cohort="c",generator="g",band="0_5k",
                   length=1000,status="ok",valid_letters=26) for d in docs]
        assign=m.group_folds(docs,[dict(document=d["document"],window_sha256=f"x{i}") for i,d in enumerate(docs)],42)
        X=np.zeros((n,m.FEATURE_COUNT),np.float32)
        X[:,0]=labels*4+rng.normal(size=n); X[:,1]=rng.random(n)
        small=dict(m.CONFIG,n_estimators=5,min_child_samples=5)
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(m,"get_features",return_value=(X,np.arange(n))), patch.object(m,"CONFIG",small):
                pred,logs=m.fit_band(Path(tmp),"0_5k",rows,assign,1,"fixture",2,.99,True)
                self.assertEqual(len(pred),n)
                self.assertEqual(len(logs),5)
                self.assertTrue(all(p["score"] is not None for p in pred))
                self.assertTrue(all(x["cal_specificity"]>=.99 for x in logs))
                self.assertTrue((Path(tmp)/"models/0_5k.txt").is_file())
                again,_=m.fit_band(Path(tmp),"0_5k",rows,assign,1,"fixture",2,.99,True)
                self.assertEqual(pred,again)
