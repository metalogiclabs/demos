from pathlib import Path

import numpy as np

for offset in [None,-3,-2,-1,0,1,4]:
    a,b = [np.load(Path('runs')/host/f'case{offset}.npz') for host in ['ubuntu-24.04','ubuntu-24.04-arm']]
    for version in ['stock','fixed']:
        p,q = [np.any(d[version+'_error'],axis=1) for d in (a,b)]
        diff = np.flatnonzero(p!=q)
        peak = np.linalg.norm(a[version+'_motor']-b[version+'_motor'],axis=1).max()
        print(offset,version,'guidance differences',diff,'peak torque difference',peak)
        split = version=='stock' and offset in (-2,-1,0,4)
        assert list(diff)==([2777] if split else [])
        if version=='fixed':
            assert peak < 1e-8
