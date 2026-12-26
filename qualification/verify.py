"""Independent integer model, 2^-108 units. Exact power-of-two scaling for I/O."""
from itertools import product
from struct import pack, unpack

def encode(x):
    return unpack('>Q', pack('>d', x))[0]

def rnd(x):
    g = 1 << max(0, abs(x).bit_length()-53)
    q, r = divmod(x, g)
    return (q + (2*r > g or (2*r == g and q % 2 == 1))) * g

# Half a unit's immediate predecessor needs a 2^-54 grid.
def scale(bits):
    return ((1 << 52) | (bits & ((1 << 52)-1))) << ((bits >> 52) - 1021)

pool = [sign * scale(encode(i/2)+offset) for i in range(1,6)
        for sign in (-1,1) for offset in (0, -sign, sign)]
limit = 5 << 107
rows = []
for a,b,c in product(pool,repeat=3):
    p = a*b
    x = rnd(rnd(p)+(c<<54))
    y = rnd(p+(c<<54))
    if (abs(x)>limit) != (abs(y)>limit):
        rows.append((a,b,c,x,y))
def decode(line):
    return tuple(int(float.fromhex(x) * (1 << e)) for x,e in zip(line.split(),(54,54,54,108,108)))
assert rows == [decode(l) for l in open('cases.txt')]
print('integer-grid check',len(rows),'of',len(pool)**3)
