#!/usr/bin/env python3
"""Build display-only normals, UVs and paint from the unchanged CAD meshes."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import math
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'


def load_obj(path):
    vertices=[];faces=[];lines=[]
    for line in path.read_text().splitlines():
        if line.startswith('v '):
            vertices.append([float(x) for x in line.split()[1:4]]);lines.append(line)
        elif line.startswith('f '):
            face=[int(x.split('/')[0])-1 for x in line.split()[1:]]
            if len(face)!=3:raise ValueError('Expected triangulated CAD: '+str(path))
            faces.append(face)
    return np.array(vertices),np.array(faces,dtype=int),lines


def corner_normals(vertices,faces,degrees):
    triangles=vertices[faces]
    cross=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    lengths=np.linalg.norm(cross,axis=1)
    if np.any(lengths<1e-14):raise ValueError('Degenerate CAD triangle')
    normals=cross/lengths[:,None]
    angles=np.zeros((len(faces),3))
    for corner in range(3):
        a=triangles[:,(corner+1)%3]-triangles[:,corner]
        b=triangles[:,(corner+2)%3]-triangles[:,corner]
        angles[:,corner]=np.arccos(np.clip(np.sum(a*b,axis=1)/np.linalg.norm(a,axis=1)/np.linalg.norm(b,axis=1),-1,1))
    # Weld only the adjacency lookup, never positions or triangle connectivity.
    _,welded=np.unique(np.round(vertices,10),axis=0,return_inverse=True)
    incident=defaultdict(list)
    for face,indices in enumerate(faces):
        for corner,index in enumerate(indices):incident[int(welded[index])].append((face,corner))
    result=np.empty((len(faces),3,3));threshold=math.cos(math.radians(degrees))
    for face,indices in enumerate(faces):
        for corner,index in enumerate(indices):
            neighbors=incident[int(welded[index])]
            selected=[(f,c) for f,c in neighbors if normals[f]@normals[face]>=threshold]
            average=sum((normals[f]*angles[f,c] for f,c in selected),np.zeros(3))
            result[face,corner]=average/np.linalg.norm(average)
    return result,normals


def uv_coordinates(name,vertices,faces):
    lo,hi=vertices.min(axis=0),vertices.max(axis=0)
    extent=np.maximum(hi-lo,1e-9)
    if name=='hull' or 'prop' in name:
        center=(lo+hi)/2
        u=(vertices[:,0]-lo[0])/extent[0]
        v=.5+np.arctan2(vertices[:,1]-center[1],-(vertices[:,2]-center[2]))/(2*np.pi)
        uv=np.stack([u,v],axis=1)[faces].copy()
        for triangle in uv:
            if np.ptp(triangle[:,1])>.5:triangle[triangle[:,1]<.5,1]+=1
        return uv
    uv=(vertices[:,[0,1]]-lo[[0,1]])/extent[[0,1]]
    if 'port' in name:uv[:,1]=1-uv[:,1]
    return uv[faces]


def display_mesh(name):
    source=ASSETS/'meshes'/f'{name}.obj'
    vertices,faces,vertex_lines=load_obj(source)
    crease=42. if name=='hull' else 30. if 'primary' in name or 'secondary' in name else 38.
    normals,flat=corner_normals(vertices,faces,crease)
    uv=uv_coordinates(name,vertices,faces)
    destination=ASSETS/'meshes_display'/source.name;destination.parent.mkdir(exist_ok=True)
    # Deduplicate attribute values without changing any CAD face or position.
    normal_values,normal_ids=np.unique(np.round(normals.reshape(-1,3),10),axis=0,return_inverse=True)
    normal_values/=np.linalg.norm(normal_values,axis=1,keepdims=True)
    uv_values,uv_ids=np.unique(np.round(uv.reshape(-1,2),10),axis=0,return_inverse=True)
    with destination.open('w') as stream:
        stream.write('# Display-only CAD: angle-weighted crease normals and paint UVs\n')
        stream.write('\n'.join(vertex_lines)+'\n')
        np.savetxt(stream,uv_values,fmt='vt %.10g %.10g')
        np.savetxt(stream,normal_values,fmt='vn %.10g %.10g %.10g')
        for index,face in enumerate(faces):
            stream.write('f '+' '.join(f'{v+1}/{uv_ids[index*3+c]+1}/{normal_ids[index*3+c]+1}' for c,v in enumerate(face))+'\n')
    after_vertices,after_faces,_=load_obj(destination)
    assert np.array_equal(vertices,after_vertices) and np.array_equal(faces,after_faces)
    assert np.all(np.isfinite(normal_values)) and np.allclose(np.linalg.norm(normal_values,axis=1),1,atol=1e-9)
    changed=np.degrees(np.arccos(np.clip(np.sum(normals*flat[:,None],axis=2),-1,1)))
    return {'part':name,'vertices':len(vertices),'triangles':len(faces),'crease_deg':crease,
            'smoothed_corner_fraction':float(np.mean(changed>1)),
            'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'geometry_preserved':True}


def paint_textures():
    output=ASSETS/'textures';output.mkdir(exist_ok=True)
    pearl=(222,230,233);ink=(28,40,52);line=(119,139,150);orange=(245,107,25)
    image=Image.new('RGB',(2048,1024),pearl);draw=ImageDraw.Draw(image)
    # Circumferential paint: dark ventral shell, crisp gunwale stripe, pearl deck.
    draw.rectangle((0,0,2048,175),fill=ink);draw.rectangle((0,849,2048,1024),fill=ink)
    for y in (220,804):
        draw.rectangle((0,y-10,2048,y+10),fill=orange)
        draw.line((0,y-17,2048,y-17),fill=line,width=3)
    for u in (215,1760):
        draw.rounded_rectangle((u-20,255,u+20,769),radius=9,fill=orange)
        draw.line((u+28,275,u+28,749),fill=ink,width=3)
    # Access hatches, gasket lines and flush fasteners, all paint-only.
    for center,width in ((510,185),(930,270),(1350,205)):
        box=(center-width//2,442,center+width//2,582)
        draw.rounded_rectangle(box,radius=17,fill=(180,194,201),outline=line,width=4)
        draw.rounded_rectangle((box[0]+7,449,box[2]-7,575),radius=13,fill=pearl,outline=(70,88,101),width=2)
        for x in (box[0]+18,box[2]-18):
            for y in (460,564):
                draw.ellipse((x-5,y-5,x+5,y+5),fill=(151,166,175),outline=ink,width=1)
                draw.line((x-3,y,x+3,y),fill=ink,width=1)
        draw.rounded_rectangle((center-18,503,center+18,521),radius=4,fill=ink)
    for y in (285,695):
        draw.line((800,y+96,1420,y+96),fill=orange,width=6)
    for center in (365,1570):
        for offset in range(7):
            x=center+offset*11;draw.rounded_rectangle((x,476,x+4,548),radius=2,fill=(70,90,103))
    image.save(output/'hull_paint.png')

    image=Image.new('RGB',(1024,512),(43,57,68));draw=ImageDraw.Draw(image)
    for y in range(0,512,12):draw.line((0,y,1024,y),fill=(47,61,72),width=1)
    draw.rectangle((0,0,1024,104),fill=orange)
    draw.rectangle((0,107,1024,114),fill=(223,231,234))
    draw.rectangle((942,0,965,512),fill=(182,196,202))
    image.save(output/'wing_paint.png')

    image=Image.new('RGB',(1024,512),(53,66,79));draw=ImageDraw.Draw(image)
    for x in (120,155,835,870):
        draw.rectangle((x,0,x+10,512),fill=(187,202,211))
        draw.line((x+11,0,x+11,512),fill=(20,31,39),width=3)
    draw.rectangle((710,0,760,512),fill=orange)
    for y in range(28,512,64):draw.rounded_rectangle((290,y,570,y+12),radius=5,fill=(19,28,35))
    image.save(output/'propulsor_paint.png')


def style_scene(path):
    tree=ET.parse(path);root=tree.getroot();looks=root.find('looks');looks.clear()
    styles=[('hull','1 1 1','.3','.12','.15','textures/hull_paint.png'),
            ('wing','1 1 1','.32','.18','.12','textures/wing_paint.png'),
            ('rod','.63 .69 .74','.26','.75','.2',None),
            ('prop','1 1 1','.28','.4','.18','textures/propulsor_paint.png'),
            ('sand','.56 .57 .5','.92','0','0',None),('tail','.88 .12 .12','.4','0','0',None),('piston','.92 .68 .12','.4','.2','0',None)]
    for name,rgb,roughness,metalness,reflectivity,texture in styles:
        attributes=dict(name=name,rgb=rgb,roughness=roughness,metalness=metalness,reflectivity=reflectivity)
        if texture:attributes['texture']=texture
        ET.SubElement(looks,'look',attributes)
    for animated in root.findall('animated'):
        name=animated.attrib['name'].removeprefix('v14_')
        visual=animated.find('visual')
        if visual is not None:animated.remove(visual)
        visual=ET.SubElement(animated,'visual')
        ET.SubElement(visual,'mesh',filename=f'meshes_display/{name}.obj',scale='1')
        ET.SubElement(visual,'origin',xyz='0 0 0',rpy='0 0 0')
    ET.indent(tree);tree.write(path,encoding='utf-8',xml_declaration=True)


def main():
    names=json.loads((ASSETS/'geometry.json').read_text())['parts']
    report={'parts':[display_mesh(name) for name in names]}
    paint_textures();style_scene(ASSETS/'auv_v14.scn')
    report['passed']=all(part['geometry_preserved'] for part in report['parts'])
    (ROOT/'results/appearance_validation.json').write_text(json.dumps(report,indent=2))
    print('Styled',len(names),'parts; original CAD positions, triangles and physical meshes preserved.')


if __name__=='__main__':main()
