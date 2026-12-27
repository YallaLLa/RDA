"""Flag disagreement between separately prepared exact rational results."""
from pathlib import Path
import sys
import json
from check import require, unique, poly

def load(path):
    with Path(path).open("rb") as stream:
        raw=stream.read(100001)
    require(len(raw)<=100000)
    obj=json.loads(raw,object_pairs_hook=unique)
    require(type(obj) is dict and set(obj)=={"problem","values"})
    require(type(obj["problem"]) is str and obj["problem"].strip())
    items=obj["values"]
    require(type(items) is dict and items)
    values={}
    for name,value in items.items():
        require(name.strip() and type(value) in (str,int) and value!="x")
        values[name]=poly(value)[0]
    return obj["problem"],values

def compare(left,right):
    problem,a=load(left)
    other,b=load(right)
    require(problem==other and a.keys()==b.keys())
    return {k:[str(a[k]),str(b[k])] for k in a if a[k]!=b[k]}

if __name__=="__main__":
    try:
        require(len(sys.argv)==3)
        result=compare(*sys.argv[1:])
    except (ValueError,ZeroDivisionError,TypeError,RecursionError,OSError) as exc:
        print("INVALID",exc,file=sys.stderr)
        sys.exit(2)
    print(json.dumps({"disagreements":result}))
    sys.exit(int(bool(result)))
