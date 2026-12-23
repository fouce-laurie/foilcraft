"""Two isolated, controllable ballast chambers; water volume is persistent state.

Effective flow model, not a pump/pressure calibration. Box water surfaces use
quasi-static gravity. No slosh or gas/elastic compensation dynamics are claimed.
"""
from copy import deepcopy
from functools import lru_cache
import itertools
import math
import numpy as np
from scipy.spatial import ConvexHull
from .rigid_body import rotation_321
from .buoyancy import full_displacement_volume


def configure(parameters, enabled=None):
    p = parameters
    cfg = p.get('drainage', {})
    if enabled is not None:
        cfg['enable'] = bool(enabled)
    p['drainage'] = cfg
    if not cfg.get('enable', False):
        return p
    rho = float(p['env']['rho'])
    dry = float(p['ballast']['dry_mass'])
    displacement = full_displacement_volume(p)
    if abs(float(p['buoy']['full_volume'])-displacement)>1e-9:
        raise ValueError('Configured buoyancy full_volume does not match the closed STL and lookup table')
    capacity = np.asarray(cfg['capacity_m3'], float)
    if np.all(capacity < 0):
        capacity = np.full(2, (displacement-dry/rho)/2)
    if capacity.shape != (2,) or not np.isfinite(capacity).all() or np.min(capacity) <= 0:
        raise ValueError('Two positive drainage capacities are required')
    length, width = map(float, cfg['equivalent_chamber_length_width_m'])
    if min(length,width)<=0:
        raise ValueError('Chamber dimensions must be positive')
    cfg['capacity_m3'] = capacity.tolist()
    cfg['dimensions_m'] = [[length,width,float(v/(length*width))] for v in capacity]
    for key in ('pump_flow_m3_s','fill_flow_m3_s','outlet_diameter_m','pickup_clearance_m'):
        values=np.asarray(cfg[key],float)
        if values.shape!=(2,) or not np.isfinite(values).all() or np.min(values)<=0:
            raise ValueError(key+' requires two positive finite values')
    centers=np.asarray(cfg['centers_b_m'],float)
    directions=np.asarray(cfg['outlet_directions_b'],float)
    if centers.shape!=(2,3) or directions.shape!=(2,3) or not np.isfinite(centers).all() or not np.isfinite(directions).all():
        raise ValueError('Chamber centers/outlet directions must be finite 2x3 arrays')
    norms=np.linalg.norm(directions,axis=1)
    if np.min(norms)<=0:raise ValueError('Pump outlet direction cannot be zero')
    cfg['outlet_directions_b']=(directions/norms[:,None]).tolist()
    fraction=np.asarray(cfg['initial_fill_fraction'],float)
    if fraction.shape!=(2,) or not np.isfinite(fraction).all() or np.min(fraction)<0 or np.max(fraction)>1:
        raise ValueError('Initial fill fractions must be in [0,1]')
    cfg.setdefault('volumes_m3',(capacity*fraction).tolist())
    volumes=np.asarray(cfg['volumes_m3'],float)
    if volumes.shape!=(2,) or not np.isfinite(volumes).all() or np.any(volumes<0) or np.any(volumes>capacity):
        raise ValueError('Water volumes outside chamber capacity')
    cfg.setdefault('pump_wrench_b',[0.]*6)
    p['ballast']['mass_front'],p['ballast']['mass_rear']=(rho*volumes).tolist()
    # Use geometric buoyancy and actual dry+water mass, never force B=W.
    p['buoy']['full_submerged_neutral_enable']=False
    p['ballast']['use_tank_wrench']=False
    p['ballast']['external_displacement_volume_enable']=False
    return p


def _fraction(dimensions,normal,cut):
    """Exact box volume fraction on the water side normal.dot(x)>=cut."""
    widths=np.sort(np.abs(np.asarray(normal))*np.asarray(dimensions))
    t=float(widths.sum()/2-cut)
    if t<=0:return 0.
    if t>=widths.sum():return 1.
    reflect=t>widths.sum()/2
    if reflect:t=float(widths.sum()-t)
    a,b,c=map(float,widths)
    def positive_mean(z):
        if z<=0:return 0.
        if z>=a+b:return z-(a+b)/2
        if a<1e-14:return z*z/(2*b)
        if z<=a:return z**3/(6*a*b)
        if z<=b:return (3*z*z-3*a*z+a*a)/(6*b)
        return ((3*z*z-3*a*z+a*a)-(z-b)**3/a)/(6*b)
    value=float(np.clip((positive_mean(t)-positive_mean(t-c))/c,0,1))
    return 1-value if reflect else value


