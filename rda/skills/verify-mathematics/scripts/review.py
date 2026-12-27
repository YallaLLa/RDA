"""Freeze standalone definitions before drafting. Record two separate submissions."""
import json,hashlib,sys
from pathlib import Path
from check import require,unique

def read(p):
    b=Path(p).read_bytes()
    require(0<len(b)<=2000000)
    return b

def digest(b):
    return hashlib.sha256(b).hexdigest()

def freeze(problem,target):
    raw=read(problem)
    require(raw.decode("utf-8-sig").strip())
    root=Path(target)
    root.mkdir(exist_ok=False)
    (root/"problem.txt").write_bytes(raw)
    (root/"manifest.json").write_text(json.dumps({"definition":digest(raw)}),"utf8")
    return digest(raw)

def record(target,role,label,path):
    root=Path(target)
    meta=json.loads(read(root/"manifest.json"),object_pairs_hook=unique)
    require(digest(read(root/"problem.txt"))==meta["definition"])
    require(role in ("author","reviewer") and label.strip())
    other=root/("author.json" if role=="reviewer" else "reviewer.json")
    if other.exists():
        old=json.loads(read(other),object_pairs_hook=unique)
        require(old["label"]!=label and old["definition"]==meta["definition"])
        require(old["answer"]==digest(read(other.with_suffix(".txt"))))
    raw=read(path)
    require(raw.decode("utf-8-sig").strip())
    meta.update(label=label,answer=digest(raw))
    with (root/(role+".txt")).open("xb") as f:f.write(raw)
    with (root/(role+".json")).open("x",encoding="utf8") as f: json.dump(meta,f)
    return meta

if __name__=="__main__":
    try:
        args=sys.argv[1:]
        require(args and args[0] in ("freeze","record"))
        print(json.dumps((freeze if args[0]=="freeze" else record)(*args[1:])))
    except Exception as ex:
        print("INVALID",type(ex).__name__,str(ex)[:160],file=sys.stderr)
        sys.exit(2)
