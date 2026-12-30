import unittest,json,csv,io
import numpy as np
from fastapi.testclient import TestClient
from release import population,generalize,analyze,review,benchmark
from app import app
class ReleaseTests(unittest.TestCase):
    def test_population_deterministic(self):np.testing.assert_array_equal(population(4,"homogeneous",100),population(4,"homogeneous",100))
    def test_population_size(self):self.assertEqual(population(4,"heterogeneous").shape,(6000,4))
    def test_population_fields(self):
        d=population(4,"homogeneous");self.assertTrue(((d[:,1]>=18)&(d[:,1]<=79)&(d[:,2]<=d[:,1]-18)).all())
    def test_generalize(self):
        r=[7,43,11,0];self.assertEqual(generalize(r,"fine"),(7,43,11));self.assertEqual(generalize(r,"balanced"),(7,40,10));self.assertEqual(generalize(r,"coarse"),(3,40,10))
    def test_small_class_held(self):
        d=np.array([[0,20,1,0],[0,20,1,1]])
        a=analyze(d,"fine",k=3);self.assertEqual(a["retained"],0);self.assertIsNone(a["category_tv"])
    def test_homogeneous_k_only(self):
        d=np.array([[0,20,1,0]]*5);a=analyze(d,"fine",rule="k_only");self.assertEqual(a["retained"],5);self.assertEqual(a["retained_dominant_rate"],1)
    def test_homogeneous_joint_rejects(self):
        d=np.array([[0,20,1,0]]*5);a=analyze(d,"fine");self.assertEqual(a["retained"],0);self.assertEqual(a["status"],"HOLD")
    def test_boundary_share(self):
        d=np.array([[0,20,1,0]]*4+[[0,20,1,1]])
        a=analyze(d,"fine");self.assertEqual(a["retained"],5);self.assertEqual(a["retained_max_share"],.8)
    def test_utility_tv(self):
        d=np.array([[0,20,1,0]]*5+[[1,20,1,1]]);a=analyze(d,"fine",rule="k_only");self.assertAlmostEqual(a["category_tv"],1/6)
    def test_gap(self):
        d=np.array([[0,20,1,0]]*5+[[1,20,1,1]]);a=analyze(d,"fine",rule="k_only");self.assertEqual(a["regional_gap"],1)
    def test_totals(self):
        r=review(4,"homogeneous",5,.8)
        for p in r["policies"]:
            self.assertEqual(sum(q["retained"] for q in p["regions"]),p["retained"]);self.assertEqual(sum(q["total"] for q in p["regions"]),6000)
    def test_joint_never_more(self):
        r=review(4,"homogeneous",5,.8)["policies"]
        for i in (0,2,4):self.assertLessEqual(r[i+1]["retained"],r[i]["retained"]);self.assertEqual(r[i+1]["retained_dominant_rate"],0)
    def test_coarsening_support(self):
        a=review(4,"heterogeneous",5,.8)["policies"];self.assertLessEqual(a[0]["retention"],a[2]["retention"]);self.assertLessEqual(a[2]["retention"],a[4]["retention"])
    def test_invalid(self):
        d=np.array([[0,20,1,0]]*5)
        for kwargs in ({"k":1},{"max_share":1.1},{"rule":"bad"}):
            with self.assertRaises(ValueError):analyze(d,"fine",**kwargs)
        with self.assertRaises(ValueError):analyze([[0,99,1,0]],"fine")
    def test_benchmark_short(self):self.assertEqual(benchmark(2),benchmark(2))
    def test_benchmark_file(self):
        with open("benchmark.json") as f:d=json.load(f)
        self.assertEqual(d,benchmark())
    def test_api(self):
        c=TestClient(app);r=c.get("/api/review");self.assertEqual(r.status_code,200);self.assertEqual(len(r.json()["policies"]),6)
    def test_api_validation(self):
        c=TestClient(app)
        for q in ("seed=-1","k=1","max_share=.2","scenario=bad"):self.assertEqual(c.get("/api/review?"+q).status_code,422)
    def test_csv(self):
        r=TestClient(app).get("/api/evidence.csv");rows=list(csv.DictReader(io.StringIO(r.text)));self.assertEqual(len(rows),6);self.assertNotIn("age",rows[0])
    def test_static(self):
        c=TestClient(app)
        for url in ("/","/style.css","/ui.js","/api/benchmark"):self.assertEqual(c.get(url).status_code,200)
if __name__=="__main__":unittest.main()
