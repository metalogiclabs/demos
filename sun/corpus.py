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
