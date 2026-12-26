import numpy as np
from pathlib import Path
dirs=sorted(Path('results').glob('ubuntu*'))
a,b=[np.load(d/'first.npz') for d in dirs]
for d in dirs:
    u,v=[np.load(d/(k+'.npz')) for k in ['first','repeat']]
    print(d,'cold differences',[k for k in u if not np.array_equal(u[k],v[k])])
for k in a:
    v=np.abs(a[k]-b[k]).reshape(len(a[k]),-1).max(axis=1)
    print(k,'first',np.where(v>0)[0][:1],'max',v.max(),'at',v.argmax(),'final',v[-1])
for r in [a,b]:
    for k in ['illumination','sun','error']:
        active=np.any(r[k].reshape(3601,-1)!=0,axis=1)
        print(k,np.where(active[1:]!=active[:-1])[0][:15]+1)
def quat(m):
    q=(m*m).sum(axis=1,keepdims=True)
    return np.hstack([1-q,2*m])/(1+q)
x,y=map(lambda r:quat(r['attitude']),[a,b])
angle=4*np.arcsin(np.minimum(np.linalg.norm(x-y,axis=1),np.linalg.norm(x+y,axis=1))/2)
print('angle rad',angle.max(),angle.argmax(),angle[-1])
print('position m',np.linalg.norm(a['position']-b['position'],axis=1).max())
