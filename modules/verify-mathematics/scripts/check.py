"""Check exact Q[x] equalities or prefixes. No expression evaluation."""
from fractions import Fraction as Q
from pathlib import Path
import json
import re
import sys

def require(ok):
    if not ok:
        raise ValueError("invalid certificate or limit exceeded")

def poly(e, depth=0):
    require(depth <= 64)
    if e == "x":
        return [Q(0), Q(1)]
    if type(e) is int or isinstance(e, str):
        require(re.fullmatch(r"-?[0-9]{1,120}(/[0-9]{1,120})?", str(e)))
        return [Q(e)]
    require(type(e) is list and len(e)==3)
    op, left, right = e
    a = poly(left, depth+1)
    if op == "^":
        require(type(right) is int and 0 <= right <= 128)
        b = [Q(1)]
        for _ in range(right):
            b = multiply(a,b)
        return b
    b = poly(right, depth+1)
    if op == "*":
        return multiply(a,b)
    require(op in ("+", "-"))
    return bounded([(a[i] if i<len(a) else 0) +
                    (1 if op=="+" else -1)*(b[i] if i<len(b) else 0)
                    for i in range(max(len(a),len(b)))])

def bounded(a):
    require(all(max(v.numerator.bit_length(),v.denominator.bit_length())<=8192 for v in a))
    return a

def multiply(a,b):
    require(len(a)+len(b)<=258)
    out = [Q(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            out[i+j] += x*y
    return bounded(out)

def unique(pairs):
    obj=dict(pairs)
    require(len(obj)==len(pairs))
    return obj

def check(raw):
    require(len(raw)<=100000)
    rows=json.loads(raw,object_pairs_hook=unique)
    require(type(rows) is list and 0<len(rows)<=256)
    result={}
    for row in rows:
        require(isinstance(row,dict) and set(row)<={"id","lhs","rhs","through"})
        name=row["id"]
        require(type(name) is str and name.strip() and name not in result)
        limit=row.get("through",256)
        require(type(limit) is int and 0<=limit<=256)
        diff=poly(["-",row["lhs"],row["rhs"]])
        bad=next((i for i,x in enumerate(diff[:limit+1]) if x),None)
        result[name]=dict(scope=row.get("through","all"),ok=bad is None,
                          first=bad,delta=None if bad is None else str(diff[bad]))
    return result

if __name__=="__main__":
    try:
        require(len(sys.argv)==2)
        with Path(sys.argv[1]).open("rb") as f:
            result=check(f.read(100001))
    except (ValueError,KeyError,TypeError,ZeroDivisionError,OSError,RecursionError) as exc:
        print("INVALID",exc,file=sys.stderr)
        sys.exit(2)
    print(json.dumps(result))
    sys.exit(int(any(not item["ok"] for item in result.values())))
