"""Independent host reference. Round exact rational results to binary64."""
from fractions import Fraction
from itertools import product
from math import inf, nextafter

pool = [v for i in range(1, 6) for x in (-i/2, i/2)
        for v in (x, nextafter(x, -inf), nextafter(x, inf))]
cases = []
for a, b, c in product(pool, repeat=3):
    p = Fraction(a) * Fraction(b)
    split = float(Fraction(float(p)) + Fraction(c))
    fused = float(p + Fraction(c))
    if (abs(split) > 2.5) != (abs(fused) > 2.5):
        cases.append((a,b,c,split,fused))
assert len(cases) == 116
print('exact oracle', len(cases), cases[0])
with open('cases.txt','w') as f:
    for row in cases:
        print(*(v.hex() for v in row), file=f)
