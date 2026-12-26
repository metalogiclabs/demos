from pathlib import Path
paths=sorted(Path('runs').glob('*'))
assert len(paths)==3
assert len({(p/'inputs').read_bytes() for p in paths})==1
def read(p,m): return (p/(m+'.bits')).read_text()
ref=read(paths[-1],'repaired')
assert len(ref)==20984
for p in paths:
    assert read(p,'repaired')==ref
    b=read(p,'original')
    print(p,sum(x!=y for x,y in zip(b,ref)))
    assert len(b)==len(ref)
assert len({read(p,'original') for p in paths})>1
