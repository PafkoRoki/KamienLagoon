# Kadry do wizualizacji AI. blender -b lagoon.blend -P kadry.py -- <folder> <szerokosc> <probki> [numery]
import bpy,math,sys,os,json,random
import numpy as np
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[sys.argv.index('--')+1:]; OUT=A[0]; W=int(A[1]); PR=int(A[2]); NR=[int(x) for x in A[3].split(',')] if len(A)>3 else range(1,11); C=bpy.context.scene; rng=np.random.default_rng(3); T=np.load(D+'/teren_proj.npy'); TER=lambda x,y:float(T[int(np.clip(675-y,0,1349)),int(np.clip(x+700,0,1399))])
def mat(n,c,r=.9): m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Specular'].default_value=.2; return m
def siatka(n,v,f,ms,mi=None):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); [me.materials.append(m) for m in ms]; mi is not None and me.polygons.foreach_set('material_index',mi); me.update(); return me
# --- drzewa i krzewy z lisci zamiast kul (te same polozenia i wymiary)
kora=mat('kora',(.09,.065,.045))
def korona(m,ile,rozm,pien,seed):
    r=np.random.default_rng(seed); k=r.normal(size=(34,3)); k/=np.linalg.norm(k,axis=1)[:,None]; k*=r.uniform(.35,.74,(34,1)); rk=r.uniform(.2,.36,34); w=r.integers(0,34,ile); d=r.normal(size=(ile,3)); d/=np.linalg.norm(d,axis=1)[:,None]; p=k[w]+d*(rk[w]*r.uniform(.75,1.08,ile))[:,None]; a=r.normal(size=(ile,3)); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(a,d+.4*r.normal(size=(ile,3))); b/=np.linalg.norm(b,axis=1)[:,None]; s=(rozm*r.uniform(.6,1.3,ile))[:,None]
    v=np.stack([p-a*s,p+b*s*.55,p+a*s,p-b*s*.55],1).reshape(-1,3).tolist(); f=[(4*i,4*i+1,4*i+2,4*i+3) for i in range(ile)]; mi=[0]*ile
    if pien:
        for x0,y0,z0,x1,y1,z1,r0,r1 in [(0,0,-1.42,0,0,-.1,.055,.03)]+[(0,0,-.75+.1*j,*(k[j]*.8),.022,.008) for j in range(7)]:
            n=len(v); v+=[(x0+r0*math.cos(t),y0+r0*math.sin(t),z0) for t in np.arange(6)*math.pi/3]+[(x1+r1*math.cos(t),y1+r1*math.sin(t),z1) for t in np.arange(6)*math.pi/3]; f+=[(n+i,n+(i+1)%6,n+6+(i+1)%6,n+6+i) for i in range(6)]; mi+=[1]*6
    nt=m.node_tree; bs=nt.nodes['Principled BSDF']; c=bs.inputs['Base Color'].default_value[:]; oi=nt.nodes.new('ShaderNodeObjectInfo'); hs=nt.nodes.new('ShaderNodeHueSaturation'); q_=1.7 if 'istniej' in m.name else 1.; hs.inputs['Color'].default_value=(c[0]*.95*q_,c[1]*.85*q_,c[2]*.9*q_,1); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.7; mr.inputs[4].default_value=1.25; nt.links.new(oi.outputs['Random'],mr.inputs[0]); nt.links.new(mr.outputs[0],hs.inputs['Value']); nt.links.new(hs.outputs[0],bs.inputs['Base Color'])
    return siatka(m.name,v,f,[m,kora],mi)
cache={}
for o in list(bpy.data.objects):
    k=o.name.split('.')[0]
    if k in('drzewo','drzewo_nowe','szpaler','krzew') and o.type=='MESH':
        m=o.data.materials[0]; key=(m.name,k in('krzew',),k=='szpaler',random.Random(o.name).randrange(3) if k!='krzew' else 0)
        if key not in cache: cache[key]=korona(m if key[3]==0 or not any(q[0]==m.name for q in cache) else m.copy(),1500 if k=='krzew' else 7000,.085 if k=='krzew' else .05,k in('drzewo','drzewo_nowe'),len(cache)+5)
        o.data=cache[key]; o.rotation_euler[2]=random.Random(o.name).uniform(0,6.28)
# --- trzciny nad zalewem i trawy na brzegu
def kepa(m,n,r0,sz): 
    v=[];f=[]
    for i in range(n):
        a,q,h=rng.uniform(0,6.28),r0*math.sqrt(rng.random()),rng.uniform(.6,1.); x,y=q*math.cos(a),q*math.sin(a); b=rng.uniform(0,6.28); dx,dy=sz*math.cos(b),sz*math.sin(b); l=rng.uniform(.03,.16); k=len(v); v+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x+dx*.7+l*.5*math.cos(a),y+dy*.7+l*.5*math.sin(a),h*.6),(x+l*1.6*math.cos(a),y+l*1.6*math.sin(a),h)]; f.append((k,k+1,k+2,k+3))
    return siatka(m.name,v,f,[m])
