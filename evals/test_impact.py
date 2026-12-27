import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"dist/rda/skills/rda/scripts"))
import impact

class Impact(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads((ROOT/"evals/example.json").read_text(encoding="utf8"))

    def test_real_entry(self):
        p=subprocess.run([sys.executable,impact.__file__,ROOT/"evals/example.json","criterion"],capture_output=True,text=True,check=True)
        result=json.loads(p.stdout)
        self.assertEqual([r["id"] for r in result],["criterion","times","figure","conclusion"])
        self.assertEqual(result[-1]["via"],["figure","times"])
        self.assertEqual([r["status"] for r in result],["changed"]+["recheck"]*3)

    def test_multiple(self):
        rows=impact.impact(self.rows,["criterion","times"])
        self.assertEqual([r["status"] for r in rows],["changed","changed","recheck","recheck"])

    def test_bad_graph(self):
        for extra in [{"id":"missing","needs":["bogus"]},{"id":"cycle","needs":["cycle"]},self.rows[0],{},None]:
            with self.subTest(extra=extra),self.assertRaises(ValueError):
                impact.impact(self.rows+[extra],["criterion"])
        with self.assertRaises(ValueError):
            impact.impact(self.rows,["unknown"])

if __name__=="__main__":
    unittest.main(verbosity=2)
