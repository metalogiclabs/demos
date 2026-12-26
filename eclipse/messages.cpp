// Replay the archived messages through Eclipse's public interface.
#include "simulation/environment/eclipse/eclipse.h"
#include <algorithm>
#include <iomanip>
#include <iostream>

int main() {
    SCStatesMsgPayload sc{};
    SpicePlanetStateMsgPayload sun{}, earth{};
    std::copy_n("earth", 6, earth.PlanetName);
    Message<SCStatesMsgPayload> spacecraft;
    Message<SpicePlanetStateMsgPayload> solar, planet;
    Eclipse module;
    module.sunInMsg.subscribeTo(&solar);
    module.addSpacecraftToModel(&spacecraft);
    module.addPlanetToModel(&planet);
    auto output = module.eclipseOutMsgs.at(0)->addSubscriber();
    std::cout << std::setprecision(17);
    while (std::cin >> sc.r_BN_N[0] >> sc.r_BN_N[1] >> sc.r_BN_N[2]) {
        for (auto& x : sun.PositionVector) if (!(std::cin >> x)) return 1;
        for (auto& x : earth.PositionVector) if (!(std::cin >> x)) return 1;
        spacecraft.write(&sc, 1, 0);
        solar.write(&sun, 1, 0);
        planet.write(&earth, 1, 0);
        module.Reset(0);
        module.UpdateState(0);
        std::cout << output().illuminationFactor << '\n';
    }
}
