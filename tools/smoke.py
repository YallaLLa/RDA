"""Exercise a real local install and capture only skill markers at a loopback stub."""
import http.server
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import zipfile

from build import ARCHIVE, compile_files

def main():
    cli = shutil.which("codex")
    if not cli:
        raise RuntimeError("Codex CLI not found")
    files = compile_files()
    names = [k.split("/")[2] for k in files if k.endswith("/SKILL.md")]
    root = Path(tempfile.mkdtemp(prefix="rda-smoke-")).resolve()
    home, market, project = root/"home", root/"market", root/"project"
    home.mkdir()
    project.mkdir()
    with zipfile.ZipFile(ARCHIVE) as z:
        if set(z.namelist()) != set(files) or any(z.read(k)!=v.encode() for k,v in files.items()):
            raise ValueError("Rebuild archive before smoke test")
        z.extractall(market)
    env = {k:os.environ[k] for k in ["PATH","SYSTEMROOT","WINDIR","TEMP","TMP","COMSPEC","PATHEXT","PROGRAMFILES","PROGRAMDATA","LANG"] if k in os.environ}
    env.update(HOME=str(root),USERPROFILE=str(root),CODEX_HOME=str(home),NO_PROXY="127.0.0.1",NO_COLOR="1",
               LOCALAPPDATA=str(root/"local"),APPDATA=str(root/"roaming"),XDG_CONFIG_HOME=str(root/"xdg"))
    def run(*args, fail=True):
        p = subprocess.run([cli,*args], env=env, cwd=project, input="", capture_output=True,
                           encoding="utf-8", errors="replace", timeout=105)
        if fail and p.returncode:
            raise RuntimeError(str(args) + (p.stderr + p.stdout)[-900:])
        return p
    observations = []
    class Capture(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            raw = self.rfile.read(int(self.headers["Content-Length"]))
            body = json.dumps(json.loads(raw).get('input',[]),ensure_ascii=False)
            hits = {n:body.count(files[f"rda/skills/{n}/SKILL.md"].split("---\n\n")[1].splitlines()[0])
                    for n in names}
            entries = [n for n in names if 'rda:'+n in body]
            observations.append((hits,entries,body.count("拟合或有限样本也不能代替一般证明")))
            self.send_error(400, "Local probe complete")
        def log_message(self,*args): pass
    server=http.server.HTTPServer(("127.0.0.1",0), Capture)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    print(run("--version").stdout.strip(),flush=True)
    (home/"config.toml").write_text(
        f'model_provider="probe"\nmodel="gpt-5.4"\n[model_providers.probe]\nname="probe"\n'
        f'base_url="http://127.0.0.1:{server.server_port}/v1"\nwire_api="responses"\n'
        'request_max_retries=0\nstream_max_retries=0\n',encoding='utf-8')
    def probe(text):
        before=len(observations)
        p=run("exec","--ephemeral","--skip-git-repo-check","--sandbox","read-only",text,fail=False)
        if len(observations)!=before+1:
            raise RuntimeError(p.stderr[-700:])
        result=observations[-1]
        print(text,result,flush=True)
        return result
    print(run("plugin","marketplace","add",str(market),"--json").stdout[:350],flush=True)
    install=json.loads(run("plugin","add","rda@rda-local","--json").stdout)
    print(install["pluginId"], install["version"],flush=True)
    cached=Path(install["installedPath"]).resolve()
    if not cached.is_relative_to(home):
        raise RuntimeError("Unexpected installation path")
    for f,s in files.items():
        if f.startswith("rda/") and (cached/f[4:]).read_bytes()!=s.encode():
            raise ValueError(f"Cache mismatch: {f}")
    listed=probe("hello")
    probe("$write-paper")
    probe("$rda")
    examples = {}
    for n in names:
        yaml_text = files[f"rda/skills/{n}/agents/openai.yaml"]
        examples[n] = probe(json.loads(yaml_text.split("default_prompt: ")[1].splitlines()[0]))
    direct=probe("$rda:review-paper")
    combo=probe("$rda:write-paper $rda:scientific-computing")
    reverse=probe("$rda:scientific-computing $rda:write-paper")
    all_skills=probe(" ".join("$rda:"+n for n in names))
    run("plugin","remove","rda@rda-local","--json")
    removed=probe("hello")
    server.shutdown()
    server.server_close()
    def check(result, expected):
        hits,_,tails=result
        if hits!={n:int(n in expected) for n in names} or tails!=len(expected):
            raise ValueError(f"Expected {expected}, got {result}")
    check(listed,[])
    if len(listed[1])!=len(names) or removed[1]:
        raise ValueError("Unexpected catalog")
    check(direct,["review-paper"])
    for n, example in examples.items():
        check(example,[n])
    for result in [combo,reverse]:
        check(result,["write-paper","scientific-computing"])
    check(all_skills,names)
    print("PASS isolated install, discovery, injection and removal")
    print("Sandbox:",root)

if __name__=="__main__":
    main()


