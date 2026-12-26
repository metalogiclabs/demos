"""Read the same three messages just before Eclipse (priority 204)."""
import gc
import json
import sys

import numpy as np

sys.path.insert(0, 'b/examples/BskSim/scenarios')
import scenario_AttEclipse as scenario


def capture(offset):
    sim = scenario.scenario_AttitudeEclipse()
    d = sim.get_DynModel()
    assert not d.eclipseObject.getExtrapolateScStateToStepMidpoint()
    hub = d.scObject.hub
    v = np.array(hub.v_CN_NInit).reshape(3)
    if offset is not None:
        v[1] = -4159.460816636232 + offset * 2**-40
        hub.v_CN_NInit = v.tolist()
    planets = d.gravFactory.spiceObject.planetStateOutMsgs
    state = d.scObject.scStateOutMsg.recorder()
    sun = planets[d.sun].recorder()
    earth = planets[d.earth].recorder()
    for rec in (state, sun, earth):
        sim.AddModelToTask(d.taskName, rec, 205)
    sim.InitializeSimulation()
    sim.modeRequest = 'sunSafePoint'
    sim.ConfigureStopTime(2780 * 10**9)
    sim.ExecuteSimulation()
    assert np.array_equal(state.v_BN_N[1], v)
    samples = [2776] if offset is not None else list(range(690,710)) + list(range(2774,2779))
    for i in samples:
        assert state.times()[i] == i * 10**9
        row = dict(offset=offset, t=i, sc=state.r_BN_N[i].tolist(),
                   earth=earth.PositionVector[i].tolist(), sun=sun.PositionVector[i].tolist(),
                   light=float(sim.illuminationRec.illuminationFactor[i]),
                   tracking=bool(np.any(sim.sunSafeRec.sigma_BR[i+1])))
        with open('geometry.jsonl', 'a') as out:
            print(json.dumps(row), file=out)
        if offset in (-2, 0):
            print(json.dumps(row))


for offset in [None, *range(-32, 33)]:
    capture(offset)
    gc.collect()
