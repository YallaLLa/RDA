import sys,json,unittest
from pathlib import Path
from itertools import combinations
from gen import bad,rows
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/"dist/rda/skills/verify-mathematics/scripts"))
from check import check
from compare import compare

class Tests(unittest.TestCase):
    def test_mutations(self):
        result=check((root/"audit.json").read_bytes())
        self.assertEqual(len(result),16)
        self.assertEqual({k:[v["first"],int(v["delta"])] for k,v in result.items() if not v["ok"]},bad)
    def test_prefix(self):
        row=dict(id="a",lhs=["^","x",3],rhs=0,through=2)
        self.assertTrue(check(json.dumps([row]))["a"]["ok"])
        row["through"]=3
        self.assertFalse(check(json.dumps([row]))["a"]["ok"])
    def test_invalid(self):
        for raw in ["[]",'[{"id":"a","id":"b","lhs":0,"rhs":0}]',json.dumps([rows[0]]*2)]+[
            json.dumps([dict(id="z",lhs=x,rhs=1)]) for x in [True,0.1,"NaN","1/0",["^","x",-1],["/",1,1]]]:
            with self.assertRaises((ValueError,ZeroDivisionError)):check(raw)
    def test_pair(self):
        self.assertEqual(compare(root/"left.json",root/"right.json"),{"b":["1/3","1/4"]})
        self.assertEqual(compare(root/"left.json",root/"left.json"),{})
        with self.assertRaises(ValueError): compare(root/"left.json",root/"other.json")
if __name__=="__main__":
    unittest.main()

