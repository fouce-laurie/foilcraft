"""Curvature-bounded paths for a forward-only, rudder-steered AUV (NED).

A nearby point can lie inside the turning circle. Pursuing that point directly
then produces an endless orbit. Build a Dubins approach once per waypoint and
track its ordered samples instead. Positive angles turn toward NED east.
"""
import math


TAU = 2. * math.pi


def passed_approach(points, cursor, position, end, acceptance_radius, start=None):
    """Detect a missed endpoint without accepting an infinite arrival plane.

    The mission still owns its 3-D acceptance sphere. Once the boat has passed
    an exhausted approach, generate another feasible approach instead of
    chasing an astern point inside its turning circle indefinitely.
    """
    if math.dist(position,end)<=acceptance_radius:
        return False
    if points:
        if points[-1][4]-points[cursor][4]>2.:
            return False
        direction=(math.cos(points[-1][3]),math.sin(points[-1][3]))
    elif start is not None and math.dist(start[:2],end[:2])>1e-6:
        length=math.dist(start[:2],end[:2])
        direction=((end[0]-start[0])/length,(end[1]-start[1])/length)
    else:
        return False
    return sum((position[i]-end[i])*direction[i] for i in range(2))>max(.5,.5*acceptance_radius)


def _candidates(alpha, beta, d):
    sa, sb, ca, cb = math.sin(alpha), math.sin(beta), math.cos(alpha), math.cos(beta)
    cab = math.cos(alpha-beta)
    paths = []
    def add(kind, t, p, q):
        paths.append((kind, (t % TAU, p, q % TAU)))
    p2 = 2+d*d-2*cab+2*d*(sa-sb)
    if p2 >= -1e-10:
        a = math.atan2(cb-ca, d+sa-sb)
        add('LSL', -alpha+a, math.sqrt(max(p2, 0.)), beta-a)
    p2 = 2+d*d-2*cab+2*d*(sb-sa)
    if p2 >= -1e-10:
        a = math.atan2(ca-cb, d-sa+sb)
        add('RSR', alpha-a, math.sqrt(max(p2, 0.)), -beta+a)
    p2 = -2+d*d+2*cab+2*d*(sa+sb)
    if p2 >= -1e-10:
        p = math.sqrt(max(p2, 0.))
        a = math.atan2(-ca-cb, d+sa+sb)-math.atan2(-2., p)
        add('LSR', -alpha+a, p, -beta+a)
    p2 = -2+d*d+2*cab-2*d*(sa+sb)
    if p2 >= -1e-10:
        p = math.sqrt(max(p2, 0.))
        a = math.atan2(ca+cb, d-sa-sb)-math.atan2(2., p)
        add('RSL', alpha-a, p, beta-a)
    c = (6-d*d+2*cab+2*d*(sa-sb))/8
    if abs(c) <= 1.:
        p = (TAU-math.acos(c)) % TAU
        t = (alpha-math.atan2(ca-cb, d-sa+sb)+p/2) % TAU
        add('RLR', t, p, alpha-beta-t+p)
    c = (6-d*d+2*cab+2*d*(-sa+sb))/8
    if abs(c) <= 1.:
        p = (TAU-math.acos(c)) % TAU
        t = (-alpha-math.atan2(ca-cb, d+sa-sb)+p/2) % TAU
        add('LRL', t, p, beta-alpha-t+p)
    return paths


