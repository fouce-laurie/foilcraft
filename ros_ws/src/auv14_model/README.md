# Shared vehicle model

This package provides the onboard controller's geometry, dynamics and buoyancy
data. V15 builds from the reference generated C++ and full-attitude buoyancy
table at `docs/auv_model_v15`. For a separate checkout, set the CMake cache
variable `V15_SOURCE` to the matching reference directory. The installed
controller uses the packaged table and native library. Stonefish, Qt,
MATLAB/Octave and simulation services are not runtime dependencies.

The ROS package is named `auv14_model` and its Python module is `auv14`.
Normal onboard launch loads the installed V15 nominal profile before applying
field calibration. Set `native_v14.model_version: 15` in an explicit native
profile to select the V15 ABI. The historical V14 profile and native library
remain available for replay. See [native model notes](native/README.md).

The deployment copy in this package is authoritative for ROS builds. The root
`auv_model_v8/` is research/reference material; neither ROS build reads its code.
CAD display assets and the simulated plant belong to the separate `sim_ws/`.

`auv14/default_parameters.json` contains uncalibrated reference values. Supply
measured overrides through `model_overrides_file`; the hardware template is
`onboard_bringup/config/model_calibration.yaml`. Packed numeric fields use
`native_v14.parameter_overrides`, as described in the native guide.
The hardware template enables control and FOIL; complete commissioning and
calibration before operating the vehicle.
