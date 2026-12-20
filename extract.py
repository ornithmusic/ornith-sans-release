"""Expand the current editable masters without building the comparison fonts."""
from pathlib import Path
from hashlib import sha256
import io, json, tarfile, zipfile
root=Path(__file__).resolve().parent
dest=root/'sources/editable'
if dest.exists():
    raise SystemExit('Move the existing source directory aside before extracting.')
data=b''.join((root/('source.tar.xz.'+s)).read_bytes() for s in ('aa','ab'))
assert sha256(data).hexdigest()=='dbe131311b47afc5fec85c4a7c457871b7fffae957ee73993744e3bcd5115bd0'
masters={}
parts=[]
with tarfile.open(fileobj=io.BytesIO(data)) as t:
    for item in t:
        if item.name=="tools/combined/source-delta.zip": delta=t.extractfile(item).read()
        if item.name.startswith('sources/editable/'):
            masters[item.name.removeprefix('sources/editable/')]=t.extractfile(item).read()
        elif item.name.startswith('tools/vietnamese/flattened_source_patch-'):
            parts.append(t.extractfile(item).read())
with zipfile.ZipFile(io.BytesIO(b''.join(parts))) as z:
    changes=json.loads(z.read('Vietnamese-Flattened-Draft-Patch-Manifest.json'))['changes']
    for name,item in changes.items():
        assert (sha256(masters[name]).hexdigest() if name in masters else None)==item['before_sha256']
        masters[name]=z.read('Vietnamese-Flattened-Source-Patch/'+name)
        assert sha256(masters[name]).hexdigest()==item['after_sha256']
with zipfile.ZipFile(io.BytesIO(delta)) as z:
    changes=json.loads(z.read('Eth-Source-Delta-Manifest.json'))['changed']
    assert len(changes)==26
    for name,item in changes.items():
        assert sha256(masters[name]).hexdigest()==item['before_sha256']
        masters[name]=z.read('Sources/'+name)
        assert sha256(masters[name]).hexdigest()==item['after_sha256']
seal=sha256(''.join(k+'\0'+sha256(masters[k]).hexdigest()+'\n' for k in sorted(masters)).encode()).hexdigest()
assert len(masters)==32347 and seal=='bc390d0cfd41425737403ab316c563b0f0b042627c6c22bc4750d8ac85608d08'
for name,content in masters.items():
    assert not Path(name).is_absolute() and '..' not in Path(name).parts
    path=dest/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(content)
print(len(masters),seal)
