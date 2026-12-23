# MCU_A physical targets. Units stay identical for hardware and simulation.
std_msgs/Header header
bool enabled
float64 propeller_rpm
float64 fixed_propeller_rpm
# Instant paired pod translation: true is 0.18 m down in body FRD.
bool prop_pair_lowered
float64 front_fold_deg
float64 rear_fold_deg
# front port, front starboard, rear port, rear starboard; TOTAL incidence.
float64[4] foil_deg
float64 rudder_deg
float64 front_tank_m
float64 rear_tank_m
float64 glide_deploy
float64 glide_rudder_deg
