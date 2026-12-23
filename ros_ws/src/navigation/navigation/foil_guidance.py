"""Forward flying return paths with a settled, straight waypoint approach."""
import math
from .auv_guidance import bounded_turn_path,track_bounded_path,_candidates


def _approach_options(start, course, goal, radius, straight, heading=None, preferred=None):
    bearing = math.atan2(goal[1]-start[1], goal[0]-start[0])
    settle=min(straight,.35*math.dist(start[:2],goal[:2]))
    headings=([heading] if heading is not None else
              [*([preferred] if preferred is not None else []),course,bearing,
               *[i*math.pi/36. for i in range(72)]])
    for final in headings:
        entry = [goal[0]-settle*math.cos(final), goal[1]-settle*math.sin(final), 1.]
        direction=math.atan2(entry[1]-start[1],entry[0]-start[0])
        distance=math.dist(start[:2],entry[:2])/radius
        choices=_candidates((course-direction)%(2*math.pi),
                            (final-direction)%(2*math.pi),distance)
        # Rank geometry analytically; sample only the selected path. This
        # keeps a two-leg search out of the control/ROS callback time budget.
        kind,lengths=min(choices,key=lambda item:sum(item[1]))
        cost=radius*sum(lengths)+settle
        turn=sum(length for mode,length in zip(kind,lengths) if mode!='S')
        excess=radius*max(0.,turn-abs(math.remainder(final-course,2*math.pi)))
        yield cost,final,entry,settle,excess


def foil_approach_path(position, course, end, radius=200., straight=200., end_heading=None,
                       next_end=None):
    values=[*position[:2],course,*end[:2],radius,straight]
    if end_heading is not None:values.append(end_heading)
    if next_end is not None:values.extend(next_end[:2])
    if not all(math.isfinite(v) for v in values) or radius<=0. or straight<0.:
        raise ValueError('Invalid FOIL approach geometry')
    # End the bend before the waypoint so lateral errors can settle. Foil
    # immersion remains owned by the height controller, independently of z.
    start=[*position[:2],1.]
    goal=[*end[:2],1.]
    preferred=None
    if next_end is not None and math.dist(goal[:2],next_end[:2])>1e-6:
        incoming=math.atan2(goal[1]-start[1],goal[0]-start[0])
        outgoing=math.atan2(next_end[1]-goal[1],next_end[0]-goal[0])
        preferred=incoming+.5*math.remainder(outgoing-incoming,2*math.pi)
    options=[]
    for cost,final,entry,settle,excess in _approach_options(start,course,goal,radius,straight,
                                                         end_heading,preferred):
        onward=0.
        if preferred is not None:
            onward=min(item[0]+item[4] for item in
                       _approach_options(goal,final,next_end,radius,straight))
        # Additional turning beyond the net heading change means opposing
        # arcs (or complete circles). Their sway/yaw transient has a real
        # settling cost; saving a metre must not introduce an abrupt S bend.
        score=cost+onward+(excess if preferred is not None else 0.)
        options.append((score,cost,final,entry,settle))
    # The angular bisector is a candidate, not a mandatory arrival attitude.
    # On a short S bend, imposing it can add an avoidable complete circle.
    _,_,final,entry,settle=min(options,key=lambda item:(item[0],item[1]))
    best=bounded_turn_path(start,course,entry,radius,end_heading=final)
    north, east, _, yaw, arc = best[-1]
    count = math.ceil(settle)
    for i in range(1,count+1):
        distance = settle*i/count
        best.append((north+distance*math.cos(yaw),east+distance*math.sin(yaw),
                     1.,yaw,arc+distance))
    best[-1] = (*goal,yaw,arc+settle)
    return best


def track_foil_path(points,cursor,position,lookahead=60.,velocity=None):
    cursor,reference=track_bounded_path(points,cursor,[*position[:2],1.],lookahead)
    # Follow the local tangent plus cross-track correction. Point pursuit
    # cuts inside a curve by R*(1-cos(lookahead/R)); at 10 m/s that bias can
    # exceed the entire waypoint radius even on a perfectly tracked arc.
    terminal=len(points)-1
    while terminal>0 and abs(points[terminal-1][3]-points[-1][3])<1e-9:
        terminal-=1
    correction=reference['cross_track']
    if cursor>=terminal:
        # A fixed long LOS accepts a finite parallel offset under unknown
        # lateral load. Tighten only the settled terminal straight, leaving
        # the curved approach's anticipation and damping unchanged.
        remaining=points[-1][4]-points[cursor][4]
        lookahead=min(lookahead,max(8.,.4*remaining))
        if velocity is not None:
            yaw=points[cursor][3]
            cross_rate=-math.sin(yaw)*velocity[0]+math.cos(yaw)*velocity[1]
            # Brake the measured closing motion before crossing the line.
            # Position-only tightening otherwise reverses its turn demand
            # after the hull has already accumulated lateral momentum.
            correction+=3.*cross_rate
    reference['course']=points[cursor][3]-math.atan2(correction,lookahead)
    return cursor,reference
