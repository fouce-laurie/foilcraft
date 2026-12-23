# Native control mathematics

The active V15 profile uses `libv15_control_rhs.so`, the reference generated
1821-value parameter ABI and the HDF5 full-attitude buoyancy table, including
both refinement grids. The simulator calls the same numerical library at
each original V15 quaternion RK4 stage. The onboard predictor uses measured
water volume and pump flow plus its vent-air observer. Longitudinal slosh and
inlet air/priming use nominal estimates unless independent state estimates are
provided. To regenerate the V15 parameter pack, run
`sim_ws/tools/export_v15_control.m` with the bundled Octave.

## V14 replay and provenance

`v14/` contains unchanged MATLAB Coder numerical C++ from the source V14
`accelerators/generated_v14_rhs/build_rhs`. `source_manifest.json` records
provenance and SHA256 values. `original_exact_clip.cpp.inc` is the original
STL buoyancy clipping implementation. These files implement mathematics only;
the onboard controller never calls the simulator, its HTTP API or Octave.

`runtime/mex.h` implements the small numeric-array ABI required by generated
code. `runtime/emlrt.h`, the BLAS loops and `native_qhull.hpp` adapt the original
build support to a standalone C++ library. Unsupported interpreter callbacks
raise an error. Numerical errors are never replaced with a zero force.

Build with the ROS workspace (`auv14_model` uses CMake, C++17, OpenMP and Qhull).
The Python entry point `auv14.v14_native` loads `libv14_control_rhs.so` using
ctypes. Normal ROS installation includes the library and exported packed
parameters in the package data directory.

To regenerate the numeric parameter pack and field layout after an intentional
V14 calibration change, run `sim_ws/tools/export_control_native.m` in the build
Octave environment. MATLAB/Octave are not runtime dependencies of the controller.
`native_v14.parameter_overrides` can override exact packed numeric fields by
name, with strict shape checking. Legacy approximate-model YAML force fields do
not silently modify the original core. Guidance geometry still uses the profile.

Inputs use NED/FRD. ROS total main-wing incidence is converted to physical flap
angle by subtracting each original installation angle (4 degrees in the current
profile). Measured fold positions/rates, piston positions, water volumes and
pump flows are used. Missing air-content observations are estimated as vented
atmospheric air; this is an observer limitation, not a change to V14 equations.
Frozen-state verification supplies both original water/air states explicitly.


Dynamic mechanism feedback includes actual fold acceleration as well as position
and rate (`native_v14.measured_fold_accelerations_rad_s2`). The original RHS
uses this input in the moving-mechanism inertia terms. Static parity does not
cover omitting it: independent moving-fold checks found heave acceleration
differences up to 0.281 m/s² and pitch acceleration differences up to 0.159 rad/s²
when acceleration was assumed zero. With all inputs supplied, the tested
original Octave/onboard native differences were below 1.3e-15. See
`sim_ws/verification/20261117_fold_motion/fold_motion_audit.json` for the
specific states and limits of this comparison.
