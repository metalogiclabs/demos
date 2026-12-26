"""Feed the compiled disk routine into the stock simulation before CSS reads it."""
import ctypes as ct
import gc
import json
import sys

import numpy as np
from Basilisk.architecture import sysModel

sys.path.insert(0, 'b/examples/BskSim/scenarios')
import scenario_AttEclipse as scenario

vec = ct.c_double * 3
disk = ct.CDLL('./fixed.so').disk
disk.argtypes = [vec, vec, vec]
disk.restype = ct.c_double


class Disk(sysModel.SysModel):
    def __init__(self, d):
        super().__init__()
        self.ModelTag = 'visibleCrescent'
        planets = d.gravFactory.spiceObject.planetStateOutMsgs
        self.sun = planets[d.sun]
        self.earth = planets[d.earth]
        self.state = d.scObject.scStateOutMsg
        self.light = d.eclipseObject.eclipseOutMsgs[0]
        self.changes = []

    def UpdateState(self, time):
        if time == 0:
            return
        sc = self.state.read().r_BN_N
        sun = self.sun.read().PositionVector
        earth = self.earth.read().PositionVector
        old = self.light.read()
        value = disk(vec(*sc), vec(*sun), vec(*earth))
        if value != old.illuminationFactor:
            self.changes.append((int(time//10**9), old.illuminationFactor, value))
            old.illuminationFactor = value
            self.light.write(old, time, self.moduleID)


def run(offset, repair):
    sim = scenario.scenario_AttitudeEclipse()
    d = sim.get_DynModel()
    hub = d.scObject.hub
    v = np.array(hub.v_CN_NInit).reshape(3)
    if offset is not None:
        v[1] = -4159.460816636232 + offset * 2**-40
        hub.v_CN_NInit = v.tolist()
    if repair:
        module = Disk(d)
        sim.AddModelToTask(d.taskName, module, 203)
    state = d.scObject.scStateOutMsg.recorder()
    sim.AddModelToTask(d.taskName, state)
    scenario.runScenario(sim)
    light = sim.illuminationRec.illuminationFactor
    error = sim.sunSafeRec.sigma_BR
    motor = sim.rwMotorRec.motorTorque[:,:4]
    assert len(light)==3601 and np.array_equal(state.v_BN_N[0],v)
    assert np.isfinite(error).all() and np.isfinite(motor).all()
    print(offset, repair, light[2776], error[2777], motor[2777])
    if repair:
        assert light[2776] > 0 and np.any(error[2777])
        assert all((old>0)==(new>0) or t==2776 for t,old,new in module.changes)
    return dict(light=light, error=error, motor=motor, attitude=state.sigma_BN)


for offset in [None, -3, -2, -1, 0, 1, 4]:
    runs = {}
    for version in ['stock','fixed']:
        runs[version] = run(offset, version=='fixed')
        gc.collect()
    changed = np.flatnonzero(np.any(runs['stock']['error'],axis=1) != np.any(runs['fixed']['error'],axis=1))
    assert list(changed) == ([] if runs['stock']['light'][2776]>0 else [2777])
    np.savez(f'case{offset}.npz', **{v+'_'+k:a for v,d in runs.items() for k,a in d.items()})
