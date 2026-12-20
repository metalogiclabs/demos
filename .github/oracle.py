import struct, subprocess, sys, random
from fractions import Fraction
from pathlib import Path
import json
assert sys.byteorder == "little"
manifest = Path("curiosity_rover_ogma/manifest")
spec = json.loads((manifest / 'document.json').read_text())
assert spec['properties'][0]['formula'] == 'abs input_signal <= 2.5'
assert json.loads((manifest/'vars-db.json').read_text())['inputs'][0]['connections'][0]['field']=='pose.pose.position.x'
# Every finite binary64 exponent, both signs, extremal and interior significands.
sign = 1 << 63
edge = 0x4004000000000000
mask = (1<<52)-1
words = [s | (e<<52) | m for e in range(2047) for s in (0,sign)
         for m in (0,1,mask//2,mask-1,mask)]
words += [s | (edge+i) for i in range(-2048,2049) for s in (0,sign)]
r = random.Random(10040805)
r.shuffle(words)
words += [edge+1, edge+1, edge, sign|edge, sign|(edge+1), 0]
data = b''.join(struct.pack('<Q', w) for w in words)
expected = bytes((w & (sign-1)) > edge for w in words)
assert expected == bytes(abs(Fraction.from_float(x)) > Fraction(5,2) for x, in struct.iter_unpack('<d',data))
for exe in sys.argv[1:]:
    actual = subprocess.run([exe],input=data,stdout=subprocess.PIPE,check=True).stdout
    assert len(actual)==len(expected)
    wrong = [hex(w) for w,a,b in zip(words,actual,expected) if a!=b]
    print(exe,len(words),sum(expected),'violations, mismatches',len(wrong),wrong[:3])
    assert not wrong
