# Sun guidance portability experiment

Target AVSLab/basilisk 3836875bac9d8161ab7fb6cd22cac6bc931b2036.
The adjacent workflow checks out src/architecture and the sunSafePoint module
into ../b. Run bash native.sh with GCC, CMake and Python 3, or supply the
pinned guest.zip from the workflow and run bash boot.sh qemuarm64 on a
disposable Ubuntu runner. The latter installs cross tools and boots a copy
of the SGL kernel and rootfs with a test init. No ROS adapter is involved.

The small CMake project builds the unchanged flight algorithm, linear algebra
and kinematics translation units, configuring the upstream C message templates.
Release flags are CMake defaults. Static linking makes the executable portable
to the guest. The harness aborts on a logging error and supplies a linked IMU
and Sun input plus a guidance subscriber. It uses the upstream test's 0.1
minimum magnitude and search rate with a +Z command and no spin.
This is module qualification, not a complete Basilisk simulation or flight test.

Assumed policy: preserve the strict comparison after separately rounded
binary64 multiplies, ordered adds and square root. prepare.py changes just
the visibility guard, retaining the original norm for steering. Compare original/sunSafePoint.c with repaired/sunSafePoint.c
after running. The reference is a compatibility choice, not a requirement
that real-valued norms just above 0.1 must be classified as visible.

Repair.lean proves a local rounding witness and minimum product barriers
in the model allowing contraction of any eligible product without reassociation.
One counterexample permutation per missing barrier rules out all proper
subsets. This does not prove volatile semantics, compiler correctness, or
minimal source text. It does not require bitwise equality of all guidance fields.

First 20,979 samples probe threshold neighborhoods, followed by five controls
and a holdout of 3,072 signed 3-D boundary samples and 2,048 clear controls.
compare.py independently checks the decisions using integer arithmetic.
The QEMU and hosted native runners share compiler families. The inputs
are deliberate probes, not a probability sample of sensor measurements.
