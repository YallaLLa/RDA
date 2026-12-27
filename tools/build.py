"""Build a self-contained Codex marketplace. Python 3.10+, no dependencies."""
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent.parent
VERSION = "3.0.0-alpha.6"
DIST = ROOT / "dist"
PLUGIN = DIST / "rda"
ARCHIVE = ROOT / f"RDA-{VERSION}.zip"

def quote(value):
    return json.dumps(value, ensure_ascii=False)

def format_json(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"

def compile_files():
    catalog = json.loads((ROOT/"core/catalog.json").read_text("utf-8"))
    shared = (ROOT/"core/common.md").read_text("utf-8").strip()
    names = [row[0] for row in catalog]
    if len(set(names)) != len(names) or set(names) != {p.name for p in (ROOT/"modules").iterdir() if p.is_dir()}:
        raise ValueError("Duplicate or unregistered module")
    files = {
        ".agents/plugins/marketplace.json": format_json({"name":"rda-local", "plugins":[{
            "name":"rda","source":{"source":"local","path":"./rda"},
            "policy":{"installation":"AVAILABLE","authentication":"ON_INSTALL"},
            "category":"Productivity"}]}),
        "rda/plugin.json": format_json({"$schema":"https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            "name":"rda","version":VERSION, "description":"Research & Discovery Advisor | 数学科研、科研计算与学术论文"})}
    for name,title,desc,short,prompt in catalog:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*",name) or len(name)>64 or not 0<len(desc)<=1024:
            raise ValueError(name)
        src = ROOT/"modules"/name
        prefix = f"rda/skills/{name}/"
        body = (src/"instructions.md").read_text("utf-8").strip()
        text = f"---\nname: {name}\ndescription: {quote(desc)}\n---\n\n{body}\n\n{shared}\n"
        if len(text.encode()) >= 8000 or "[TODO" in text:
            raise ValueError(f"{name}: body size or placeholder")
        refs = {p.relative_to(src).as_posix(): p.read_text("utf-8") for p in (src/"references").rglob("*.md")}
        scripts = {p.relative_to(src).as_posix(): p.read_text("utf-8") for p in (src/"scripts").rglob("*.py")}
        if set(re.findall(r"\]\(([^)]+)\)",text)) != set(refs):
            raise ValueError(f"{name}: broken or unused references")
        links = {url for ref in refs.values() for url in re.findall(r"\]\(([^)]+)\)",ref)}
        if links != {"../"+k for k in scripts}:
            raise ValueError(f"{name}: broken or unused script")
        files.update({prefix+k:v for k,v in scripts.items()})
        files[prefix+"SKILL.md"] = text
        files[prefix+"agents/openai.yaml"] = (
            f"interface:\n  display_name: {quote('RDA · '+title)}\n  short_description: {quote(short)}\n"
            f"  default_prompt: {quote('请使用 $rda:'+name+' '+prompt)}\npolicy:\n  allow_implicit_invocation: true\n")
        files.update({prefix+k:v for k,v in refs.items()})
    return files

def build():
    files = compile_files()
    for rel,data in files.items():
        p = DIST/rel
        if DIST.resolve().parent != ROOT or not p.resolve().is_relative_to(DIST.resolve()):
            raise ValueError(p)
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_bytes(data.encode())
    with ZipFile(ARCHIVE,"w") as z:
        for rel in sorted(files):
            z.writestr(ZipInfo(rel),files[rel].encode(),compress_type=ZIP_DEFLATED)
    print(ARCHIVE.name, len(files), "files")
if __name__ == "__main__":
    build()



