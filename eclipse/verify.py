import json
from pathlib import Path

import numpy as np


def load(architecture, case):
    data = dict(np.load(Path('runs') / architecture / (case + '.npz')))
    assert all(np.isfinite(x).all() for x in data.values())
    assert np.array_equal(data['time'], np.arange(3601) * 10**9)
    assert np.linalg.norm(data['position'], axis=1).min() > 6700000
    return data


def quaternion(sigma):
    square = np.sum(sigma**2, axis=1, keepdims=True)
    return np.hstack((1 - square, 2 * sigma)) / (1 + square)


def norm(x):
    return np.linalg.norm(x, axis=1)


ticks, axis, dv, velocity, left, right = json.load(open('selected.json'))
hosts = ['ubuntu-24.04', 'ubuntu-24.04-arm']
initial = ['position', 'velocity', 'rate', 'attitude', 'wheel']
for case in ['base', 'near', 'far', 'reverse', 'hit']:
    a, b = [load(host, case) for host in hosts]
    for key in initial:
        assert np.array_equal(a[key][0], b[key][0]), key
    if case == 'base':
        base = a
    if case == 'hit':
        for host, run in zip(hosts, (a, b)):
            repeat = load(host, 'cold')
            assert all(np.array_equal(run[k], repeat[k]) for k in run)
        for key in initial:
            expected = base[key][0].copy()
            if key == 'velocity':
                assert abs(velocity - expected[axis]) * 2**44 == ticks
                expected[axis] = velocity
            assert np.array_equal(expected, a[key][0])
        r, v = a['position'][0], a['velocity'][0]
        mu = 3.9860044e14
        h = np.cross(r, v)
        e = np.linalg.norm(np.cross(v, h)/mu - r/np.linalg.norm(r))
        perigee = h @ h / (mu * (1 + e))
        print('initial', r, v, 'eccentricity', e, 'perigee m', perigee)
        assert e < 1 and perigee > 6700000
    if case != 'base':
        offset = {'near': -1, 'far': 3, 'reverse': 2, 'hit': 0}[case]
        assert a['velocity'][0,axis] == velocity + offset*2**-40
    x, y = [quaternion(d['attitude']) for d in (a, b)]
    angles = 4*np.arcsin(np.minimum(norm(x-y), norm(x+y))/2)
    print(case, 'peak attitude deg', np.degrees(angles.max()))
    for key in ['position', 'velocity', 'torque', 'wheel']:
        delta = norm(a[key]-b[key])
        print(key, 'peak', delta.max(), 'time', delta.argmax())
    for key in ['sun', 'error']:
        p, q = [norm(d[key]) > 0 for d in (a, b)]
        different = np.flatnonzero(p != q)
        print(key, 'disagreements', different)
        if case == 'hit':
            assert (p[2777], q[2777]) == (left, right) and left != right
        elif case == 'reverse':
            assert (p[2777], q[2777]) == (right, left)
        else:
            assert not different.size
    for d in (a, b):
        print('light', d['illumination'][2776], 'error', d['error'][2777],
              'motor', d['torque'][2777])
