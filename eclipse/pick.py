import json
from pathlib import Path
def read(isa,axis):
    path=Path('trials')/('ubuntu-24.04'+isa+'-'+str(axis))/'trials.jsonl'
    rows=[json.loads(r) for r in path.read_text().splitlines()]
    if axis==1:
        local=path.parent.with_name('ubuntu-24.04'+isa+'-local')/'trials.jsonl'
        sweep=[json.loads(r) for r in local.read_text().splitlines()]
        assert sweep[0]['vx']==rows[0]['vx']
        assert [r['vx'] for r in sweep[1:]]==[-4159.460816636232+i*2**-40 for i in range(-32,33)]
        rows.extend(sweep)
    assert rows[0]['dv']==0
    for row in rows:
        assert row['vx']==rows[0]['vx']+row['dv']
        assert (row['sun']>0)==(row['error']>0)
    assert len({r['vx'] for r in rows})==len({(r['vx'],r['error']) for r in rows})
    return {r['vx']:r for r in rows},rows[0]['vx']
paired=[]
for axis in range(3):
    a,base=read('',axis)
    b,other=read('-arm',axis)
    assert base==other
    for v in a.keys() & b.keys():
        x,y=a[v],b[v]
        assert x['radius']>6700000 and y['radius']>6700000
        ticks=abs(v-base)*2**44
        assert ticks==int(ticks)
        paired.append((int(ticks),axis,x['dv'],v,x['error']>0,y['error']>0))
paired.sort()
print('unique paired controls by axis',len(paired))
hits=[row for row in paired if row[-1]!=row[-2]]
print('hits',hits)
assert hits
n,axis,dv,v,x,y=hits[0]
print('selected',axis,dv,v,x,y,'ticks',n)
assert n>0
Path('selected.json').write_text(json.dumps(hits[0]))
Path('paired.json').write_text(json.dumps(paired))
def term(r):
    return '⟨%d,%s,%s⟩'%(r[0],str(r[-2]).lower(),str(r[-1]).lower())
src=Path('eclipse/Minimum.lean').read_text()
src+='\nset_option maxRecDepth 10000\nset_option maxHeartbeats 4000000\n'
src+='def measured : List Probe := ['+',\n'.join(map(term,paired))+']\n'
src+=f'def best : Probe := {term(hits[0])}\n'
src+='theorem attained : best ∈ measured := by decide\n#print axioms attained\n'
src+='theorem minimum : best.x86 ≠ best.arm ∧ (∀ p ∈ measured, p.x86 ≠ p.arm → best.ticks ≤ p.ticks) := by\n  exact ⟨by decide, bound_sound measured best.ticks (by decide)⟩\n#print axioms minimum\n'
window=[r for r in paired if r[1]==1 and abs(r[0]-16377865641984)<=512]
assert len(window)==65
print('local offsets with disagreement',[(r[0]-16377865641984)//16 for r in window if r[-2]!=r[-1]])
src+='def window : List Probe := ['+',\n'.join(map(term,window))+']\n'
src+='theorem coverage : window.map Probe.ticks = (List.range 65).map (fun i => 16377865641472 + 16*i) := by decide\n'
src+='theorem local_minimum : best ∈ window ∧ (∀ p ∈ window, p.x86 ≠ p.arm → best.ticks ≤ p.ticks) := by\n  exact ⟨by decide, bound_sound window best.ticks (by decide)⟩\n#print axioms coverage\n#print axioms local_minimum\n'
Path('Certificate.lean').write_text(src)
