# Main states only: S1 standby, S2 AUV, S3 to foil, S4 foil,
# S5 to AUV, S6 emergency. S0 exists only while power is off.
string state
string desired_mode
bool navigation_enabled
string detail
# Execution authority. Empty means no transition is authorized.
string transition_id
bool controlled_exit
