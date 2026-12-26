import hashlib, subprocess, os, io, zipfile, json
from pathlib import Path
import numpy as np
from mpmath import mp
mp.dps=110
for k,i,name,digest in [[0,17916203781,"ubuntu-24.04-arm","557f4e9f9704e2419025910f3d41bca05056dc8c6592f840609095dc06080564"],[0,17915704720,"ubuntu-24.04","98d269c534099b66a5be430d58db7f05678d83c42ad652ec82c9066d77407646"],[1,17919545982,"ubuntu-24.04-arm-2","ac21d52831cedabe2354d4510a8e019c81cfb5b26dffdfa46d7e811609a8f1fc"],[1,17919441996,"ubuntu-24.04-0","80f4344f31e92afb0ed2c00b6e8a3de25bb1949d6dcafcd1a02d5594db4bb9ab"],[1,17919282012,"ubuntu-24.04-arm-0","454931114a621e953b7eb862bf27b1ce981fcef8949b644c5bb857f520350f90"],[1,17918879296,"ubuntu-24.04-1","cca45635f59606cadfa9902795aac72bf48ef70731b7b61549d4ac35434d06c2"],[1,17918743827,"ubuntu-24.04-arm-1","23fbae8ff7c1ae91be8b0317a81d96632375b0a4ccb38d7eb6c54996057cb496"],[1,17918149440,"ubuntu-24.04-2","04fe7afc457187339fd95bf9e250572a54f7ca577925efcf697dbf4e2e6b4ca9"],[2,17919022263,"ubuntu-24.04-local","ed1a538088bcaf8d09559c827a1d05bc2672aebd6af1496c1fac0d3e008375ad"],[2,17918713156,"ubuntu-24.04-arm-local","06b4cd16825e6587639023f0a5e9cc015f9659984e5af4a2e446e1c9ac2c5d45"],[3,17920176253,"replay","1b2df19d0d2558f80ce6a0545cb5c8ffe428ddf9041d14409a786f8a8d1c4963"],[3,17919387058,"selection","eef352e02a585d78c8bd95574fe617da85d10ebc04939331c43cac7d78571aa3"],[3,17919219845,"ubuntu-24.04-arm","c5a7d2f7ac6344470034874e2fb6cbeff5d48ef6409bd3963154deb9ac282836"],[3,17918748719,"ubuntu-24.04","8f4b96d90b90a607c3ffeca9eba49be651c8a0244cb4c6169e7eb48009b412b9"],[4,17920536020,"ubuntu-24.04","436f5c5f49c8f6ed496f773dba71e29f633840f2578508c381e259a18f332fec"],[4,17920116658,"ubuntu-24.04-arm","380fc45ec70f706fb03c22090abdd6182d507946acbc818cb9fdd0b450e61da7"],[5,17920795830,"ubuntu-24.04","7593f1df13c59fd7dc2aa7bad97511dc9d95a1e4cf18198f19630101085a42de"],[5,17920413206,"geometry","992650608c147fa73c2ccf1f72a2d2cbee480c03b01a9182ff18c1200555d896"],[5,17920213061,"ubuntu-24.04-arm","85e70fc12890620c95cff3a0a8118939c0d5dcb55b13ecb617fe9ec6b576dc17"],[6,17921302818,"public-interface","254614ae3307868cf893b092e3afbf4293863ce615fd51606a99188d31cd636e"],[7,17922257220,"ubuntu-24.04-arm","88367bdd5d4bca1fb060e8d399a5784efcf4570e900677812f35e12c7f9f26bb"],[7,17922137095,"ubuntu-24.04","6b5f6e00dbadbc41bfe4d66e743e6c106dd1f184f907e3f2874603b67a1825eb"],[8,17922745338,"candidate","342d53b4244f9e0d3ac704bd44ade76b75e8fc4f778e8ea8ead59eb7d6d108bf"]]:
    data=subprocess.check_output(['curl','-fsSL','--retry','3','-H','Authorization: Bearer '+os.environ['GH_TOKEN'],f'https://api.github.com/repos/metalogiclabs/demos/actions/artifacts/{i}/zip'])
    assert hashlib.sha256(data).hexdigest()==digest
    dest=Path(str(k))/name
    z=zipfile.ZipFile(io.BytesIO(data))
    print(i,name,z.namelist()[:6])
    for f in z.namelist():
        if f.endswith(('.json','.jsonl','.npz','.patch','.lean')): z.extract(f,dest)
assert Path('8/candidate/eclipse/crescent.patch' if Path('8/candidate/eclipse').exists() else '8/candidate/crescent.patch').read_bytes()==Path('eclipse/crescent.patch').read_bytes()
hosts=['ubuntu-24.04','ubuntu-24.04-arm']
for h in hosts:
    a,b=[np.load(f'0/{h}/{n}.npz') for n in ['first','repeat']]
    assert all(np.array_equal(a[k],b[k]) for k in a.files)
for run,case in [(0,'first'),(7,'stock')]+[(7,'fixed'+s) for s in ['-3','-2','-1','0','1','4','-base']]:
    a,b=[np.load(f'{run}/{h}/{case}.npz') for h in hosts]
    for key in ['sun','error']:
        assert len(a[key])==len(b[key])==3601
        assert np.where((a[key]!=0).any(1)!=(b[key]!=0).any(1))[0].tolist()==([2777] if case=='stock' else [])
    print(case,*[np.linalg.norm(a[k]-b[k],axis=1).max() for k in ['position','torque']])
    if case=='stock':
        r,v=a['position'][0],a['velocity'][0]
        mu=3.986004418e14
        p=np.linalg.norm(np.cross(r,v))**2/mu
        print('perigee',p/(1+np.linalg.norm(np.cross(v,np.cross(r,v))/mu-r/np.linalg.norm(r))))
rows=json.loads(Path('6/public-interface/results.json').read_text())
for row in rows:
    u,v=[[mp.mpf(x)-y for x,y in zip(row[k],row['sc'])] for k in ['sun','earth']]
    a,b=mp.asin(695000000/mp.norm(u)),mp.asin(mp.mpf('6378136.6')/mp.norm(v))
    c=2*mp.asin(mp.norm([x/mp.norm(u)-y/mp.norm(v) for x,y in zip(u,v)])/2)
    value=0
    if c>=a+b: value=1
    elif c>b-a:
        s=(a+b+c)/2
        t=mp.sqrt((s-a)*(s-b)*(s-c)/s)
        A,B=[2*mp.atan(t/(s-x)) for x in (b,a)]
        value=float((a*a*(mp.pi-A)-b*b*B+2*s*t)/(mp.pi*a*a))
    assert value==row['oracle']
    for isa in ['x86','arm','rv']: assert (row[isa+'-fixed']>0)==(value>0)
x,y=[np.array([r['light']>0 for r in rows if r['host']==h][-65:]) for h in hosts]
print('split',sum(x!=y),'shared dark',sum(~x&~y))
assert (sum(x!=y),sum(~x&~y))==(4,31)
