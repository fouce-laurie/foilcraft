"""Original V14 generated RHS as a standalone onboard mathematics library.

The 14-state ABI retains the original water/air states. ROS control has measured
water volume; absent an air sensor, it estimates vented atmospheric air. Exact
frozen-state verification supplies both states explicitly, never plant truth to
an operating controller. No simulator, Octave or network is imported here.
"""
from functools import lru_cache
from pathlib import Path
import ctypes,json
import numpy as np
from scipy.io import loadmat
from .parameters import _data_directory
from .rigid_body import rotation_321
from .buoyancy import lookup_buoyancy

@lru_cache(maxsize=1)
def runtime():
    from ament_index_python.packages import get_package_prefix
    library=Path(get_package_prefix('auv14_model'))/'lib/libv14_control_rhs.so'
    lib=ctypes.CDLL(str(library))
    array=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    lib.v14_rhs.argtypes=[array]*7+[ctypes.c_char_p]
    lib.v14_rhs.restype=ctypes.c_int
    lib.v14_clip.argtypes=[array,array,array,ctypes.c_int,array,ctypes.c_double,ctypes.c_double,ctypes.c_double,array,ctypes.c_char_p,array,ctypes.c_char_p]
    lib.v14_clip.restype=ctypes.c_int
    data=_data_directory()
    packed=np.asarray(loadmat(data/'v14_native_parameters.mat')['packed'],float).ravel()
    layout={v['path']:(int(v['offset']),int(v['count'])) for v in json.loads((data/'v14_native_layout.json').read_text())}
    return lib,packed,layout

def clip_mesh(tri,normal,depth,orientation,volume,center,token):
    lib,_,_=runtime();vertices=[np.ascontiguousarray(tri[:,i,:].ravel(order='F')) for i in range(3)]
    result=np.zeros(5);error=ctypes.create_string_buffer(2048)
    if lib.v14_clip(*vertices,len(tri),np.ascontiguousarray(normal),depth,orientation,volume,np.ascontiguousarray(center),str(token).encode(),result,error):
        raise ValueError(error.value.decode())
    return result[0],result[1:4],result[4]

def evaluate(state,values,parameters,geometric):
    lib,_,_=runtime();arrays=[np.ascontiguousarray(v,dtype=float) for v in (state,values,parameters,geometric)]
    if [a.size for a in arrays]!=[14,27,1728,7]:raise ValueError('Original V14 numerical ABI mismatch')
    derivative=np.zeros(14);tau=np.zeros(6);mass=np.zeros(36);error=ctypes.create_string_buffer(2048)
    if lib.v14_rhs(*arrays,derivative,tau,mass,error):raise ValueError(error.value.decode())
    if not np.isfinite(derivative).all():raise ValueError('Nonfinite original V14 derivative')
    return derivative,tau,mass.reshape((6,6),order='F')

