"""V14 display geometry, with the same scaling and reference frames as MATLAB."""
from pathlib import Path
import json
import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parent
def rx(a):return Rotation.from_rotvec([a,0,0]).as_matrix()
def ry(a):return Rotation.from_rotvec([0,a,0]).as_matrix()
def rotation(angles):
    # Intrinsic body yaw-pitch-roll, equivalently extrinsic xyz.
    return Rotation.from_euler('xyz',angles).as_matrix()

def export_assets(P):
    ref=json.loads((ROOT.parent/'data/cad_visual_reference_20261007.json').read_text())
    raw=loadmat(ROOT.parent/'data/cad_visual_20261007.mat')
    cad={k:np.array(v,copy=True) for k,v in raw.items() if not k.startswith('__')}
    origins={};initial_rotations={}
    def scale(name,base,target,factors,Rb=None,Rt=None):
        Rb=np.eye(3) if Rb is None else Rb;Rt=np.eye(3) if Rt is None else Rt
        base=np.asarray(base);target=np.asarray(target)
        cad[name+'_vertices']=(Rt@(np.asarray(factors)[:,None]*(Rb.T@(cad[name+'_vertices']-base).T)) ).T+target
        origins[name]=target
    b=ref['geom']['hull'];t=P['geom']['hull']
    scale('hull',b['center_b'],t['center_b'],[t[k]/b[k] for k in ['L','W','H']]);origins['hull']=np.zeros(3)
    for side in ['front','rear']:
        b=ref['geom'][side];t=P['geom'][side]
        Rb=ry(-b['arm']['zero_angle']) if side=='front' else ry(b['arm']['zero_angle'])@np.diag([-1,1,-1])
        Rt=ry(-t['arm']['zero_angle']) if side=='front' else ry(t['arm']['zero_angle'])@np.diag([-1,1,-1])
        initial_rotations[side]=Rt
        for rod,key in [('primary','hinge_b'),('secondary','secondary_hinge_b')]:
            scale(side+'_'+rod,b[key],t[key],[t['arm'][k]/b['arm'][k] for k in ['L','W','H']],Rb,Rt)
        w=t['wing'];local=np.array([t['arm']['L']+w['offset_tip_local'][0],0,w['offset_tip_local'][2]])
        center=np.asarray(t['hinge_b'])+Rt@local+w['offset_tip_b']
        for wing,sign in [('port',-1),('starboard',1)]:
            old=np.asarray(b['wing']['reference_center_b'])+[0,sign*b['wing']['half_span'],0]
            new=center+Rt@np.array([0,sign*w['half_span'],0])
            scale(side+'_'+wing,old,new,[w['chord']/b['wing']['cad_original_chord'],w['span']/b['wing']['span'],w['thickness']/b['wing']['thickness']])
        if P['geom']['lateral_symmetry_enable']:
            left=origins[side+'_port'];right=origins[side+'_starboard']
            cad[side+'_starboard_vertices']=(cad[side+'_port_vertices']-left)*[1,-1,1]+right
            cad[side+'_starboard_faces']=cad[side+'_port_faces'][:,[0,2,1]]
    for wing,sign in [('port',-1),('starboard',1)]:
        rb=ref['midwing'];t=P['midwing'];Rb=rx(sign*rb['mount_angle'])@ry(rb['fixed_incidence_'+wing]);Rt=rx(sign*t['mount_angle'])@ry(t['fixed_incidence_'+wing])
        bgeom=ref['geom']['midwing'];tg=P['geom']['midwing']
        scale('mid_'+wing,rb['position_'+wing+'_b'],t['position_'+wing+'_b'],[tg[k]/bgeom[k] for k in ['chord','span','thickness']],Rb,Rt)
    if P['geom']['lateral_symmetry_enable']:
        Rp=rx(-P['midwing']['mount_angle'])@ry(P['midwing']['fixed_incidence_port']);Rs=rx(P['midwing']['mount_angle'])@ry(P['midwing']['fixed_incidence_starboard'])
        local=Rp.T@(cad['mid_port_vertices']-origins['mid_port']).T
        cad['mid_starboard_vertices']=(Rs@np.diag([1,-1,1])@local).T+origins['mid_starboard']
        cad['mid_starboard_faces']=cad['mid_port_faces'][:,[0,2,1]]
    b=ref['geom']['rear'];t=P['geom']['rear'];Rb=ry(b['arm']['zero_angle'])@np.diag([-1,1,-1]);Rt=initial_rotations['rear']
    old=np.asarray(b['hinge_b'])+Rb@np.array([b['arm']['L'],0,0])+ref['geom']['prop']['offset_rear_tip_b']
    new=np.asarray(t['hinge_b'])+Rt@np.array([t['arm']['L']+P['geom']['prop']['offset_rear_tip_local'][0],0,P['geom']['prop']['offset_rear_tip_local'][2]])+P['geom']['prop']['offset_rear_tip_b']
    bg=ref['geom']['prop'];tg=P['geom']['prop']
    scale('folding_prop',old,new,[tg['length']/bg['length'],tg['housing_diameter']/bg['housing_diameter'],tg['housing_diameter']/bg['housing_diameter']])
    bg=ref['fixed_prop'];tg=P['fixed_prop']
    scale('fixed_prop',bg['position_b'],tg['position_b'],[tg['length']/bg['length'],tg['housing_diameter']/bg['housing_diameter'],tg['housing_diameter']/bg['housing_diameter']])
    bg=ref['rudder'];tg=P['rudder'];scale('rudder',bg['position_b'],tg['position_b'],[tg['chord']/bg['chord'],1,tg['span']/bg['span']])
    # Match the MATLAB renderer's parameter-sized piston cylinders.
    for side in ['front','rear']:
        name='piston_'+side;center=np.array(P['piston'][side+'_position_b']);origins[name]=center
        angles=np.arange(24)*2*np.pi/24;radius=P['piston']['cylinder_diameter_m']/2;length=P['piston']['cylinder_length_m']
        vertices=np.array([[x,radius*np.cos(a),radius*np.sin(a)] for x in [-length/2,length/2] for a in angles]+[[-length/2,0,0],[length/2,0,0]])
        faces=[]
        for i in range(24):
            j=(i+1)%24;faces.extend([[i,j,24+i],[j,24+j,24+i],[48,j,i],[49,24+i,24+j]])
        cad[name+'_vertices']=vertices+center;cad[name+'_faces']=np.array(faces)+1
    name='glide_tail';origins[name]=np.zeros(3);chord=P['glide_tail']['chord'];span=P['glide_tail']['area']/chord
    cad[name+'_vertices']=np.array([[-1,-1,-1],[1,-1,-1],[-1,1,-1],[1,1,-1],[-1,-1,1],[1,-1,1],[-1,1,1],[1,1,1]])*[chord/2,span/2,.0005]
    cad[name+'_faces']=np.array([[1,3,4],[1,4,2],[5,6,8],[5,8,7],[1,2,6],[1,6,5],[3,7,8],[3,8,4],[1,5,7],[1,7,3],[2,4,8],[2,8,6]])
    assets=ROOT/'assets';meshdir=assets/'meshes';meshdir.mkdir(parents=True,exist_ok=True)
    names=[k[:-9] for k in cad if k.endswith('_vertices')]
    for name in names:
        vertices=cad[name+'_vertices']-origins[name];faces=cad[name+'_faces'].astype(np.int64)
        triangles=vertices[faces-1]
        normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        lengths=np.linalg.norm(normals,axis=1)
        if np.any(lengths<=1e-14):raise ValueError('Degenerate display triangle: '+name)
        normals/=lengths[:,None]
        with (meshdir/(name+'.obj')).open('w') as f:
            f.write('# AUV V14, metres, local display-part frame\n')
            np.savetxt(f,vertices,fmt='v %.12g %.12g %.12g')
            # AnimatedEntity loads OBJ with smooth=false. Explicit per-face normals
            # are required: otherwise this Stonefish loader leaves every normal zero.
            np.savetxt(f,normals,fmt='vn %.12g %.12g %.12g')
            for i,face in enumerate(faces,1):f.write('f '+' '.join(f'{v}//{i}' for v in face)+'\n')
    meta={'parts':names,'origins':{n:origins[n].tolist() for n in names},'initial_rotations':{n:r.tolist() for n,r in initial_rotations.items()}}
    (assets/'geometry.json').write_text(json.dumps(meta,indent=2))
    generate_scenario(names)

