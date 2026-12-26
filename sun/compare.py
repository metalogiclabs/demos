from pathlib import Path
paths=sorted(Path('runs').glob('*'))
assert len(paths)==5
assert len({(p/'inputs').read_bytes() for p in paths})==1
def read(p,m): return (p/(m+'.bits')).read_text()
ref=read(paths[-1],'repaired')
assert len(ref)==26104
for p in paths:
    assert read(p,'repaired')==ref
    b=read(p,'original')
    print(p,sum(x!=y for x,y in zip(b,ref)))
    assert len(b)==len(ref)
assert len({read(p,'original') for p in paths})>1

# Independent integer rounding and comparison at the midpoint following 0.1.
def rnd(n):
    step=1<<max(0,n.bit_length()-53)
    q,r=divmod(n,step)
    return (q+int(2*r>step or (2*r==step and q%2==1)))*step
def units(s):
    a,b=float.fromhex(s).as_integer_ratio()
    assert 2**80%b==0
    return a*(2**80//b)
limit=(units('0x1.999999999999ap-4')+2**23)**2
oracle=[]
for line in (paths[0]/'inputs').read_text().splitlines():
    x,y,z=(units(v)**2 for v in line.split())
    oracle.append('1' if rnd(rnd(rnd(x)+rnd(y))+rnd(z))<=limit else '0')
assert ''.join(oracle)==ref
for p in paths:
    b=read(p,'original')
    flipped=[i for i in range(len(ref)) if b[i]!=ref[i]]
    print(p,'search to track',sum(ref[i]=='1' for i in flipped),'track to search',sum(ref[i]=='0' for i in flipped))
    print('witness index 10',b[10],ref[10])
    assert (len(flipped)==0)==p.name.endswith('x86-64')
    assert not any(20979 <= i < 20984 or (i>=20984 and (i-20984)%5>=3) for i in flipped)
    print("holdout differences",sum(i>=20984 for i in flipped))
assert read(Path('runs/native-x86-64'),'original')==read(Path('runs/qemux86-64'),'original')
assert read(Path('runs/native-arm64'),'original')==read(Path('runs/qemuarm64'),'original')
for p in paths:
    s=(p/'serial.log').read_text()
    for mode in ['original','repaired']:
        row=s.split('BEGIN '+mode+'\n')[1].splitlines()[10]
        print(p,mode,'witness',row)
