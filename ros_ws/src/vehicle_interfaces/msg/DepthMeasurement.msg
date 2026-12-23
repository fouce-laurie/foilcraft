# 适配器已经完成压力换算、零点校准和安装位置补偿。
# frame_id = map_ned。depth_m 是艇体原点在世界系中的 down，向下为正。
std_msgs/Header header
float64 depth_m
float64 variance_m2
bool valid
