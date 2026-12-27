"""Create source, plugin, guide, report from the built checkout."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from shutil import copyfile
from build import ROOT,ARCHIVE
import sys

def pack(dest):
    dest.mkdir(exist_ok=True,parents=True)
    name=ARCHIVE.stem
    for src,suffix in [(ARCHIVE,'.zip'),(ROOT/'README.md','-guide.md'),(ROOT/'evals/report.md','-tests.md')]:
        copyfile(src,dest/(name+suffix))
    with ZipFile(dest/(name+'-source.zip'),'w',ZIP_DEFLATED) as z:
        for p in sorted(ROOT.rglob('*')):
            rel=p.relative_to(ROOT)
            if rel.parts[0] not in ('core','modules','evals','tools','README.md'): continue
            if not p.is_file() or '__pycache__' in rel.parts or p.suffix=='.pyc': continue
            z.write(p,'RDA/'+rel.as_posix())
    for suffix in ('.zip','-source.zip'):
        with ZipFile(dest/(name+suffix)) as z:
            assert z.testzip() is None
            print(name+suffix,len(z.namelist()))

if __name__=='__main__':
    pack(Path(sys.argv[1]))
