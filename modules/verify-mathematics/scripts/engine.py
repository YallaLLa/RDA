"""Bounded JSON math requests. Optional SymPy and mpmath. Run in a disposable process."""
import json, sys, subprocess
from pathlib import Path
from fractions import Fraction
from check import unique, require

def rational(v):
    require(type(v) in (str,int) and len(str(v))<=80)
    q=Fraction(v)
    require(str(v) in (str(q),str(q.numerator)+"/"+str(q.denominator)))
    return q

def expr(t,names,number,fn,depth=0):
    require(depth<=28)
    if isinstance(t,str) and t in names:
        return names[t]
    if type(t) is not list:
        q=rational(t)
        return number(q.numerator)/number(q.denominator)
    require(len(t) in [2,3])
    op=t[0]
    a=expr(t[1],names,number,fn,depth+1)
    if len(t)==2:
        require(op in fn)
        return fn[op](a)
    if op=="^":
        require(type(t[2]) is int and abs(t[2])<=20)
        return a**t[2]
    b=expr(t[2],names,number,fn,depth+1)
    if op=="+": return a+b
    if op=="-": return a-b
    if op=="*": return a*b
    if op=="/": return a/b
    raise ValueError("bad operator")

def funcs(lib):
    return {k:getattr(lib,k) for k in ("exp","log","sin","cos","sqrt","tanh","sinh")}

def job(r):
    mode=r["mode"]
    if mode=="probe":
        import mpmath as mp
        require(set(r)=={"id","mode","inputs","expr"} and type(r["inputs"]) is list and 1<=len(r["inputs"])<=32)
        values=[]
        for pts in r["inputs"]:
            require(type(pts) is dict and pts.keys()<={"x","a","b"})
            pair=[]
            for digits in (50,100):
                with mp.workdps(digits):
                    d={k:mp.mpf(q.numerator)/q.denominator for k,q in ((k,rational(v)) for k,v in pts.items())}
                    v=expr(r["expr"],d,mp.mpf,funcs(mp))
                    require(mp.isfinite(v) and not mp.im(v))
                    pair.append(mp.nstr(mp.re(v),42))
            values.append(dict(at=pts,dps50=pair[0],dps100=pair[1],same42=pair[0]==pair[1]))
        return dict(kind="sample_only",version=mp.__version__,values=values)
    import sympy as s
    if mode=="solve":
        require(set(r)=={"id","mode","matrix","rhs"})
        mat=r["matrix"]
        require(type(mat) is list and 0<len(mat)<=20 and all(type(row) is list and len(row)==len(mat) for row in mat))
        require(type(r["rhs"]) is list and len(r["rhs"])==len(mat))
        A=s.Matrix([[s.Rational(rational(v)) for v in row] for row in mat])
        b=s.Matrix([s.Rational(rational(v)) for v in r["rhs"]])
        y=A.inv()*b
        require(A*y==b)
        return dict(kind="exact_solution",version=s.__version__,values=list(map(str,y)))
    require(mode in ("series","residual"))
    x,a,b=s.symbols("x a b",real=True)
    d=dict(x=x,a=a,b=b)
    e=expr(r["expr"],d,s.Integer,funcs(s))
    require(not e.has(s.nan,s.zoo,s.oo,-s.oo))
    if mode=="series":
        require(set(r)=={"id","mode","expr","order"} and type(r["order"]) is int and 1<=r["order"]<=18)
        v=e.series(x,0,r["order"],dir="+").removeO().expand().collect(x,func=s.factor)
        require(not v.has(s.nan,s.zoo,s.oo,-s.oo,s.Order))
        return dict(kind="right_expansion",version=s.__version__,exclusive=r["order"],value=str(v))
    require(set(r)=={"id","mode","expr"})
    v=s.cancel(e)
    return dict(kind="algebra_on_common_domain",version=s.__version__,value=str(v),zero=v==0)

def run(data):
    require(type(data) is list and 0<len(data)<=64)
    seen=set()
    out=[]
    for row in data:
        tag=row["id"]
        require(type(tag) is str and tag.strip() and tag not in seen)
        seen.add(tag)
        try:
            p=subprocess.run([sys.executable,"-B",__file__,"--one"],input=json.dumps(row),text=True,
                             capture_output=True,timeout=25)
            if p.returncode: raise ValueError(p.stderr[-300:])
            result=json.loads(p.stdout)
        except (OSError,ValueError,subprocess.TimeoutExpired) as ex:
            result=dict(kind="unknown",detail=str(ex)[:350])
        out.append(dict(id=tag,result=result))
    return out

if __name__=="__main__":
    try:
        require(len(sys.argv)==2)
        if sys.argv[1]=="--one":
            print(json.dumps(job(json.load(sys.stdin,object_pairs_hook=unique))))
        else:
            with Path(sys.argv[1]).open("rb") as f: raw=f.read(64001)
            require(len(raw)<=64000)
            out=run(json.loads(raw,object_pairs_hook=unique))
            print(json.dumps(out,indent=2))
            sys.exit(2 if any(r["result"]["kind"]=="unknown" for r in out) else 0)
    except Exception as ex:
        print(type(ex).__name__,str(ex)[:200],file=sys.stderr)
        sys.exit(2)