co=bpy.data.collections.new('trzciny'); C.collection.children.link(co); trz=[kepa(mat('trzcina%d'%i,c),150,1.,.012) for i,c in enumerate(((.2,.22,.07),(.27,.25,.1),(.15,.2,.06)))]
S=json.load(open(D+'/scena_nowa.json')); R=np.array(S['reeds']).reshape(-1,4)
for x,y,z,h in R:
    for j in range(3):
        o=bpy.data.objects.new('trz',trz[rng.integers(3)]); xx,yy=x+rng.normal()*2.2*(j>0),y+rng.normal()*2.2*(j>0)
        if abs(xx-(.18744*yy-27.418))<4 and yy<-370: bpy.data.objects.remove(o); continue
        o.location=(xx,yy,max(-.3,TER(xx,yy))-.05); o.scale=(1.3,1.3,h*rng.uniform(.75,1.1)); o.rotation_euler[2]=rng.uniform(0,6); co.objects.link(o)
zb=np.array([[p for p in q] for q in S['site']]); lk=0                    # szuwary na pasie miedzy terenem inwestycji a woda
from mathutils.geometry import intersect_point_tri_2d
def wsr(x,y):
    r=False; j=len(zb)-1
    for i in range(len(zb)):
        if (zb[i][1]>y)!=(zb[j][1]>y) and x<(zb[j][0]-zb[i][0])*(y-zb[i][1])/(zb[j][1]-zb[i][1])+zb[i][0]: r=not r
        j=i
    return r
while lk<24000:
    x,y=rng.uniform(-440,330),rng.uniform(-560,80); z=TER(x,y); lk+=1
    if .12<z<1.1 and not wsr(x,y) and abs(x-(.18744*y-27.418))>4: o=bpy.data.objects.new('trz',trz[rng.integers(3)]); o.location=(x,y,z-.05); q=rng.uniform(1.2,2.4); o.scale=(q,q,rng.uniform(.7,1.7)); o.rotation_euler[2]=rng.uniform(0,6); co.objects.link(o)
# --- uproszczone trawy ozdobne (stozki 4-wierzcholkowe w siatce "rekreacja") -> kepy traw
sys.path.insert(0,D); from wyspy import wyspy
me=bpy.data.objects['rekreacja'].data; v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); l=wyspy(me); od=np.argsort(l,kind='stable'); lu,st,cn=np.unique(l[od],return_index=True,return_counts=True); ile=0
ozd=[kepa(mat('trawa_ozd%d'%i,c),130,1.,.02) for i,c in enumerate(((.13,.2,.05),(.2,.23,.07),(.1,.17,.045)))]
for a,b in zip(st,cn):
    if b!=4: continue
    k=od[a:a+4]; k=k[np.argsort(v[k,2])]; q0=v[k]; h_=q0[3,2]-q0[0,2]; g0=np.hypot(*(q0[0]-q0[1])[:2]); g1=np.hypot(*(q0[2]-q0[3])[:2])
    if h_<.25 or q0[1,2]-q0[0,2]>.02 or q0[3,2]-q0[2,2]>.02 or g1>.3*g0 or g1>.12: continue
    t_=q0[2:].mean(0)
    if ile==0 or np.hypot(*(t_-ost)[:2])>.12:
        ost=t_; o=bpy.data.objects.new('trz',ozd[rng.integers(3)]); q=rng.uniform(.28,.5); o.location=(t_[0],t_[1],q0[0,2]-.03); o.scale=(q,q,h_*rng.uniform(.9,1.25)); o.rotation_euler[2]=rng.uniform(0,6); co.objects.link(o); ile+=1
    for w in k: me.vertices[int(w)].co=(0,0,-50)
print('KEPY',ile)
# --- horyzont: przedluzenie wody i pol poza makiete, w oddali pas drzew
wo=bpy.data.materials['woda']; pole=mat('pole',(.33,.3,.16)); las=mat('las_dal',(.06,.085,.05)); g=[(x,674.) for x in range(-699,700,14)]+[(699.,y) for y in range(674,-675,-14)]+[(x,-674.) for x in range(699,-700,-14)]+[(-699.,y) for y in range(-674,675,14)]; v=[];f=[];mi=[]; n=len(g)
LAD=lambda x,y:(y>600 and x>-160) or (x>600 and y>-470) or TER(x,y)>.6
for x,y in g: z=TER(x,y); L=LAD(x,y); v+=[(x,y,max(z,.05) if L else -.02),(x*2.2,y*2.2,3. if L else -.02),(x*22,y*22,3. if L else -.02)]
for i in range(n):
    j=(i+1)%n; L=LAD(*g[i]) and LAD(*g[j])
    for t in(0,1): f.append((3*i+t,3*j+t,3*j+t+1,3*i+t+1)); mi.append(1 if L else 0)
