import json,random,math
from pathlib import Path
rng=random.Random(2387)
rows=[]
bad={}
for i in range(16):
    n=rng.randrange(7,16)
    a=rng.randrange(2,9)
    b=rng.randrange(-8,-1)
    ident=f"T{i:02}"
    lhs=["^",["+",a,["*",b,"x"]],n]
    rhs=0
    pos=rng.randrange(n+1)
    delta=rng.choice([-3,1,-1,2]) if i in (0,2,3,6,9,10,12,15) else 0
    for j in reversed(range(n+1)):
        rhs=["+",math.comb(n,j)*a**(n-j)*b**j+(delta if j==pos else 0),["*",rhs,"x"]]
    if delta: bad[ident]=[pos,-delta]
    rows.append(dict(id=ident,lhs=lhs,rhs=rhs))
if __name__=="__main__":
    Path(__file__).with_name("audit.json").write_text(json.dumps(rows),"utf8")
