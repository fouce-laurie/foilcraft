# Snapshot time; embedded sources retain their own measurement/receipt stamps.
std_msgs/Header header
bool navigation_valid
nav_msgs/Odometry navigation
vehicle_interfaces/NavigationStatus navigation_quality
bool actuator_valid
vehicle_interfaces/ActuatorFeedback actuator
bool ballast_valid
vehicle_interfaces/BallastState ballast
bool mechanism_valid
sensor_msgs/JointState mechanism
bool battery_valid
sensor_msgs/BatteryState battery
# MCU B JSON envelopes include receipt_stamp_sec and sample_time_known.
bool power_valid
string power_json
bool safety_io_valid
string safety_io_json
