"""V8 submerged-volume integration and lookup-table interpolation."""
from functools import lru_cache
from pathlib import Path
import re, struct
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.io import loadmat

@lru_cache(maxsize=3)
def _table(path):
    t=loadmat(path,squeeze_me=True,struct_as_record=False)['lookup']
    axes=tuple(np.asarray(getattr(t,n),float).reshape(-1) for n in ('pitch_axis','roll_axis','height_axis'))
    return t, axes, RegularGridInterpolator(axes,np.asarray(t.volume_grid,float),bounds_error=False,fill_value=np.nan), [RegularGridInterpolator(axes,np.asarray(t.moment_body_grid,float)[:,:,:,i],bounds_error=False,fill_value=np.nan) for i in range(3)], RegularGridInterpolator(axes[:2],np.asarray(t.contact_max_body,float),bounds_error=False,fill_value=np.nan)

def _stl_triangles(path,scale,origin):
    data=Path(path).read_bytes()
    n=struct.unpack_from('<I',data,80)[0] if len(data)>=84 else -1
    if n>=0 and len(data)==84+50*n:
        raw=np.frombuffer(data,dtype=np.dtype([('normal','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')]),offset=84,count=n)['v'].astype(float)
    else:
        text=data.decode('ascii',errors='ignore'); vals=np.asarray([float(x) for x in re.findall(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?',text)],float)
        # ASCII STL also contains facet normals; select vertex records directly.
        verts=np.asarray([[float(x) for x in row] for row in re.findall(r'vertex\s+([-+\deE.]+)\s+([-+\deE.]+)\s+([-+\deE.]+)',text)],float)
        if not len(verts): raise ValueError(f'Cannot parse STL {path}')
        raw=verts.reshape(-1,3,3)
    return raw*scale-np.asarray(origin,float)[None,None,:]

@lru_cache(maxsize=2)
def _mesh(path,scale,ox,oy,oz):
    tri=_stl_triangles(path,scale,(ox,oy,oz)); a,b,c=tri[:,0],tri[:,1],tri[:,2]
    v=np.sum(np.einsum('ij,ij->i',a,np.cross(b,c)))/6
    if not np.isfinite(v) or abs(v)<1e-12: raise ValueError('Invalid closed displacement STL volume')
    cb=np.sum((np.einsum('ij,ij->i',a,np.cross(b,c))/6)[:,None]*(a+b+c)/4,axis=0)/v
    return tri,np.sign(v),abs(v),cb

def full_displacement_volume(params):
    """Return the closed-STL volume after checking the active buoyancy lookup."""
    b=params['buoy']
    _,_,mesh_volume,_=_mesh(str(b['mesh_path']),float(b['mesh_length_scale']),*map(float,b['body_origin_mesh']))
    table=_table(str(b['lookup_path']))[0]
    lookup_volume=float(table.full_volume)
    if abs(mesh_volume-lookup_volume)>1e-9:
        raise ValueError(f'Displacement STL/lookup volume mismatch: {mesh_volume:.12g} vs {lookup_volume:.12g} m^3')
    return lookup_volume

def clip_mesh_submerged(triangles, normal, offset, full_volume=None, full_center=None, orientation=1.):
    """Clip oriented triangles by n·x+offset>=0 and integrate volume/moment."""
    tri=np.asarray(triangles,float); n=np.asarray(normal,float).reshape(3); scale=np.linalg.norm(n)
    if scale<=np.finfo(float).eps: raise ValueError('Waterplane normal cannot be zero')
    n=n/scale; offset=float(offset)/scale; ref=-offset*n
    a,b,c=tri[:,0],tri[:,1],tri[:,2]; d=np.stack([a@n+offset,b@n+offset,c@n+offset],axis=1); inside=d>=0; count=inside.sum(axis=1)
    if np.all(count==3): return float(full_volume),np.asarray(full_center,float),1.
    if np.all(count==0): return 0.,np.asarray(full_center,float),0.
    volume=0.; moment=np.zeros(3)
    def add(p,q,r):
        nonlocal volume,moment
        p=p-ref; q=q-ref; r=r-ref; dv=np.einsum('ij,ij->i',p,np.cross(q,r))/6
        volume+=dv.sum(); moment+=np.sum(dv[:,None]*(p+q+r)/4,axis=0)
    full=count==3
    if full.any(): add(a[full],b[full],c[full])
    # Cyclic rotations preserve face winding, matching MATLAB clipping order.
    pts=(a,b,c); ds=(d[:,0],d[:,1],d[:,2])
    for k in range(3):
        order=((k+i)%3 for i in range(3)); i,j,l=order
        one=(count==1)&inside[:,k]; two=(count==2)&~inside[:,k]; mask=one|two
        if not mask.any(): continue
        p,q,r=pts[i][mask],pts[j][mask],pts[l][mask]; dp,dq,dr=ds[i][mask],ds[j][mask],ds[l][mask]
        pq=p+(dp/(dp-dq))[:,None]*(q-p); pr=p+(dp/(dp-dr))[:,None]*(r-p); single=one[mask]; double=two[mask]
        if single.any(): add(p[single],pq[single],pr[single])
        if double.any(): add(pq[double],q[double],r[double]); add(pq[double],r[double],pr[double])
    v=orientation*volume
    if not np.isfinite(v) or v< -1e-10 or (full_volume is not None and v>full_volume+1e-8): raise ValueError(f'Clipped mesh volume invalid: {v}')
    v=float(np.clip(v,0,full_volume if full_volume is not None else np.inf))
    cb=ref+moment/volume if v>1e-12 and abs(volume)>1e-12 else np.asarray(full_center,float)
    return v,cb,v/float(full_volume)

def mesh_buoyancy(eta, params):
    b=params['buoy']; surface=params['surface']; tri,orient,full,center=_mesh(str(b['mesh_path']),float(b['mesh_length_scale']),*map(float,b['body_origin_mesh']))
    if not surface['enable']: return full,center.copy(),1.,{'source':'stl','full_volume':full,'full_center_b':center}
    phi,theta=float(eta[3]),float(eta[4]); normal=np.array([-np.sin(theta),np.cos(theta)*np.sin(phi),np.cos(theta)*np.cos(phi)])
    if params.get('native_v14',{}).get('enable',False):
        from .v14_native import clip_mesh
        V,cb,imm=clip_mesh(tri,normal,float(eta[2])-surface['waterline_depth'],orient,full,center,b['mesh_path'])
    else:
        V,cb,imm=clip_mesh_submerged(tri,normal,float(eta[2])-surface['waterline_depth'],full,center,orient)
    return V,cb,imm,{'source':'stl','full_volume':full,'full_center_b':center}

@lru_cache(maxsize=3)
def _compact_table(path):
    t,axes,*_=_table(path)
    return axes, np.concatenate([np.asarray(t.volume_grid,float)[...,None],
                                 np.asarray(t.moment_body_grid,float)],axis=3), np.asarray(t.contact_max_body,float)


def _linear_value(axes,values,point):
    """Same multilinear interpolation; share corner weights across channels."""
    indices=[];fractions=[]
    for axis,value in zip(axes,point):
        if not np.isfinite(value) or value<axis[0] or value>axis[-1]:
            return np.full(values.shape[len(axes):],np.nan)
        i=min(max(int(np.searchsorted(axis,value))-1,0),len(axis)-2)
        indices.append(i);fractions.append((value-axis[i])/(axis[i+1]-axis[i]))
    result=0.
    for corner in range(1<<len(axes)):
        weight=1.;index=[]
        for dim,(i,fraction) in enumerate(zip(indices,fractions)):
            upper=(corner>>dim)&1
            index.append(i+upper);weight*=fraction if upper else 1.-fraction
        result=result+weight*values[tuple(index)]
    return result


def _raw_lookup(eta,params,pitch=None,roll=None):
    b=params['buoy']; t,axes,vi,mi,ci=_table(str(b['lookup_path']))
    pitch=float(np.rad2deg(eta[4])) if pitch is None else pitch; roll=float(np.rad2deg(eta[3])) if roll is None else roll
    _,grid,contact=_compact_table(str(b['lookup_path']))
    height=float(eta[2])-params['surface']['waterline_depth']+float(_linear_value(axes[:2],contact,[pitch,roll]))
    if height<=axes[2][0]: return 0.,np.asarray(t.full_center_b,float).reshape(3),0.,height
    if height>=axes[2][-1]: return float(t.full_volume),np.asarray(t.full_center_b,float).reshape(3),1.,height
    values=_linear_value(axes,grid,[pitch,roll,height]); V=float(values[0]); moment=values[1:]; cb=moment/V if V>1e-12 else np.asarray(t.full_center_b,float).reshape(3)
    return V,cb,V/float(t.full_volume),height

def lookup_buoyancy(eta,params):
    """MATLAB `auv_lookup_buoyancy` equivalent, including symmetry and STL edge policy."""
    if params.get('native_v14',{}).get('model_version')==15:
        from .v15_native import lookup_buoyancy as lookup_v15
        return lookup_v15(eta,params)
    eta=np.asarray(eta,float).reshape(-1); b=params['buoy']; t,axes,*_=_table(str(b['lookup_path']))
    pitch,roll=np.rad2deg(eta[4]),np.rad2deg(eta[3]); lo,hi=axes[0][[0,-1]],axes[1][[0,-1]]
    inside=lo[0]<=pitch<=lo[1] and hi[0]<=roll<=hi[1]
    if not inside and params.get('native_v14',{}).get('enable',False) and params['geom']['lateral_symmetry_enable']:
        unsymmetric=dict(params,geom=dict(params['geom'],lateral_symmetry_enable=False))
        va,ca,_,meta=lookup_buoyancy(eta,unsymmetric)
        reflected=eta.copy();reflected[3]*=-1
        vb,cb,_,_=lookup_buoyancy(reflected,unsymmetric)
        volume=(va+vb)/2
        center=(va*ca+vb*cb*np.array([1,-1,1]))/(2*volume) if volume>1e-12 else np.asarray(t.full_center_b,float).reshape(3)
        return volume,center,volume/float(t.full_volume),meta
    def raw(e,p=None,r=None): return _raw_lookup(e,params,p,r)
    if not inside:
        if b['lookup_outside_policy'].lower()!='mesh': raise ValueError(f'Pose outside lookup domain: pitch={pitch:.3f}, roll={roll:.3f}')
        Vm,cm,im,meta=mesh_buoyancy(eta,params); bp=np.clip(pitch,*lo); br=np.clip(roll,*hi); distance=max(abs(pitch-bp),abs(roll-br)); blend=float(b['lookup_boundary_blend_deg'])
        if distance<blend:
            Vl,cl,_,h=raw(eta,bp,br); w=(distance/blend)**2*(3-2*distance/blend); V=(1-w)*Vl+w*Vm; cb=((1-w)*Vl*cl+w*Vm*cm)/V if V>1e-12 else np.asarray(_table(str(b['lookup_path']))[0].full_center_b,float).reshape(3); src='lookup_stl_boundary_blend'
        else: V,cb,src=Vm,cm,'stl_outside_lookup_domain'; w=1.; h=np.nan
    else: V,cb,_,h=raw(eta); src='csv_trilinear_volume_moment'; w=0.
    full=float(t.full_volume)
    if params['geom']['lateral_symmetry_enable']:
        va,ca=V,cb.copy(); refl=eta.copy(); refl[3]*=-1
        vb,cr,_,_=raw(refl,bp if not inside else None,br if not inside else None)
        V=(va+vb)/2
        if V>1e-12: cb=(va*ca+vb*cr*np.array([1,-1,1]))/(2*V)
        else: cb=np.asarray(t.full_center_b,float).reshape(3)
    return float(V),np.asarray(cb),float(V/full),{'source':src,'inside_table_angles':inside,'submergence_height_m':h,'full_volume':full,'mesh_blend_weight':w}
