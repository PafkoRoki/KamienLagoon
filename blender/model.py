import bpy,json,math,sys,os
import numpy as np
D=os.path.dirname(os.path.abspath(__file__)); sc=json.load(open(D+'/scena.json')); T=np.load(D+'/teren.npy'); trees=json.load(open(D+'/drzewa.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context.scene
def mat(n,c,rough=.8,img=None,alpha=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular'].default_value=.3
    if img:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    return m
def mesh(n,v,f,ms,mi=None,uv=None):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); [me.materials.append(m) for m in ms]
    if mi: me.polygons.foreach_set('material_index',mi)
    if uv is not None:
        l=me.uv_layers.new(); idx=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',uv[idx].ravel())
    me.update(); o=bpy.data.objects.new(n,me); C.collection.objects.link(o); return o
# teren
st=7; r=np.arange(0,1350,st); c=np.arange(0,1400,st); r[-1]=1349; c[-1]=1399
X,Y=np.meshgrid(c-700.,675.-r); Zt=T[np.ix_(r,c)]; V=np.c_[X.ravel(),Y.ravel(),Zt.ravel()]; R,K=Zt.shape
F=[(i*K+j,(i+1)*K+j,(i+1)*K+j+1,i*K+j+1) for i in range(R-1) for j in range(K-1)]
uv=np.c_[(X.ravel()+700)/1400,(Y.ravel()+675)/1350]
teren=mesh('teren',V.tolist(),F,[mat('teren',(1,1,1),.95,D+'/tex_projekt.png')],uv=uv)
for p in teren.data.polygons: p.use_smooth=True
# cokol makiety
B=-14; ring=[j for j in range(K)]+[i*K+K-1 for i in range(1,R)]+[(R-1)*K+j for j in range(K-2,-1,-1)]+[i*K for i in range(R-2,0,-1)]
v=[(V[i][0],V[i][1],max(V[i][2],0)) for i in ring]+[(V[i][0],V[i][1],B) for i in ring]; n=len(ring)
mesh('cokol',v,[(i,(i+1)%n,(i+1)%n+n,i+n)[::-1] for i in range(n)],[mat('cokol',(.83,.82,.78))])
mesh('woda',[(-700,-675,0),(700,-675,0),(700,675,0),(-700,675,0)],[(0,1,2,3)],[mat('woda',(.12,.21,.23),.2)])
# budynki
M=[mat('sciana',(.9,.89,.86)),mat('szklo',(.2,.29,.33),.25),mat('dach',(.42,.2,.14))]
def area(p): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2
def ccw(p): return p if area(p)>0 else p[::-1]
def inset(p,d):
    n=len(p); o=[]
    for i in range(n):
        a,b,c=p[i-1],p[i],p[(i+1)%n]; u=np.array(b)-a; w=np.array(c)-b; u/=np.linalg.norm(u); w/=np.linalg.norm(w)
        n1=np.array([-u[1],u[0]]); n2=np.array([-w[1],w[0]]); k=1+n1@n2; o.append(tuple(np.array(b)+(n1+n2)/max(k,.35)*d))
    return o
def build(items,name):
    v=[];f=[];mi=[]
    def prism(p,z0,z1,m,top=True):
        s=len(v); n=len(p); v.extend([(x,y,z0) for x,y in p]+[(x,y,z1) for x,y in p])
        for i in range(n): f.append((s+i,s+(i+1)%n,s+n+(i+1)%n,s+n+i)); mi.append(m)
        if top: f.append(tuple(range(s+n,s+2*n))); mi.append(m)
    for b in items:
        p=ccw([tuple(q) for q in b['poly']]); z=b['base']; g=b['ground']; h=b['h']
        if b['roof']=='gable':
            e=h*.5; prism(p,g,z+e,0,False); L=[math.dist(p[i],p[(i+1)%4]) for i in range(4)]; q=p if L[0]>=L[1] else p[1:]+p[:1]
            o=inset(q,-.5); s=len(v); m1=((q[1][0]+q[2][0])/2,(q[1][1]+q[2][1])/2); m2=((q[3][0]+q[0][0])/2,(q[3][1]+q[0][1])/2)
            v.extend([(x,y,z+e-.15) for x,y in o]+[(*m1,z+h),(*m2,z+h)]); f.extend([(s,s+1,s+4,s+5),(s+2,s+3,s+5,s+4)]); mi.extend([2,2])
            s=len(v); v.extend([(x,y,z+e) for x,y in q]+[(*m1,z+h-.12),(*m2,z+h-.12)]); f.extend([(s+1,s+2,s+4),(s+3,s,s+5)]); mi.extend([0,0])
            continue
        n=b['n']; fh=(h-.8)/n; core=inset(p,1.1 if b['use']!='ks' else .6); prism(p,g,z+.15,0)
        for k in range(n): prism(core,z+k*fh,z+(k+1)*fh,1,False); prism(p,z+(k+1)*fh-(.95 if b['use']!='ks' else 1.3),z+(k+1)*fh+.12,0)
        prism(inset(p,2.6),z+h-.8,z+h,0)
    return mesh(name,v,f,M,mi)
bz={}
for b in sc['buildings']: bz.setdefault(b['zone'],[]).append(b)
for z,L in bz.items(): build(L,'zabudowa_'+z)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=D+'/lagoon.glb',export_format='GLB',export_image_format='NONE',export_yup=True,use_selection=True)
# drzewa tylko do renderu i pliku .blend
ln=bpy.data.materials.new; lisc=mat('liscie',(.13,.22,.08),.95)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); ball=bpy.context.object; ball.data.materials.append(lisc); ball.location=(0,0,-500)
coll=bpy.data.collections.new('drzewa'); C.collection.children.link(coll)
for x,y,z,h in trees['pro']:
    o=bpy.data.objects.new('drzewo',ball.data); o.location=(x,y,z+h*.55); o.scale=(h*.33,h*.33,h*.48); coll.objects.link(o)
s=bpy.data.lights.new('slonce','SUN'); s.energy=4.2; s.angle=.02; s.color=(1,.93,.82); o=bpy.data.objects.new('slonce',s); o.rotation_euler=(math.radians(52),0,math.radians(-38)); C.collection.objects.link(o)
w=bpy.data.worlds.new('w'); C.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
from mathutils import Vector
cam=bpy.data.cameras.new('kamera'); cam.lens=42; cam.clip_end=5000; o=bpy.data.objects.new('kamera',cam); o.location=(-430,-640,360); o.rotation_euler=(Vector((-20,-20,0))-o.location).to_track_quat('-Z','Y').to_euler(); C.collection.objects.link(o); C.camera=o
C.render.engine='CYCLES'; C.cycles.samples=96; C.cycles.use_denoising=True; C.render.resolution_x=1600; C.render.resolution_y=1000; C.render.film_transparent=True; C.view_settings.view_transform='Filmic'; C.view_settings.look='Medium High Contrast'; C.view_settings.exposure=-.75
try:
    pr=bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX','CUDA'):
        try:
            pr.compute_device_type=t; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; C.cycles.device='GPU'; break
        except Exception: pass
except Exception as e: print(e)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D+'/lagoon.blend')
C.render.filepath=D+'/render.png'; bpy.ops.render.render(write_still=True)
print('TROJKATY',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in C.collection.objects if o.type=='MESH'})
