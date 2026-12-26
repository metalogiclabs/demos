from pathlib import Path
import math,subprocess,random,ctypes
from mpmath import mp
mp.dps=100
src=Path("b/src/simulation/environment/eclipse/eclipse.cpp")
code='#include <cmath>\n#include <algorithm>\n'
for name,patch in [('stock',None),('candidate','visible'),('guarded','guard')]:
    if patch: subprocess.run(['git','-C','b','apply',f'../eclipse/{patch}.patch'],check=True)
    raw=src.read_text()
    if patch: subprocess.run(['git','-C','b','restore',str(src)[2:]],check=True)
    if name=='stock': code+=raw[raw.index('double circularSegmentFactor'):raw.index('} // namespace')]
    code+='\nextern "C" double '+name+'(double a,double b,double c){double area=0,illuminationFraction=1;\n'+raw[raw.index('    // The order of these conditionals'):raw.index('\n}',raw.index('    // The order of these conditionals'))+2]
Path('audit.cpp').write_text(code)
subprocess.run(['g++','-O3','-std=c++17','-shared','-fPIC','audit.cpp','-o','angles.so'],check=True)
lib=ctypes.CDLL('./angles.so')
fs=[lib.stock,lib.candidate,lib.guarded]
for f in fs:
    f.restype=ctypes.c_double
    f.argtypes=[ctypes.c_double]*3
def ref(a,b,c):
    a,b,c=map(mp.mpf,(a,b,c))
    if c<=abs(a-b): return float(max(0,1-(b/a)**2))
    if c>=a+b: return 1.
    x=(a*a+c*c-b*b)/(2*c)
    return float((a*a*mp.acos(-x/a)-b*b*mp.acos((c-x)/b)+c*mp.sqrt(a*a-x*x))/(mp.pi*a*a))
def adj(t): return math.nextafter(t,0),t,math.nextafter(t,math.inf)
cases={(0.5,0.5000000000000001,1.8318679906315082e-16)}
for a in [1e-9,0.0046,0.5,1.]:
    for b in [*adj(a),*adj(2*a),a/2,1.18,1e-9]:
        if b>math.pi/2:continue
        for c in [0,abs(b-a),b+a,math.sqrt(abs(b*b-a*a)),max(a,b),*[abs(a-b)+2*min(a,b)*2**-i for i in range(1,55)]]:
            for d in adj(c): cases.add((a,b,d))
rng=random.Random(2777)
for i in range(5000):
    a,b=[10**rng.uniform(-8,0) for _ in range(2)]
    cases.add((a,b,rng.uniform(abs(a-b),a+b)))
lost=[0]*3
new=[0]*3
peak=[0]*3
changed=0
for args in sorted(cases):
    truth=ref(*args)
    v=[f(*args) for f in fs]
    if v[0]!=v[2]:changed+=1
    for i,x in enumerate(v):
        assert 0<=x<=1
        peak[i]=max(peak[i],abs(x-truth))
        if (x>0)!=(truth>0):
            lost[i]+=1
            if (v[0]>0)==(truth>0):
                if new[i]<2:print('regression',i,args,truth,v)
                new[i]+=1
print(len(cases),changed,lost,new,peak)
assert new[2]==0
