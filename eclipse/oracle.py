"""Compare Basilisk's two apparent disks using exact integer products."""
from fractions import Fraction
import json
from pathlib import Path

import mpmath as mp

mp.mp.dps = 90


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def reference(row):
    # Use metres times 5*2^60 throughout. Check this represents each input exactly.
    scale = 5 * 2**60
    def vector(name):
        v = [Fraction(x)*scale for x in row[name]]
        assert all(x.denominator == 1 for x in v)
        return list(map(int, v))
    sc = vector('sc')
    s = [x-y for x, y in zip(vector('sun'), sc)]
    p = [x-y for x, y in zip(vector('earth'), sc)]
    rs, rp = 695000000*scale, 31890683*(scale//5)
    ss, pp, sp = dot(s,s), dot(p,p), dot(s,p)
    assert ss > rs**2 and pp > rp**2 and rp**2*ss > rs**2*pp
    # c > b-a iff cos(c) < cos(b-a). Both sides below are positive here.
    lhs = sp - rs*rp
    rhs = (ss-rs**2)*(pp-rp**2)
    assert lhs > 0
    visible = lhs**2 < rhs
    a = mp.asin(rs/mp.sqrt(ss))
    b = mp.asin(rp/mp.sqrt(pp))
    c = mp.acos(sp/mp.sqrt(ss*pp))
    gap = c+a-b
    assert visible == (gap > 0)
    light = mp.mpf(0)
    if c >= a+b:
        light = mp.mpf(1)
    elif visible:
        x = (a*a+c*c-b*b)/(2*c)
        area = a*a*mp.acos(x/a) + b*b*mp.acos((c-x)/b) - c*mp.sqrt(a*a-x*x)
        light = 1-area/(mp.pi*a*a)
    assert (light > 0) == visible
    return float(gap), float(light), lhs, rhs


if __name__ == '__main__':
    records = []
    for path in sorted(Path('runs').glob('*/geometry.jsonl')):
        rows = list(map(json.loads, path.read_text().splitlines()))
        assert len(rows) == 90
        for row in rows:
            gap, light, lhs, rhs = reference(row)
            row.update(host=path.parent.name, gap=gap, oracle=light, lhs=lhs, rhs=rhs)
            if row['offset'] in (-3,-2,-1,0,1,4):
                print(row['host'],row['offset'],'gap',gap,'reference',light,'stock',row['light'])
            records.append(row)
        for group in (rows[:25],rows[25:]):
            print(path.parent.name,len(group),'visible',sum(x['oracle']>0 for x in group),
                  'missed',sum(x['oracle']>0 and x['light']==0 for x in group),
                  'false',sum(x['oracle']==0 and x['light']>0 for x in group))
    assert len(records) == 180
    Path('records.json').write_text(json.dumps(records))
