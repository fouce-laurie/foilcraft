std_msgs/Header header
# V15 connected cabin. Pumps remain independently commanded.
bool enabled
# Actual pump flow fraction requested, [0,1]; never a negative/reversible pump command.
float64[2] drain_fraction
# Legacy compatibility field. V15 lower sea inlets are passive and ignore this field.
bool[2] inlet_open
