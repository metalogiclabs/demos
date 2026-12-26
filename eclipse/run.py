import sys
import numpy as np
sys.path.insert(0,'b/examples/BskSim/scenarios')
import scenario_AttEclipse as e
s=e.scenario_AttitudeEclipse()
d=s.get_DynModel()
f=s.get_FswModel()
print('minimum',f.sunSafePoint.minUnitMag,'sensor threshold',f.cssWlsEst.sensorUseThresh)
rec=d.scObject.scStateOutMsg.recorder()
s.AddModelToTask(d.taskName,rec)
e.runScenario(s)
data=dict(time=rec.times(),position=rec.r_BN_N,velocity=rec.v_BN_N,attitude=rec.sigma_BN,rate=rec.omega_BN_B,
 illumination=s.illuminationRec.illuminationFactor,sun=s.cssEstRec.vehSunPntBdy,error=s.sunSafeRec.sigma_BR,
 torque=s.rwMotorRec.motorTorque[:,:4],wheel=s.rwSpeedRec.wheelSpeeds[:,:4])
for k,a in data.items():
    print(k,a.shape,a[0],a[-1])
    assert len(a)==3601 and np.isfinite(a).all()
np.savez(sys.argv[1],**data)