def state_transition(state,command,dt,p,ballast=None,return_diagnostics=True,fold_rates=None,fold_accels=None,evaluation_cache=None):
    x=np.asarray(state,float).reshape(12);u=np.asarray(command,float).reshape(12)
    if not np.isfinite(np.r_[x,u,dt]).all() or dt<=0:raise ValueError('Invalid V14 control input')
    cfg=p['native_v14']
    is_v15=cfg.get('model_version',14)==15
    if is_v15:
        from . import v15_native
        _,base,layout=v15_native.runtime()
    else:
        _,base,layout=runtime()
    packed=base.copy()
    def set_value(key,value):
        offset,count=layout[key];a=np.asarray(value,float).ravel(order='F')
        if a.size!=count:raise ValueError('V14 parameter shape: '+key)
        packed[offset:offset+count]=a
    def get_value(key):
        offset,count=layout[key];return base[offset:offset+count]
    # Runtime actuator geometry/switches must reach the original numerical
    # model as well as the Python geometry used by the controller.
    set_value('geom.prop.offset_rear_tip_b',p['geom']['prop']['offset_rear_tip_b'])
    set_value('rudder.enable',float(p['rudder']['enable']))
    set_value('glide_tail.enable',float(p['glide_tail']['enable']))
    set_value('env.current_n',p['env']['current_n'])
    for key,value in cfg.get('parameter_overrides',{}).items():set_value(key,value)
    capacity=float(get_value('flood.capacity_m3')[0])
    water=float(np.sum(p.get('drainage',{}).get('volumes_m3',[capacity])))
    air=float(cfg.get('air_content_m3',max(capacity-water,0.)))
    full=np.r_[x,np.clip(water,0,capacity),max(air,0.)]
    total=np.asarray(p['takeoff'].get('main_foil_total_incidence_deg',[u[4],u[4],u[5],u[5]]),float)
    install=np.asarray(get_value('geom.main_wing_installation_deg')) if 'geom.main_wing_installation_deg' in layout else np.full(4,4.)
    # ROS commands and feedback are total angles; original V14 uses physical flaps.
    values=np.zeros(27);values[:4]=u[:4];values[8:13]=[p['fixed_prop']['rpm'],u[8],u[9],u[10],u[11]]
    if 'measured_fold_deg' in cfg:values[:2]=cfg['measured_fold_deg']
    values[13:17]=np.clip(total-install,-20.,20.);values[17:19]=u[6:8]
    flows=np.asarray(p.get('drainage',{}).get('measured_pump_flow_m3_s',[0.,0.]))
    maxflow=np.asarray(get_value('flood.pumps.rated_flow_m3_s'))
    if maxflow.size==1:maxflow=np.repeat(maxflow,2)
    values[19:21]=np.clip(flows/maxflow,0,1);values[21:23]=1.
    if is_v15: values[21:23]=float(p.get('drainage',{}).get('circuit_enabled',True))
    if is_v15:
        # Water and flow are measured. The controller currently has no
        # independent measurement of longitudinal water motion or pump priming.
        if packed[layout['flood.internal.enable'][0]]:
            full=np.r_[full,cfg.get('estimated_slosh_state',[0.,0.]),np.maximum(flows,0.)]
        if packed[layout['flood.two_phase.enable'][0]]:
            full=np.r_[full,cfg.get('estimated_pump_air_state',[0.,0.,1.,1.])]
    tr=p['transition'];values[23:25]=fold_rates if fold_rates is not None else [tr.get('fold_rate_f',0.),tr.get('fold_rate_r',0.)]
    if 'measured_fold_rates_rad_s' in cfg:values[23:25]=cfg['measured_fold_rates_rad_s']
    values[25:27]=fold_accels if fold_accels is not None else [tr.get('fold_accel_f',0.),tr.get('fold_accel_r',0.)]
    if 'measured_fold_accelerations_rad_s2' in cfg:values[25:27]=cfg['measured_fold_accelerations_rad_s2']
    values[23:27]=np.nan_to_num(values[23:27])
    def environment():
        lookup=v15_native.lookup_buoyancy if is_v15 else lookup_buoyancy
        volume,center,imm,_=lookup(x[:6],p)
        force=-float(get_value('env.rho')[0])*float(get_value('env.g')[0])*volume*rotation_321(*x[3:6])[2]
        return np.r_[force,np.cross(center,force),imm]
    key='v15_geometric_environment' if is_v15 else 'v14_geometric_environment'
    if evaluation_cache is not None:
        if key not in evaluation_cache:evaluation_cache[key]=environment()
        geometric=evaluation_cache[key]
    else:geometric=environment()
    numerical_rhs=v15_native.evaluate if is_v15 else evaluate
    derivative,tau,mass=numerical_rhs(full,values,packed,geometric)
    if not return_diagnostics:return derivative[:12]
    return derivative[:12],{'nu_dot':derivative[6:12],'mass_kg':float(p['mass'].get('hull',0.)+water*p['env']['rho']),
        'tau':tau,'M':mass,'native_v14':True,'model_version':15 if is_v15 else 14,
        'water_air_state':full[12:14], 'water_air_derivative':derivative[12:14]}
