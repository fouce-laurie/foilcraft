"""二维水平 LOS + 沿航段插值的深度参考。这里只做几何运算。

想象航段上有一个“前视点”：先找到艇在航段上的投影，再沿航段向前走一段。
艇朝这个前视点航行，就会逐步回到航线上。普通到点模式将前视点限制在终点；
水翼飞越模式保持沿入航线的前视距离，到达仍由任务层的原判据确认。
"""

import math


def foil_tracking_speed(remaining_speed, auv_cruise_speed, foil_cruise_speed, minimum_speed):
    """水翼航行经过到达半径时仍保持承载速度，航点切换由任务层处理。

    remaining_speed 可以是 LOS 到达时给出的零；这不代表已获准收翼或停推。
    S4 到 S5 的受控转换负责减速，避免单个航点到达瞬间失去升力。
    """
    values = (remaining_speed, auv_cruise_speed, foil_cruise_speed, minimum_speed)
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError('Waterfoil speed references must be finite')
    if remaining_speed < 0. or auv_cruise_speed <= 0. or not 0. < minimum_speed <= foil_cruise_speed:
        raise ValueError('Waterfoil minimum speed must be positive and no greater than cruise speed')
    fraction = min(1., remaining_speed / auv_cruise_speed)
    return max(minimum_speed, fraction * foil_cruise_speed)


def terminal_loiter_course(position, center, radius, speed, current_course):
    """Return a bounded-orbit course that preserves forward flow over AUV rudders.

    The radial velocity correction drives the vehicle toward ``radius`` while
    the tangential component keeps it moving around the completed waypoint.
    Coordinates and course use NED north/east and radians clockwise from north.
    """
    values = (*position, *center, radius, speed, current_course)
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError('Terminal loiter inputs must be finite')
    if radius <= 0.0 or speed <= 0.0:
        raise ValueError('Terminal loiter radius and speed must be positive')
    dn = float(position[0]) - float(center[0])
    de = float(position[1]) - float(center[1])
    distance = math.hypot(dn, de)
    if distance <= 1e-6:
        return math.atan2(math.sin(float(current_course)), math.cos(float(current_course)))
    radial_angle = math.atan2(de, dn)
    radial_speed = -(float(speed) / float(radius)) * (distance - float(radius))
    north = radial_speed * math.cos(radial_angle) - float(speed) * math.sin(radial_angle)
    east = radial_speed * math.sin(radial_angle) + float(speed) * math.cos(radial_angle)
    return math.atan2(east, north)


def calculate_los(start, end, position, lookahead, cruise_speed, slowdown_distance,
                  acceptance_radius, current_course, fly_through=False, next_end=None):
    values = list(start) + list(end) + list(position)
    if next_end is not None:
        values.extend(next_end)
    values.extend([lookahead, cruise_speed, slowdown_distance, acceptance_radius, current_course])
    for value in values:
        if not math.isfinite(value):
            raise ValueError('LOS输入必须全部是有限数值')
    if lookahead <= 0.0 or cruise_speed < 0.0 or slowdown_distance <= 0.0 or acceptance_radius <= 0.0:
        raise ValueError('LOS距离参数必须为正，速度不能为负')
    north_length = end[0] - start[0]
    east_length = end[1] - start[1]
    length = math.hypot(north_length, east_length)
    to_end_north = end[0] - position[0]
    to_end_east = end[1] - position[1]
    to_end_down = end[2] - position[2]
    horizontal_distance = math.hypot(to_end_north, to_end_east)
    distance = math.sqrt(horizontal_distance * horizontal_distance + to_end_down * to_end_down)
    cross_track = 0.0
    target_down = end[2]
    target_north = end[0]
    target_east = end[1]
    if length > 1e-9:
        # 航段方向的单位向量。横向误差为正表示艇在航段右侧。
        north_direction = north_length / length
        east_direction = east_length / length
        offset_north = position[0] - start[0]
        offset_east = position[1] - start[1]
        along_track = offset_north * north_direction + offset_east * east_direction
        cross_track = -offset_north * east_direction + offset_east * north_direction
        projection = max(0.0, along_track) if fly_through else max(0.0, min(length, along_track))
        preview_distance = lookahead
        if next_end is not None:
            # A preview longer than a short leg can cut across its waypoint.
            # Keep it within half of either neighbouring segment's length.
            next_length = math.hypot(next_end[0]-end[0],next_end[1]-end[1])
            if next_length > 1e-9:preview_distance=min(lookahead,.5*length,.5*next_length)
        lookahead_position = projection + preview_distance
        target_position = lookahead_position if fly_through else min(length, lookahead_position)
        target_north = start[0] + north_direction * target_position
        target_east = start[1] + east_direction * target_position
        if next_end is not None and lookahead_position > length and (fly_through or along_track<=length):
            # Continue the *guidance point* along the accepted route. The
            # current segment's cross-track error and acceptance sphere remain
            # unchanged; only mission_manager may advance the waypoint index.
            next_north = next_end[0] - end[0]
            next_east = next_end[1] - end[1]
            next_length = math.hypot(next_north, next_east)
            if next_length > 1e-9:
                distance_ahead = min(lookahead_position - length, next_length)
                if fly_through:
                    # A longer flying LOS must not cut outside the current
                    # waypoint. Scale anticipation with its acceptance radius;
                    # astern legs start after arrival.
                    bend_sine = abs(north_direction * next_east - east_direction * next_north) / next_length
                    bend_cosine = (north_direction * next_north + east_direction * next_east) / next_length
                    if bend_cosine < 0.:
                        distance_ahead = 0.
                    elif bend_sine > 1e-9:
                        distance_ahead = min(distance_ahead, .8 * acceptance_radius / bend_sine)
                target_north = end[0] + next_north * distance_ahead / next_length
                target_east = end[1] + next_east * distance_ahead / next_length
        fraction = min(1.0, target_position / length)
        target_down = start[2] + fraction * (end[2] - start[2])
    direction_north = target_north - position[0]
    direction_east = target_east - position[1]
    course = current_course
    if math.hypot(direction_north, direction_east) > 1e-9:
        course = math.atan2(direction_east, direction_north)
    # 接近终点逐渐减速；纯垂向段保持当前航迹角并给零水平速度。
    speed = cruise_speed * min(1.0, horizontal_distance / slowdown_distance)
    arrived = distance <= acceptance_radius
    if arrived:
        speed = 0.0
        target_down = end[2]
    return {'course': course, 'down': target_down, 'speed': speed,
            'cross_track': cross_track, 'distance': distance, 'arrived': arrived}
