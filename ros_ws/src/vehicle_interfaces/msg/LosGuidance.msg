# LOS 是参考目标，不是舵机/推进器命令。valid=false 时下游必须撤销旧参考。
std_msgs/Header header
bool valid
string mission_id
uint32 waypoint_index
# NED 地面航迹角：北为0，向东为正，单位rad；不等于有侧滑时的艏向角。
float64 course_rad
float64 target_down_m
float64 target_speed_mps
float64 cross_track_error_m
float64 distance_to_waypoint_m
string detail