C.collection.objects.link(bpy.data.objects.new('dal',siatka('dal',v,f,[wo,pole],mi)))
v=[];f=[]
for i in range(361): a=math.radians(i); q=3300+350*math.sin(5*a)+200*math.sin(11*a+1); h=13+5*math.sin(37*a)+4*math.sin(83*a)+rng.uniform(-2,2); v+=[(q*math.cos(a),q*math.sin(a),-1),(q*math.cos(a),q*math.sin(a),h)]
f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(360)]; C.collection.objects.link(bpy.data.objects.new('brzeg_dal',siatka('brzeg_dal',v,f,[las])))
if 'cokol' in bpy.data.objects: bpy.data.objects['cokol'].hide_render=True
# --- trawa: drobna faktura na trawniku i terenie
tm=bpy.data.materials['teren'].node_tree; b=tm.nodes['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; ge=tm.nodes.new('ShaderNodeNewGeometry'); mx=tm.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.75; nz=[]
no=tm.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.75; cr=tm.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[0].color=(.45,.45,.45,1); cr.color_ramp.elements[1].position=.7; cr.color_ramp.elements[1].color=(1.25,1.25,1.2,1); tm.links.new(ge.outputs['Position'],no.inputs['Vector']); tm.links.new(no.outputs[0],cr.inputs[0]); tm.links.new(src,mx.inputs[1]); tm.links.new(cr.outputs[0],mx.inputs[2]); tm.links.new(mx.outputs[0],b.inputs['Base Color']); bu=tm.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; tm.links.new(no.outputs[0],bu.inputs['Height']); tm.links.new(bu.outputs[0],b.inputs['Normal'])
# --- szklo ciemniejsze i odbijajace, zeby AI czytalo je jako okna
sz=bpy.data.materials['szklo'].node_tree.nodes['Principled BSDF']; sz.inputs['Base Color'].default_value=(.07,.095,.105,1); sz.inputs['Roughness'].default_value=.08; sz.inputs['Specular'].default_value=.6
# --- swiatlo i kamery: wys. slonca, azymut slonca, polozenie, cel, ogniskowa, wysokosc liczona od terenu gdy ujemna
K={1:('lot-od-zatoki',(34,232),(-395,-600,150),(-66,-215,-14),35),
2:('falowiec-i-kladka',(32,205),(40,-520,62),(-72,-318,9),32),
3:('z-kladki',(38,215),(-113.6,-458,4.2),(-88,-345,11),30),
4:('z-mariny',(24,250),(-258,-326,5.),(-140,-232,12),26),
5:('dziedziniec',(40,200),(-96,-309,3.4),(-86,-200,16),20),
6:('wiezowiec-od-ronda',(42,200),(-64,-186,3.5),(-57,-122,24),17,.21),
7:('ulica-miedzy-blokami',(40,150),(-216,-31,3.4),(-264,66,8),24),
8:('detal-falowca',(35,240),(-198,-284,14),(-146,-248,16),38),
9:('elewacje-wiezowcow',(38,195),(-75,-375,34),(-40,-295,29),34),
10:('zachod-slonca-od-lasu',(13,262),(150,75,105),(-95,-225,8),30)}
c=C.camera; c.data.clip_end=60000; c.data.clip_start=.3; C.render.engine='CYCLES'; C.cycles.samples=PR; C.cycles.use_denoising=True; C.render.film_transparent=False; C.render.resolution_x=W; C.render.resolution_y=W*2//3; C.render.resolution_percentage=100; C.view_settings.exposure=0; C.render.image_settings.file_format='JPEG'; C.render.image_settings.quality=95
nt=C.world.node_tree; bg=nt.nodes['Background']; sk=nt.nodes.new('ShaderNodeTexSky'); sk.sky_type='NISHITA'; sk.sun_disc=False; sk.air_density=1.1; sk.dust_density=.6; nt.links.new(sk.outputs[0],bg.inputs[0]); sl=bpy.data.objects['slonce']
for i in NR:
    n,(h,az),p,t,le=K[i][:5]; C.view_settings.exposure=.55 if h<15 else 0; sk.sun_elevation=math.radians(h); sk.sun_rotation=math.radians(az); bg.inputs[1].default_value=.11 if h>15 else .2
    sl.rotation_euler=Vector((math.sin(math.radians(az))*math.cos(math.radians(h)),math.cos(math.radians(az))*math.cos(math.radians(h)),math.sin(math.radians(h)))).to_track_quat('Z','Y').to_euler(); sl.data.energy=3.1 if h>15 else 2.6; sl.data.color=(1,.92,.8) if h>15 else (1,.66,.36); sl.data.angle=.009
    c.location=p; c.data.lens=le; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if i in(3,4,5,6,7,11,12,13,14): c.rotation_euler[0]=math.pi/2; c.data.shift_y=min(.28,max(-.1,(t[2]-p[2])/(Vector(t)-Vector(p)).length*le/36)) if len(K[i])<6 else K[i][5]      # pionowe krawedzie bez zbiegu
    else: c.data.shift_y=0
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name.split('.')[0] in('drzewo','drzewo_nowe','szpaler','pien'): o.hide_render=i in(6,7) and math.hypot(o.location.x-p[0],o.location.y-p[1])<13      # drzewa tuz przy obiektywie
    C.render.filepath=os.path.join(OUT,'%02d_%s.jpg'%(i,n)); bpy.ops.render.render(write_still=True)
