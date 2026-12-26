import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'b/examples/BskSim/scenarios')
import scenario_AttEclipse as e
s=e.scenario_AttitudeEclipse()
d=s.get_DynModel()
f=s.get_FswModel()
if sys.argv[1]=='extra':
    css=d.CSSConstellationObject.constellationOutMsg.recorder()
    state=d.scObject.scStateOutMsg.recorder()
    s.AddModelToTask(d.taskName,css)
    s.AddModelToTask(d.taskName,state)
e.runScenario(s)
out=dict(time=s.cssEstRec.times(),illumination=s.illuminationRec.illuminationFactor,sun=s.cssEstRec.vehSunPntBdy,
 error=s.sunSafeRec.sigma_BR,torque=s.rwMotorRec.motorTorque[:,:4],wheel=s.rwSpeedRec.wheelSpeeds[:,:4])
if sys.argv[1]=='extra':
    out.update(css=css.CosValue[:,:8],position=state.r_BN_N,velocity=state.v_BN_N,attitude=state.sigma_BN,rate=state.omega_BN_B)
    assert f.sunSafePoint.minUnitMag==0 and f.cssWlsEst.sensorUseThresh==0
    for k,v in np.load('stock.npz').items(): assert np.array_equal(out[k],v),k
for v in out.values(): assert len(v)==3601 and np.isfinite(v).all()
np.savez(sys.argv[1]+'.npz',**out)
