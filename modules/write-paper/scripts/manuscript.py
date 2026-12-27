"""Static checks of common literal LaTeX commands. Does not execute TeX."""
import json,re,sys
from collections import Counter
from pathlib import Path

def uncomment(text):
    for line in text.splitlines():
        for i,c in enumerate(line):
            if c=="%" and (i-len(line[:i].rstrip("\\")))%2==0:
                line=line[:i]
                break
        yield line

def audit(text,bibs=()):
    src="\n".join(uncomment(text))
    def commands(pattern):
        return [k.strip() for group in re.findall(
            r"\\(?:"+pattern+r")\*?\s*(?:\[[^]]*\]\s*){0,2}\{([^{}]*)\}",src)
                for k in group.split(",")]
    labels=Counter(commands("label"))
    entries=Counter(commands("bibitem"))
    for bib in bibs:
        entries.update(k.strip() for k in re.findall(
            r"(?im)^\s*@(?!comment\b|string\b|preamble\b)[a-z]+\s*[{(]\s*([^,\s]+)\s*,",bib))
    refs=set(commands("ref|eqref|pageref|autoref|cref|Cref"))
    cites=set(commands("cite|citep|citet|parencite|textcite|nocite"))-{"*"}
    stack=[]
    errors=[]
    for op,name in re.findall(r"\\(begin|end)\s*\{([^{}]+)\}",src):
        if op=="begin":stack.append(name)
        elif not stack or stack.pop()!=name:errors.append(name)
    return dict(missing_refs=sorted(refs-labels.keys()),missing_cites=sorted(cites-entries.keys()),
                duplicate_labels=sorted(k for k,n in labels.items() if n>1),
                duplicate_entries=sorted(k for k,n in entries.items() if n>1),
                environment_errors=errors+stack)

if __name__=="__main__":
    try:
        src,*bibs=[Path(p).read_text("utf-8-sig") for p in sys.argv[1:]]
        report=audit(src,bibs)
        print(json.dumps(report,ensure_ascii=False,indent=2))
        sys.exit(int(any(report.values())))
    except (OSError,ValueError) as exc:
        print("INVALID",exc,file=sys.stderr)
        sys.exit(2)
