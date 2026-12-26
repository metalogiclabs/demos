import os
axis=int(os.environ.get("AXIS","0"))
import sys, json, gc
from pathlib import Path
import numpy as np
sys.path.insert(0,'b/examples/BskSim/scenarios')
import scenario_AttEclipse as e

def fly(dv,save=None):
    s=e.scenario_AttitudeEclipse()
    d=s.get_DynModel()
    f=s.get_FswModel()
    v=np.array(d.scObject.hub.v_CN_NInit).reshape(3)
    v[axis]+=dv
    d.scObject.hub.v_CN_NInit=v.tolist()
    css=d.CSSConstellationObject.constellationOutMsg.recorder()
    state=d.scObject.scStateOutMsg.recorder()
    s.AddModelToTask(d.taskName,css)
    s.AddModelToTask(d.taskName,state)
    assert f.sunSafePoint.minUnitMag==0 and f.cssWlsEst.sensorUseThresh==0
    if save:
        e.runScenario(s)
    else:
        s.InitializeSimulation()
        s.modeRequest='sunSafePoint'
        s.ConfigureStopTime(2778*10**9)
        s.ExecuteSimulation()
    j=2777
    sun=s.cssEstRec.vehSunPntBdy
    err=s.sunSafeRec.sigma_BR
    r=state.r_BN_N
    out=dict(dv=dv,vx=float(state.v_BN_N[0,axis]),light=float(s.illuminationRec.illuminationFactor[j-1]),
             sun=float(np.linalg.norm(sun[j])),error=float(np.linalg.norm(err[j])),
             torque=s.rwMotorRec.motorTorque[j,:4].tolist(),radius=float(np.min(np.linalg.norm(r,axis=1))))
    assert out['radius']>6700000 and np.isfinite(out['error'])
    if save:
        np.savez(save,time=state.times(),position=r,velocity=state.v_BN_N,attitude=state.sigma_BN,rate=state.omega_BN_B,
            illumination=s.illuminationRec.illuminationFactor,sun=sun,error=err,torque=s.rwMotorRec.motorTorque[:,:4],
            wheel=s.rwSpeedRec.wheelSpeeds[:,:4],css=css.CosValue[:,:8])
    print(json.dumps(out),flush=True)
    with open('trials.jsonl','a') as file: print(json.dumps(out),file=file)
    return out['sun']>0

if __name__=='__main__':
    if len(sys.argv)>1:
        fly(float(sys.argv[1]),sys.argv[2])
    else:
        assert fly(0.)
        for high in [-.5,.5,-2.,2.,-6.,6.,-12.,12.]:
            gc.collect()
            if not fly(high):break
        else: raise ValueError('unbracketed')
        low=0.
        for _ in range(44):
            gc.collect()
            mid=(low+high)/2
            if mid==low or mid==high:break
            if fly(mid):low=mid
            else:high=mid
