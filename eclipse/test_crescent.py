"""A representable solar crescent must survive the disk area calculation."""
import pytest
from Basilisk.architecture import messaging
from Basilisk.simulation import eclipse


def test_visible_crescent():
    """Check the visible fraction at eclipse exit against a 90-digit disk overlap."""
    sun = messaging.SpicePlanetStateMsgPayload()
    sun.PositionVector = [113918284811.67384, 90562951650.79524, 39259978931.42046]  # [m]
    earth = messaging.SpicePlanetStateMsgPayload()
    earth.PlanetName = "earth"
    sc = messaging.SCStatesMsgPayload()
    sc.r_BN_N = [1928566.7825196413, -5764278.313921765, -3468224.110350141]  # [m]

    module = eclipse.Eclipse()
    sun_msg = messaging.SpicePlanetStateMsg().write(sun)
    module.sunInMsg.subscribeTo(sun_msg)
    module.addPlanetToModel(messaging.SpicePlanetStateMsg().write(earth))
    module.addSpacecraftToModel(messaging.SCStatesMsg().write(sc))
    recorder = module.eclipseOutMsgs[0].recorder()
    module.Reset(0)
    recorder.Reset(0)
    module.UpdateState(0)
    recorder.UpdateState(0)

    expected = 1.0872553224918136e-16  # [-]
    assert recorder.illuminationFactor[0] == pytest.approx(expected, rel=0.01, abs=0.0)
