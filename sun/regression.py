@pytest.mark.parametrize("minimum, vector, tracking", [
    (0.0, [0.0, 0.0, 0.0], False),
    (0.1, [np.nextafter(0.1, 0.0), 0.0, 0.0], False),
    (0.1, [0.1, 0.0, 0.0], True),
    (0.1, [np.nextafter(0.1, 1.0), 0.0, 0.0], True),
    # Fusing the first square into the sum rounds the norm one step below 0.1.
    (0.1, [float.fromhex("0x1.99920ccb8ddb7p-4"), float.fromhex("0x1.3a92a30553261p-10"), 0.0], True),
])
def test_minimum_magnitude(minimum, vector, tracking):
    """Track at the positive minimum and search when the direction is unavailable."""
    sim = SimulationBaseClass.SimBaseClass()
    process = sim.CreateNewProcess("process")
    process.addTask(sim.CreateNewTask("task", mc.sec2nano(0.5)))  # [s]
    module = sunSafePoint.sunSafePoint()
    module.sHatBdyCmd = [0.0, 0.0, 1.0]  # [-]
    module.minUnitMag = minimum
    module.smallAngle = 0.01 * mc.D2R  # [rad]
    module.omega_RN_B = [0.0, 0.0, 0.1]  # [rad/s]
    data = messaging.NavAttMsgPayload()
    data.vehSunPntBdy = vector
    sun = messaging.NavAttMsg().write(data)
    imu = messaging.NavAttMsg().write(messaging.NavAttMsgPayload())
    module.sunDirectionInMsg.subscribeTo(sun)
    module.imuInMsg.subscribeTo(imu)
    log = module.attGuidanceOutMsg.recorder()
    sim.AddModelToTask("task", module)
    sim.AddModelToTask("task", log)
    sim.InitializeSimulation()
    sim.ConfigureStopTime(0)
    sim.ExecuteSimulation()
    np.testing.assert_array_equal(log.omega_RN_B[0], [0.0, 0.0, 0.0 if tracking else 0.1])
    assert bool(np.linalg.norm(log.sigma_BR[0]) > 0.0) == tracking