def bounded_turn_path(start, heading, end, radius=60., spacing=1., end_heading=None):
    """Return N/E/down/heading/arc-length samples, including the exact endpoint.

    An unspecified arrival heading is selected from a 5-degree grid. This
    minimizes the approach length without requiring an impossible point turn.
    """
    if not all(math.isfinite(v) for v in (*start, *end, heading, radius, spacing)):
        raise ValueError('AUV path inputs must be finite')
    if radius <= 0. or spacing <= 0.:
        raise ValueError('AUV turn radius and sample spacing must be positive')
    if end[2]<.8:
        # Keep the rudder immersed through every bend. A linear interpolation
        # to a shallow goal would switch turning off halfway around the loop.
        # Finish with a straight, gentle ascent after the final bend instead.
        lead=max(20.,(.8-end[2])/math.tan(math.radians(5.))+10.)
        headings=([end_heading] if end_heading is not None else
                  [heading,math.atan2(end[1]-start[1],end[0]-start[0])]+
                  [i*TAU/72 for i in range(72)])
        safe_start=[start[0],start[1],max(.8,start[2])]
        best=None
        for final in headings:
            entry=[end[0]-lead*math.cos(final),end[1]-lead*math.sin(final),.8]
            candidate=bounded_turn_path(safe_start,heading,entry,radius,spacing,final)
            if best is None or candidate[-1][4]<best[-1][4]:best=candidate
        north,east,_,yaw,arc=best[-1]
        count=math.ceil(lead/spacing)
        for i in range(1,count+1):
            distance=lead*i/count
            best.append((north+distance*math.cos(yaw),east+distance*math.sin(yaw),
                         .8+(end[2]-.8)*i/count,yaw,arc+distance))
        best[-1]=(*map(float,end),yaw,arc+lead)
        return best
    dn, de = end[0]-start[0], end[1]-start[1]
    direction = math.atan2(de, dn)
    distance = math.hypot(dn, de)/radius
    headings = ([end_heading] if end_heading is not None else
                [heading, direction] + [i*TAU/72 for i in range(72)])
    choices = []
    for final in headings:
        for kind, lengths in _candidates((heading-direction) % TAU,
                                          (final-direction) % TAU, distance):
            choices.append((sum(lengths), kind, lengths))
    minimum_length=abs(end[2]-start[2])/math.tan(math.radians(8.))
    feasible=[item for item in choices if item[0]*radius >= minimum_length-1e-9]
    if not feasible:
        # A vertical-only request still needs a forward path to retain plane
        # authority. Add complete turns rather than commanding zero surge.
        feasible=[]
        for cost, kind, lengths in choices:
            turns=math.ceil(max(0.,minimum_length/radius-cost)/TAU)
            adjusted=(lengths[0]+turns*TAU,*lengths[1:])
            feasible.append((sum(adjusted),kind,adjusted))
    _, kind, lengths = min(feasible)
    total = radius*sum(lengths)
    north, east, yaw, arc = float(start[0]), float(start[1]), heading, 0.
    points = [(north, east, float(start[2]), yaw, arc)]
    for mode, length in zip(kind, lengths):
        count = max(1, math.ceil(length*radius/spacing))
        ds = length*radius/count
        curvature = 0. if mode == 'S' else (1. if mode == 'L' else -1.)/radius
        for _ in range(count):
            if curvature:
                next_yaw = yaw+curvature*ds
                north += (math.sin(next_yaw)-math.sin(yaw))/curvature
                east += (math.cos(yaw)-math.cos(next_yaw))/curvature
                yaw = next_yaw
            else:
                north += ds*math.cos(yaw)
                east += ds*math.sin(yaw)
            arc += ds
            down = start[2]+(end[2]-start[2])*min(1., arc/max(total, 1e-9))
            points.append((north, east, down, yaw, arc))
    if math.hypot(north-end[0], east-end[1]) > 1e-6:
        raise ValueError('AUV path endpoint consistency failure')
    points[-1] = (*map(float, end), yaw, arc)
    return points


def track_bounded_path(points, cursor, position, lookahead=10.):
    """Advance locally in path order; never jump across a looping approach."""
    if lookahead <= 0. or not all(math.isfinite(v) for v in (*position, lookahead)):
        raise ValueError('Invalid AUV path tracking inputs')
    # Navigation updates are frequent. Search a bounded arc-length window so
    # an intersection cannot jump directly to the final waypoint approach.
    if not points:
        raise ValueError('Cannot track an empty bounded path')
    cursor=max(0,min(int(cursor),len(points)-1))
    stop = min(cursor+1,len(points)-1)
    while stop < len(points)-1 and points[stop][4]-points[cursor][4] <= 20.:
        stop += 1
    cursor = min(range(cursor, stop+1),
                 key=lambda i: math.hypot(points[i][0]-position[0], points[i][1]-position[1]))
    index = cursor
    while index < len(points)-1 and points[index][4] < points[cursor][4]+lookahead:
        index += 1
    target = points[index]
    course = math.atan2(target[1]-position[1], target[0]-position[0])
    normal = (-math.sin(points[cursor][3]), math.cos(points[cursor][3]))
    cross = ((position[0]-points[cursor][0])*normal[0]+
             (position[1]-points[cursor][1])*normal[1])
    down=target[2]
    if points[-1][2]<.8 and points[cursor][2]>=.8:
        down=max(.8,down)  # Course preview may cross the final bend; depth may not.
    return cursor, dict(course=course, down=down, cross_track=cross)
