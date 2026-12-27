import unittest,sys,json,os
from pathlib import Path
from tempfile import TemporaryDirectory
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/"dist/rda/skills/verify-mathematics/scripts"))
from engine import job,run
from review import freeze,record

class Checks(unittest.TestCase):
    def test_series(self):
        z=job(dict(id='a',mode='series',expr=['log',['+',1,'x']],order=4))
        self.assertEqual(z['value'],'x**3/3 - x**2/2 + x')
    def test_residual(self):
        for k,v in [(1,True),(2,False)]:
            z=job(dict(id='x',mode='residual',expr=['-',['/',['-',["^","x",2],1],['-','x',1]],['+','x',k]]))
            self.assertEqual(z['zero'],v)
    def test_solve(self):
        self.assertEqual(job(dict(id='a',mode='solve',matrix=[[2,1],[1,1]],rhs=[3,2]))['values'],['1','1'])
    def test_precision(self):
        z=job(dict(id='p',mode='probe',expr=['-',['exp','x'],1],inputs=[dict(x='1/'+str(10**60))]))
        self.assertFalse(z["values"][0]["same42"])
    def test_unknown(self):
        rows=[dict(id='a',mode='solve',matrix=[[0]],rhs=[1]),
              dict(id='b',mode='probe',expr=['log',-1],inputs=[{}]),
              dict(id='c',mode='residual',expr='print(123)')]
        self.assertEqual([r['result']['kind'] for r in run(rows)],['unknown']*3)
        with self.assertRaises(ValueError):run([dict(id='')])
    def test_record(self):
        # Use normal mkdir rather than OS-specific restrictive tempfile permissions.
        import uuid,shutil
        p=base/("test-"+uuid.uuid4().hex)
        try:
            freeze(base/'problem.txt',p)
            with self.assertRaises(FileExistsError):freeze(base/'problem.txt',p)
            record(p,'reviewer','r',base/'independent.md')
            with self.assertRaises(ValueError):record(p,'author','r',base/'draft.txt')
            (p/'reviewer.txt').write_text("changed")
            with self.assertRaises(ValueError):record(p,'author','a',base/'draft.txt')
            (p/'problem.txt').write_text("changed")
            with self.assertRaises(ValueError):record(p,'author','a',base/'draft.txt')
        finally:
            if p.exists():shutil.rmtree(p)
if __name__=="__main__":unittest.main()