def part_poses(state,diag,P,meta):
    R=rotation(state[3:6]);position=np.asarray(state[:3]);g=diag['geometry'];result={}
    def save(name,Rb,pb):result[name]=(R@Rb,position+R@np.asarray(pb))
    save('hull',np.eye(3),[0,0,0])
    for side in ['front','rear']:
        Rd=g['R_f_arm'] if side=='front' else g['R_r_arm'];R0=np.asarray(meta['initial_rotations'][side]);Rd=Rd@R0.T
        save(side+'_primary',Rd,P['geom'][side]['hinge_b']);save(side+'_secondary',Rd,P['geom'][side]['secondary_hinge_b'])
    for j,(name,point,rot) in enumerate([('front_port','r_fwl','R_wfl'),('front_starboard','r_fwr','R_wfr'),('rear_port','r_rwl','R_wrl'),('rear_starboard','r_rwr','R_wrr')]):
        save(name,g[rot],g[point])
    save('folding_prop',g['R_prop'],g['r_prop']);save('fixed_prop',g['R_fixed_prop'],g['r_fixed_prop'])
    for wing,sign in [('port',-1),('starboard',1)]:
        original=rx(sign*P['midwing']['mount_angle'])@ry(P['midwing']['fixed_incidence_'+wing])
        save('mid_'+wing,np.asarray(g['R_mid_'+wing])@original.T,g['r_mid_'+wing])
    save('rudder',np.eye(3),P['rudder']['position_b'])
    for side in ['front','rear']:save('piston_'+side,np.eye(3),P['piston'][side+'_position_b'])
    if 'visual' in diag:
        mount=diag['visual']['glide_mount'];axis=np.asarray(mount['axis_b']);axis/=np.linalg.norm(axis)
        chord=np.asarray(mount['chord0_b']);chord-=axis*np.dot(chord,axis);chord/=np.linalg.norm(chord)
        delta=diag['force_detail']['terms']['rudders']['detail']['glide']['delta_rad']
        chord=np.cos(delta)*chord+np.sin(delta)*np.cross(axis,chord)
        save('glide_tail',np.column_stack([chord,axis,np.cross(chord,axis)]),mount['position_b'])
    return result

