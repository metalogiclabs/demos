"""Compile just the upstream disk routine for the same inputs on each target."""
from pathlib import Path

src = Path('b/src/simulation/environment/eclipse/eclipse.cpp').read_text()
segment = src[src.index('namespace {'):src.index('Eclipse::Eclipse()')]
routine = src[src.index('double Eclipse::computePercentIllumination'):src.index('/*!', src.index('double Eclipse::computePercentIllumination'))]
print("""
#include <Eigen/Dense>
#include <iostream>
#include <iomanip>
#include <cmath>
#include <algorithm>
#include "architecture/utilities/astroConstants.h"
double safeAsin(double x) { return std::asin(std::clamp(x,-1.,1.)); }
""")
print(segment)
print(routine.replace('Eclipse::',''))
print("""
extern "C" double disk(const double *sc, const double *sun, const double *earth) {
    Eigen::Vector3d r(sc), s(sun), p(earth);
    return computePercentIllumination(REQ_EARTH * 1000., s-r, r-p);
}
int main() {
    double x[9];
    std::cout << std::setprecision(17);
    while (std::cin >> x[0]) {
        for(int i=1;i<9;i++) if(!(std::cin >> x[i])) return 1;
        double radius;
        if(!(std::cin >> radius)) return 1;
        Eigen::Vector3d sc(x), sun(x+3), planet(x+6);
        std::cout << computePercentIllumination(radius, sun-sc, sc-planet) << std::endl;
    }
}
""")
