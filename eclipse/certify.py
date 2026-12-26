"""Build two independent traces from native recordings, encode as exact run lengths."""
from pathlib import Path
import numpy as np
import itertools
paths=sorted(Path('results').glob('ubuntu*'))
assert len(paths)==2
src=Path('Agreement.lean').read_text()
for i,p in enumerate(paths):
    a=np.load(p/'first.npz')
    b=np.load(p/'repeat.npz')
    c=np.load(Path('check')/p.name/'extra.npz')
    d=np.load(Path('check')/p.name/'stock.npz')
    for k in a:
        assert np.array_equal(a[k],b[k]) and np.array_equal(a[k],c[k])
    for k in d: assert np.array_equal(c[k],d[k])
    assert np.array_equal(c['time'],np.arange(3601)*10**9)
    def observations(j):
        light=c['illumination'][j]
        assert 0<=light<=1
        yield int(light>0)+int(light==1)
        yield from (c['css'][j]>0)
        yield any(c['sun'][j]!=0)
        yield any(c['error'][j]!=0)
        for k in ('torque','wheel','rate'):
            yield from np.sign(c[k][j])+1
    codes=[sum(int(x)*3**k for k,x in enumerate(observations(j))) for j in range(3601)]
    runs=[(x,len(list(v))) for x,v in itertools.groupby(codes)]
    print(p,len(runs),'runs')
    src+='\ndef trace'+str(i)+' : List (Nat × Nat) := '+str(runs)+'\n'
src+="""
theorem exact_observations : trace0 = trace1 := by rfl
theorem no_edits : cost trace0 trace1 = 0 := by
  rw [exact_observations]
  simp [cost]
#print axioms exact_observations
#print axioms no_edits
"""
Path('Checked.lean').write_text(src)
for i,p in enumerate(paths):
    r=np.load(Path('replay')/(p.name+'.npz.replay.npz'))
    native=np.load(p/'first.npz')
    assert np.array_equal(r['x86'][:-1],np.c_[native['sun'],native['error']][1:])
    assert np.array_equal(r['rv'],r['arm'])
    assert np.array_equal(np.sign(r['rv']),np.sign(r['x86']))
    for j,k in enumerate(('x86','arm','rv')):
        assert r[k].shape==(3601,6) and np.isfinite(r[k]).all()
        signature=[sum(int(x)*3**l for l,x in enumerate(v)) for v in np.sign(r[k])+1]
        seq=[(x,len(list(v))) for x,v in itertools.groupby(signature)]
        src+=f'\ndef replay{i}{j} : List (Nat × Nat) := '+str(seq)+'\n'
    src+=f'theorem signs{i} : replay{i}0 = replay{i}1 ∧ replay{i}1 = replay{i}2 := ⟨rfl,rfl⟩\n#print axioms signs{i}\n'
Path('Checked.lean').write_text(src)