@lru_cache(maxsize=128)
def box_water(dimensions,normal,volume):
    """Water CG/inertia per unit density, with exact convex clipping moments."""
    d=np.asarray(dimensions,float);n=np.asarray(normal,float);cap=float(np.prod(d))
    vertices=np.array(list(itertools.product((-.5,.5),repeat=3)))*d
    projections=vertices@n
    if volume<=0:return np.zeros(3),np.zeros((3,3)),float(max(projections))
    if volume>=cap-1e-12:
        return np.zeros(3),volume/12*np.diag([d[1]**2+d[2]**2,d[0]**2+d[2]**2,d[0]**2+d[1]**2]),float(min(projections))
    lo,hi=float(min(projections)),float(max(projections))
    for _ in range(40):
        cut=(lo+hi)/2
        if cap*_fraction(d,n,cut)>volume:lo=cut
        else:hi=cut
    cut=(lo+hi)/2;s=projections-cut
    points=[v for v,h in zip(vertices,s) if h>=0]
    for a in range(8):
        for b in range(a+1,8):
            if np.count_nonzero(vertices[a]!=vertices[b])==1 and s[a]*s[b]<0:
                points.append(vertices[a]+s[a]/(s[a]-s[b])*(vertices[b]-vertices[a]))
    points=np.unique(np.asarray(points),axis=0)
    if len(points)<4:raise ValueError('Degenerate chamber water geometry')
    hull=ConvexHull(points);v=0.;first=np.zeros(3);second=np.zeros((3,3));inside=points.mean(axis=0)
    for face in hull.simplices:
        a,b,c=points[face]
        if np.dot(np.cross(b-a,c-a),(a+b+c)/3-inside)<0:b,c=c,b
        dv=float(np.dot(a,np.cross(b,c))/6);summ=a+b+c
        v+=dv;first+=dv*summ/4
        second+=dv/20*(np.outer(a,a)+np.outer(b,b)+np.outer(c,c)+np.outer(summ,summ))
    if v<=0:raise ValueError('Nonpositive clipped water volume')
    first*=volume/v;second*=volume/v;cg=first/volume
    origin=np.trace(second)*np.eye(3)-second
    central=origin-volume*((cg@cg)*np.eye(3)-np.outer(cg,cg))
    return cg,(central+central.T)/2,cut


def water_properties(p,normal,dry_cg):
    cfg=p['drainage'];rho=p['env']['rho'];volumes=np.asarray(cfg['volumes_m3'])
    centers=np.asarray(cfg['centers_b_m'],float);positions=[];inertias=[]
    for i in range(2):
        cg,I,_=box_water(tuple(cfg['dimensions_m'][i]),tuple(normal),float(volumes[i]))
        positions.append(centers[i]+cg);inertias.append(rho*I)
    positions=np.asarray(positions)
    if cfg.get('preserve_dry_cg',True) and volumes.sum()>0:
        center=volumes@positions/volumes.sum()
        positions+=np.asarray(dry_cg)-center
    return positions,inertias


