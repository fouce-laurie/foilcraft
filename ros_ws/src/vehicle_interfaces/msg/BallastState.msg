std_msgs/Header header
# Measured or estimated V15 connected-cabin quantities; never command echoes.
bool valid
float64[2] water_volume_m3
float64[2] capacity_m3
# Compatibility split of estimated drainable volume above each pump pickup.
float64[2] drainable_volume_m3
# Positive net flow means water entering the chamber.
float64[2] net_flow_m3_s
float64[2] pump_flow_m3_s
# Front/rear lower sea-inlet wet state, split by local port position.
bool[2] inlet_open
float64 total_water_mass_kg
