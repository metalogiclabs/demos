# Space ROS odometry threshold replay

Fork experiment only. The generated Copilot C comes from metalogiclabs/demos
run 50561435838. The workflow pins archive digests for the monitor and three
Space Grade Linux Jazzy core QEMU images. Upstream guest artifacts expire.
Keep the original ZIPs to rerun later. With guest.zip and candidate.zip in a
disposable Ubuntu 24.04 runner alongside these files, use
`bash boot.sh qemuarm64` (or qemux86-64, qemuriscv64). The script installs
build dependencies and modifies an extracted copy of the filesystem.

The synthetic position calculation is a controlled stimulus. It is not
attributed to the Curiosity demo. GCC compiles the same expression with
contraction allowed, disabled, and explicitly fused. These are test choices,
not claims about Yocto defaults. The guest runs its own kernel and filesystem
with a test init, loopback and Cyclone DDS. Two rclpy nodes in one process
publish and receive nav_msgs/Odometry. Python invokes the generated C step
on each received X and counts handler calls. No simulator, production C++
wrapper, external network, actuator or flight hardware is covered.

The search enumerates 30 cubed ordered input triples. Each input is a signed
multiple of 0.5 from 0.5 through 2.5 or an adjacent binary64 value. `probe.c`
compares decisions. The host oracle independently rounds
exact fractions and verify.py checks the distinguishing set using integer
arithmetic. Each guest transmits all 116 distinguishing triples and four
fixed controls per mode. `compare.py` checks the serial traces across guests.

For a fixed inclusive threshold, preserve the inside/outside bit. For a
producer admitting both evaluation modes, a mode distinction is necessary
exactly where the two decisions differ. Minimum.lean proves these statements
and the local rounding witness on explicit grids. It does not verify the
compiler, middleware or IEEE implementation. Choose a rounding rule from
the application requirement. Agreement by itself does not select one.

The guest checks that the function bound inside the DSO matches the generated
step symbol before invoking it. Default binding is inspected without calling
the ambiguous function. Earlier unbound test harnesses crashed on ARM64
and x86-64. The generated executable in the demo is outside that finding.
