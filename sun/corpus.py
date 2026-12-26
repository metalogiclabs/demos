import math,sys
for i in range(1,1000):
    x=i/10000
    y=math.sqrt(.1*.1-x*x)
    for j in range(-3,4):
        b=y
        for _ in range(abs(j)):
            b=math.nextafter(b,0 if j<0 else math.inf)
        for u,v,w in [(x,b,0.),(b,x,0.),(x,0.,b)]: print(u.hex(),v.hex(),w.hex())
for x in [0.,.05,.1,.15,1.]: print(0,x.hex(),0)
# Independent 3-D holdout, deterministic signed inputs and off-boundary controls.
import random
rng=random.Random(4313)
for _ in range(1024):
    x=rng.uniform(.001,.06)
    y=rng.uniform(.001,.06)
    z=math.sqrt(.01-x*x-y*y)
    for v in (math.nextafter(z,0),z,math.nextafter(z,math.inf),z*.5,z*2):
        print((-x).hex(),y.hex(),(-v).hex())
