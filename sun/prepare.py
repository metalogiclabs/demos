from pathlib import Path
p=Path('../b/src/fswAlgorithms/attGuidance/sunSafePoint/sunSafePoint.c')
s=p.read_text()
before='if (sNorm > configData->minUnitMag) {'
after='''/* Round each square before summation so contraction cannot change visibility. */
    const double* v = navMsg.vehSunPntBdy;
    volatile double xx = v[0] * v[0];
    volatile double yy = v[1] * v[1];
    volatile double zz = v[2] * v[2];
    const double magnitude = sqrt(xx + yy + zz);
    if (magnitude > 0.0 && magnitude >= configData->minUnitMag) {'''
assert s.count(before)==1
for name,body in [('original',s),('repaired',s.replace(before,after))]:
    d=Path(name)
    d.mkdir(exist_ok=True)
    (d/p.name).write_text(body)
