from pathlib import Path
import math
raw=Path('serial.log').read_text()
inputs=Path('inputs').read_text().splitlines()
for mode in ['original','repaired']:
    rows=raw.split('BEGIN '+mode+'\n')[1].split('END '+mode)[0].splitlines()
    assert len(rows)==len(inputs), (len(rows),len(inputs))
    bits=[]
    mismatches=[]
    for i,(line,row) in enumerate(zip(inputs,rows)):
        x,y,z=map(float.fromhex,line.split())
        norm,rate,*sigma=map(float.fromhex,row.split())
        ref=math.sqrt(x*x+y*y+z*z)
        assert all(map(math.isfinite,[norm,rate,*sigma]))
        search=rate==.1
        if search: assert sigma==[0.,0.,0.]
        if mode=="repaired": assert (rate==.1)==(ref<=.1)
        if not search: assert any(sigma)
        if mode=='original': assert search==(norm<=.1)
        if search!=(ref<=.1): mismatches.append(i)
        bits.append('1' if search else '0')
    print(mode,len(rows),len(mismatches))
    for i in mismatches[:2]: print(i,inputs[i],rows[i])
    Path(mode+'.bits').write_text(''.join(bits))
    if mode=='repaired': assert not mismatches
def messages(mode):
    return [row.split()[1:] for row in raw.split('BEGIN '+mode+'\n')[1].split('END '+mode)[0].splitlines()]
for a,b in zip(messages('original'),messages('repaired')):
    if a[0]==b[0]:
        assert a==b
