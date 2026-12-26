import numpy as np, ast,subprocess
from pathlib import Path
tree=ast.parse(Path('../b/examples/BskSim/models/BSK_Fsw.py').read_text())
config=next(ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='nHat_B_vec' and n.lineno>=next(m.lineno for m in ast.walk(tree) if isinstance(m,ast.FunctionDef) and m.name=='SetCSSWlsEst'))
assert len(config)==8
for p in sorted(Path('.').glob('*.npz')):
    d=np.load(p)
    with open('in','w') as f:
        np.savetxt(f,config,fmt='%.17g')
        np.savetxt(f,np.c_[d['css'],d['rate']],fmt='%.17g')
    values={}
    for arch,cmd in [('x86',['./x86/replay']),('arm',['qemu-aarch64','./arm/replay']),('rv',['qemu-riscv64','./rv/replay'])]:
        raw=subprocess.check_output(cmd,stdin=open('in')).decode()
        v=np.array([[float.fromhex(x) for x in l.split()] for l in raw.splitlines()])
        assert v.shape==(3601,6) and np.isfinite(v).all()
        values[arch]=v
        diff=abs(v[:-1]-np.c_[d['sun'],d['error']][1:])
        print(p,arch,'peak vs next recorded sample',diff.max(axis=0))
        assert np.array_equal(np.any(v[:-1,:3]!=0,axis=1),np.any(d['sun'][1:]!=0,axis=1))
        guidance=np.any(v[:-1,3:]!=0,axis=1)
        print(p,arch,'guidance at exit',guidance[2776],v[2776])
        assert np.array_equal(guidance,np.any(d['error'][1:]!=0,axis=1))
    np.savez(str(p)+'.replay',**values)
