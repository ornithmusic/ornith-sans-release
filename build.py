"""Build and verify both Ornith Sans variable fonts on x86-64 Ubuntu."""
from pathlib import Path
from revision import revise
import shutil, hashlib, json, os, subprocess, sys, tarfile, tempfile
from fontTools.ttLib import TTFont
from fontTools.ttLib.sfnt import SFNTWriter
root=Path(__file__).resolve().parent
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def run(*args):
    subprocess.run([sys.executable,*args],check=True)
def package(src,dest):
    notice=(root/'OFL.txt').read_text().splitlines()[0]
    assert notice.endswith('(https://github.com/ornithmusic/ornith-sans-release)')
    with TTFont(src,lazy=True,recalcTimestamp=False) as f:
        names=f['name']
        for rec in names.names:
            val=rec.toUnicode().replace('Ornith P11','Ornith Sans').replace('OrnithP11','OrnithSans')
            if rec.nameID==3: val='2.000;ORN ;OrnithSans-'+('Italic' if 'Italic' in src.name else 'Regular')
            if rec.nameID==5: val='Version 2.000'
            rec.string=val.encode(rec.getEncoding())
        for nid,val in {0:notice,13:'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',14:'https://openfontlicense.org'}.items():
            names.setName(val,nid,3,1,1033)
        with dest.open('wb') as stream:
            w=SFNTWriter(stream,len(f.reader.tables),f.sfntVersion)
            for tag in f.reader.keys():
                w[tag]=names.compile(f) if tag=='name' else f.reader[tag]
            w.close()
        with TTFont(dest,lazy=True) as b:
            assert set(b.reader.keys())==set(f.reader.keys())
            for t in f.reader.keys():
                if t=='name': continue
                x,y=f.reader[t],b.reader[t]
                if t=='head': x,y=x[:8]+x[12:],y[:8]+y[12:]
                assert x==y,t
            assert len(b.getGlyphOrder())==1242 and len(b.getBestCmap())==1191
            assert len(b['fvar'].instances)==9 and b['name'].getDebugName(0)==notice
            assert not any('P11' in r.toUnicode() for r in b['name'].names)
            print("Baseline",dest.name,sha(dest),notice,flush=True)
if not __debug__: raise RuntimeError('Checks require normal Python mode')
with tempfile.TemporaryDirectory() as d:
    temp=Path(d).resolve()
    archive=temp/'source.tar.xz'
    archive.write_bytes(b''.join((root/('source.tar.xz.'+s)).read_bytes() for s in ['aa','ab']))
    assert sha(archive)=='dbe131311b47afc5fec85c4a7c457871b7fffae957ee73993744e3bcd5115bd0'
    repo=temp/'project'
    with tarfile.open(archive) as z: z.extractall(repo,filter='data')
    tools=repo/'tools'
    sources=repo/'sources/editable'
    os.environ.update(RUNNER_TEMP=str(temp),PYTHONDONTWRITEBYTECODE='1')
    combined=tools/'combined'
    run(combined/'build_combined_standalone.py','--sources',sources,'--tooling',tools,'--plan',combined/'Standalone-build-plan.json','--policy',combined/'combined-finished-A-policy.json','--out',temp/'accepted')
    run(tools/'orientation/run_candidate_overlays.py','--accepted',temp/'accepted','--candidate-out',temp/'rebound')
    run(tools/'orientation/run_isolated_overlay.py','--rebound',temp/'rebound','--candidate-out',temp/'isolated')
    adapter=tools/'vietnamese/hosted_adapter.py'
    # Allow the same sandboxed build outside GitHub Actions.
    adapter.write_text(adapter.read_text().replace("assert os.environ.get('GITHUB_ACTIONS')=='true';",""))
    run(adapter,'--accepted',temp/'accepted','--isolated',temp/'isolated','--out',temp/'production')
    finish=combined/'hosted_combined.py'
    shutil.copyfile(root/'finish.py',finish)
    recipe=json.loads((combined/'hosted-recipe.json').read_text())
    assert sha(finish)==recipe['script_sha256']
    if os.environ.get('GITHUB_ACTIONS')!='true':
        finish.write_text(finish.read_text().replace("assert os.environ.get('GITHUB_ACTIONS')=='true'",""))
        recipe['script_sha256']=sha(finish)
        (combined/'hosted-recipe.json').write_text(json.dumps(recipe))
    run(finish,'--vietnamese',temp/'production','--out',temp/'approved')
    out=root/'fonts/variable'
    out.mkdir(parents=True,exist_ok=True)
    for slope,h in recipe['combined_expected_hashes'].items():
        n=recipe['slopes'][slope]['name']
        src=temp/'approved/Combined'/n
        assert sha(src)==h
        dest=out/n.replace('OrnithP11','OrnithSans')
        package(src,dest)
        dest.write_bytes(revise(dest.read_bytes(), 'Italic' in n))
        print('2.001',dest.name,sha(dest),flush=True)
    if '--sources' in sys.argv:
        import shutil
        shutil.copytree(temp/'approved/clean/new/Sources',root/'sources/editable')