class TwoChambers:
    def __init__(self,p):
        self.p=configure(p);self.cfg=self.p['drainage']
        self.volume=np.asarray(self.cfg['volumes_m3'],float).copy()
        self.capacity=np.asarray(self.cfg['capacity_m3'],float)
        self.pump_flow=np.zeros(2);self.net_flow=np.zeros(2)
        self.valves=np.zeros(2,dtype=bool);self.drainable=np.zeros(2)

    def advance(self,state,dt,command=None):
        if not math.isfinite(dt) or dt<=0:raise ValueError('Positive physical dt required')
        x=np.asarray(state);R=rotation_321(*x[3:6]);normal=R[2]
        controls=np.zeros(2) if command is None else np.asarray(command[:2],float)
        valves=np.zeros(2,dtype=bool) if command is None else np.asarray(command[2:],dtype=bool)
        if not np.isfinite(controls).all():raise ValueError('Nonfinite pump target')
        controls=np.clip(controls,0,1);wrench=np.zeros(6)
        for i in range(2):
            center=np.asarray(self.cfg['centers_b_m'][i]);d=np.asarray(self.cfg['dimensions_m'][i])
            pickup=center+np.array([0,0,d[2]/2-self.cfg['pickup_clearance_m'][i]])
            _,_,relative_level=box_water(tuple(d),tuple(normal),float(self.volume[i]))
            level=relative_level+normal@center
            residual=self.capacity[i]*_fraction(d,normal,float(normal@(pickup-center)))
            available=max(0.,self.volume[i]-residual)
            wet=float(np.clip((normal@pickup-level)/self.cfg['outlet_diameter_m'][i],0,1))
            q=min(self.cfg['pump_flow_m3_s'][i]*controls[i]*wet,available/dt)
            # Independent normally closed inlets. Effective fill flow is provisional;
            # an inlet exposed to air cannot supply water.
            port=center+np.array([0,0,d[2]/2])
            submerged=x[2]+normal@port>self.p['surface']['waterline_depth']
            fill=min(self.cfg['fill_flow_m3_s'][i]*bool(valves[i])*submerged,
                     max(0.,self.capacity[i]-self.volume[i])/dt)
            self.net_flow[i]=fill-q;self.pump_flow[i]=q
            self.volume[i]=np.clip(self.volume[i]+dt*self.net_flow[i],0,self.capacity[i])
            self.drainable[i]=max(0.,self.volume[i]-residual)
            outlet=center+np.array([0,0,d[2]/2])
            area=math.pi*(self.cfg['outlet_diameter_m'][i]/2)**2
            force=-self.p['env']['rho']*q*q/area*np.asarray(self.cfg['outlet_directions_b'][i])
            wrench[:3]+=force;wrench[3:]+=np.cross(outlet,force)
        self.valves=valves
        self.cfg['volumes_m3']=self.volume.tolist();self.cfg['pump_wrench_b']=wrench.tolist()
        self.p['ballast']['mass_front'],self.p['ballast']['mass_rear']=(self.p['env']['rho']*self.volume).tolist()
        return wrench

    def feedback(self):
        return [*self.volume,*self.capacity,*self.drainable,*self.net_flow,*self.pump_flow,
                *self.valves.astype(float),float(self.p['env']['rho']*sum(self.volume))]


def apply_feedback(p,volumes,pump_flows):
    """Update the controller's model from measured/estimated physical feedback."""
    cfg=p['drainage'];v=np.asarray(volumes,float);flows=np.asarray(pump_flows,float)
    capacity=np.asarray(cfg['capacity_m3']);
    if v.shape!=(2,) or flows.shape!=(2,) or not np.isfinite(v).all() or not np.isfinite(flows).all() or np.any(v<0) or np.any(v>capacity+1e-8) or np.any(flows<0):
        raise ValueError('Invalid ballast water/flow feedback')
    cfg['volumes_m3']=np.clip(v,0,capacity).tolist();wrench=np.zeros(6)
    cfg['measured_pump_flow_m3_s']=flows.tolist()
    for i in range(2):
        area=math.pi*(cfg['outlet_diameter_m'][i]/2)**2
        force=-p['env']['rho']*flows[i]**2/area*np.asarray(cfg['outlet_directions_b'][i])
        outlet=(np.asarray(cfg['outlet_positions_b_m'][i]) if 'outlet_positions_b_m' in cfg else
                np.asarray(cfg['centers_b_m'][i])+np.array([0,0,cfg['dimensions_m'][i][2]/2]))
        wrench[:3]+=force;wrench[3:]+=np.cross(outlet,force)
    cfg['pump_wrench_b']=wrench.tolist()
    p['ballast']['mass_front'],p['ballast']['mass_rear']=(p['env']['rho']*v).tolist()
