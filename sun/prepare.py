from pathlib import Path
p=Path('../b/src/fswAlgorithms/attGuidance/sunSafePoint/sunSafePoint.c')
s=p.read_text()
before='sNorm = v3Norm(navMsg.vehSunPntBdy);'
after='''/* Keep separate binary64 products for the visibility decision. */
    const double *v = navMsg.vehSunPntBdy;
    volatile double xx = v[0] * v[0];
    volatile double yy = v[1] * v[1];
    volatile double zz = v[2] * v[2];
    sNorm = sqrt(xx + yy + zz);'''
assert s.count(before)==1
for name,body in [('original',s),('repaired',s.replace(before,after))]:
    d=Path(name)
    d.mkdir(exist_ok=True)
    (d/p.name).write_text(body)
