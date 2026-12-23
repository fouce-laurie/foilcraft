std_msgs/Header header
bool valid
bool command_fresh
# Positions/RPM after actuator rate limits; not command echoes.
float64 propeller_rpm
float64 fixed_propeller_rpm
# Actual paired pod mount position, independent of fold motion.
bool prop_pair_lowered
float64 front_fold_deg
float64 rear_fold_deg
float64[4] foil_deg
float64 rudder_deg
float64 glide_deploy
float64 glide_rudder_deg
float64 front_tank_m
float64 rear_tank_m

# Encoder mechanism motion; false means position-only feedback is available.
bool fold_motion_valid
float64[2] fold_rates_rad_s
float64[2] fold_accelerations_rad_s2