def generate_scenario(names):
    import xml.etree.ElementTree as E
    root=E.Element('scenario');solver=E.SubElement(root,'solver');E.SubElement(solver,'multithreading',max_physics_threads='2')
    env=E.SubElement(root,'environment');E.SubElement(env,'ned',latitude='40',longitude='3');ocean=E.SubElement(env,'ocean');E.SubElement(ocean,'water',density='1050',jerlov='0.25');E.SubElement(ocean,'waves',height='0')
    atm=E.SubElement(env,'atmosphere');E.SubElement(atm,'sun',azimuth='120',elevation='60')
    mats=E.SubElement(root,'materials');E.SubElement(mats,'material',name='Vehicle',density='1050',restitution='0');E.SubElement(mats,'material',name='Rock',density='3000',restitution='0')
    ft=E.SubElement(mats,'friction_table');E.SubElement(ft,'friction',material1='Vehicle',material2='Rock',static='0.5',dynamic='0.3')
    looks=E.SubElement(root,'looks')
    for name,rgb in [('hull','0.17 0.61 0.80'),('wing','0.93 0.73 0.16'),('rod','0.65 0.7 0.75'),('prop','0.18 0.2 0.23'),('sand','0.65 0.6 0.4'),('tail','0.88 0.12 0.12'),('piston','0.92 0.68 0.12')]:E.SubElement(looks,'look',name=name,rgb=rgb,roughness='0.45')
    floor=E.SubElement(root,'static',name='Seabed',type='plane');E.SubElement(floor,'material',name='Rock');E.SubElement(floor,'look',name='sand');E.SubElement(floor,'world_transform',xyz='0 0 30',rpy='0 0 0')
    for name in names:
        anim=E.SubElement(root,'animated',name='v14_'+name,type='model',collisions='false')
        E.SubElement(anim,'material',name='Vehicle');look='tail' if name=='glide_tail' else 'piston' if name.startswith('piston_') else 'hull' if name=='hull' else 'prop' if 'prop' in name else 'rod' if 'primary' in name or 'secondary' in name else 'wing';E.SubElement(anim,'look',name=look)
        physical=E.SubElement(anim,'physical');E.SubElement(physical,'mesh',filename='meshes/'+name+'.obj',scale='1');E.SubElement(physical,'origin',xyz='0 0 0',rpy='0 0 0')
        trajectory=E.SubElement(anim,'trajectory',type='manual');E.SubElement(trajectory,'keypoint',time='0',xyz='0 0 0',rpy='0 0 0')
    E.indent(root);E.ElementTree(root).write(ROOT/'assets/auv_v14.scn',encoding='utf-8',xml_declaration=True)
