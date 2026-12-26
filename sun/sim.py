import ctypes as c
import importlib.metadata
import numpy as np
from Basilisk.architecture import messaging, sysModel
from Basilisk.simulation import spacecraft, simpleNav, extForceTorque
from Basilisk.fswAlgorithms import mrpFeedback, sunSafePoint
from Basilisk.utilities import SimulationBaseClass, macros

print('bsk', importlib.metadata.version('bsk'))
def run(mode,vector):
    sim=SimulationBaseClass.SimBaseClass()
    proc=sim.CreateNewProcess('dynamics')
    dt=macros.sec2nano(.1)  # [s]
    proc.addTask(sim.CreateNewTask('loop',dt))
    sc=spacecraft.Spacecraft()
    sc.hub.mHub=750. # [kg]
    sc.hub.IHubPntBc_B=np.diag([900.,800.,600.]).tolist() # [kg m^2]
    sc.hub.r_CN_NInit=[[7000000.],[0.],[0.]] # [m]
    sc.hub.v_CN_NInit=[[0.],[7500.],[0.]] # [m/s]
    nav=simpleNav.SimpleNav()
    nav.scStateInMsg.subscribeTo(sc.scStateOutMsg)
    eff=extForceTorque.ExtForceTorque()
    sc.addDynamicEffector(eff)
    ctrl=mrpFeedback.mrpFeedback()
    ctrl.K=3.5
    ctrl.P=30.
    ctrl.Ki=-1.
    cfg=messaging.VehicleConfigMsgPayload()
    cfg.ISCPntB_B=np.diag([900.,800.,600.]).flatten().tolist() # [kg m^2]
    vehicle=messaging.VehicleConfigMsg().write(cfg)
    ctrl.vehConfigInMsg.subscribeTo(vehicle)
    eff.cmdTorqueInMsg.subscribeTo(ctrl.cmdTorqueOutMsg)
    models=[sc,eff,nav]
    if mode=='wheel':
        sun=messaging.NavAttMsgPayload()
        sun.vehSunPntBdy=vector
        sensor=messaging.NavAttMsg().write(sun)
        g=sunSafePoint.sunSafePoint()
        g.sunDirectionInMsg.subscribeTo(sensor)
        g.imuInMsg.subscribeTo(nav.attOutMsg)
        g.sHatBdyCmd=[0.,0.,1.]
        g.minUnitMag=.1
        g.smallAngle=np.deg2rad(.01)
        g.omega_RN_B=[0.,0.,.1]
        models.append(g)
        msg=g.attGuidanceOutMsg
    else:
        guide=c.CDLL('./build/lib'+mode+'_bridge.so').guide
        guide.restype=None
        msg=messaging.AttGuidMsg()
        class Guidance(sysModel.SysModel):
            def UpdateState(self, t):
                omega=list(nav.attOutMsg.read().omega_BN_B)
                out=(c.c_double*9)()
                guide((c.c_double*6)(*(vector+omega)),out)
                a=messaging.AttGuidMsgPayload()
                a.sigma_BR=out[:3]
                a.omega_BR_B=out[3:6]
                a.omega_RN_B=out[6:]
                msg.write(a,t,self.moduleID)
        models.append(Guidance())
    ctrl.guidInMsg.subscribeTo(msg)
    for i,m in enumerate(models+[ctrl]):
        m.ModelTag='unit'+str(i)
        sim.AddModelToTask('loop',m,100-i)
    sim.InitializeSimulation()
    omega=[0.]*3
    for i in range(101):
        sim.ConfigureStopTime(i*dt)
        sim.ExecuteSimulation()
        omega=list(nav.attOutMsg.read().omega_BN_B)
        if i==0:
            initial=list(ctrl.cmdTorqueOutMsg.read().torqueRequestBody)
    print(mode,vector,initial,omega,flush=True)
    assert np.isfinite(omega).all() and np.linalg.norm(omega)>0
    return np.array(initial+omega)

for vector in [[.1,0.,0.],[.099,0.,0.],[.101,0.,0.],
               [float.fromhex('0x1.99998c2da0140p-4'),.0001,0.]]:
    old=run('original',vector)
    new=run('repaired',vector)
    if vector[0]==.1:
        assert old[2]>0 and new[2]==0 and abs(new[1])>0
        assert abs(old[5]-new[5])>.001
    elif vector[0] in [.099,.101]:
        assert np.array_equal(old,new)
    else:
        assert new[2]==0
    wheel=run('wheel',vector)
    if vector[0] in [.099,.1,.101]:
        np.testing.assert_allclose(old,wheel,atol=1e-12,rtol=0.)
