# NED world coordinates (north, east, down), metres.
float64 north_m
float64 east_m
float64 down_m
float64 acceptance_radius_m
string required_mode
# Keep a low forward speed around this terminal anchor so an AUV can still
# generate control-surface authority while the LOS planner limits capture speed.
bool hold_position
