import bpy,json,math,sys,os
import numpy as np
D=os.path.dirname(os.path.abspath(__file__)); sc=json.load(open(D+'/scena2.json')); T=np.load(D+'/teren.npy'); trees=json.load(open(D+'/drzewa3.json'))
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
# teren i nawierzchnie: siatki z siatka.py (kazda dzialka, ulica i chodnik to osobna powierzchnia)
SI=np.load(D+'/siatki.npz')
KOL=dict(zjazd=(.13,.135,.14),jezdnia=(.11,.115,.12),lacznik=(.11,.115,.12),zolcinska=(.16,.155,.15),znaki=(.85,.85,.83),kraweznik=(.62,.61,.58),chodnik=(.56,.52,.46),opaska=(.6,.59,.56),podworze=(.5,.44,.35),pierscien=(.45,.27,.18),wyspa=(.55,.52,.47),obrzeze=(.45,.43,.38),rabata=(.2,.28,.1),faktura=(.8,.6,.12))
gleba=mat('teren',(1,1,1),.95,D+'/tex_projekt.png')
for n in ['teren','teren_srodek','teren_lacznik','trawnik']+list(KOL):
    v,f=SI[n+'_v'].copy(),SI[n+'_f']
    if n=='teren':      # przy marinie po stronie miasta stary NMT mial slady pomostow; dno z okolica.py
        q=(v[:,1]<-555)&(v[:,0]<-140)&(v[:,0]>-470); ZO=np.load(D+'/okolica/z.npy'); v[q,2]=np.minimum(v[q,2],ZO[(999.5-v[q,1]).round().astype(int),(v[q,0]+999.5).round().astype(int)])
    g=n in('teren','teren_srodek','teren_lacznik','trawnik')
    o=mesh(n if g else 'droga_'+n,v.tolist(),f.tolist(),[gleba if g else mat('droga_'+n,KOL[n],.9)],uv=np.c_[(v[:,0]+700)/1400,(v[:,1]+675)/1350] if g else None)
    if g: o.data.polygons.foreach_set('use_smooth',[True]*len(f))
st=7; r=np.arange(0,1350,st); c=np.arange(0,1400,st); r[-1]=1349; c[-1]=1399
X,Y=np.meshgrid(c-700.,675.-r); X[:,-1]=700; Y[-1,:]=-675; Zt=T[np.ix_(r,c)]; V=np.c_[X.ravel(),Y.ravel(),Zt.ravel()]; R,K=Zt.shape
# cokol makiety
B=-14; ring=[j for j in range(K)]+[i*K+K-1 for i in range(1,R)]+[(R-1)*K+j for j in range(K-2,-1,-1)]+[i*K for i in range(R-2,0,-1)]
v=[(V[i][0],V[i][1],max(V[i][2],0)) for i in ring]+[(V[i][0],V[i][1],B) for i in ring]; n=len(ring)
mesh('cokol',v,[(i,(i+1)%n,(i+1)%n+n,i+n)[::-1] for i in range(n)],[mat('cokol',(.83,.82,.78))])
mesh('woda',[(-700,-675,0),(700,-675,0),(700,675,0),(-700,675,0)],[(0,1,2,3)],[mat('woda',(.035,.085,.1),.12)])
wm=bpy.data.materials['woda'].node_tree; wb=wm.nodes['Principled BSDF']; tc=wm.nodes.new('ShaderNodeNewGeometry'); bp=wm.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; nn=wm.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=.12; nn.inputs['Detail'].default_value=6; wm.links.new(tc.outputs['Position'],nn.inputs['Vector']); wm.links.new(nn.outputs[0],bp.inputs['Height']); wm.links.new(bp.outputs[0],wb.inputs['Normal'])
# budynki z koncepcji SketchUp, kondygnacja po kondygnacji
# makieta: wszystkie budynki w jednym cieplym bialym macie, szklo jak mleczna pleksi; kolor maja tylko dachy zielone
BIEL=(.87,.845,.79); PLEKSI=(.27,.31,.32)
M=[mat('sciana',BIEL,.9),mat('szklo',PLEKSI,.6),mat('dach',BIEL,.9),mat('zielony_dach',(.36,.46,.2),.95),mat('drewno',(.5,.36,.22),.9),mat('dach_ogrod',(.17,.29,.06),.95),mat('balustrada',(.8,.84,.84),.4),mat('panel_sloneczny',(.03,.045,.06),.35)]
_b=M[6]; _b.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.28; _b.blend_method='BLEND'
def area(p): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2
def ccw(p): return p if area(p)>0 else p[::-1]
class Bryla:
    def __init__(s): s.v=[];s.f=[];s.m=[]
    def prism(s,p,z0,z1,m,top=True,mt=None,bottom=False):
        p=ccw([tuple(q) for q in p]); k=len(s.v); n=len(p); s.v.extend([(x,y,z0) for x,y in p]+[(x,y,z1) for x,y in p])
        for i in range(n): s.f.append((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i)); s.m.append(m)
        if top: s.f.append(tuple(range(k+n,k+2*n))); s.m.append(m if mt is None else mt)
        if bottom: s.f.append(tuple(range(k+n-1,k-1,-1))); s.m.append(m)
    def make(s,n): return mesh(n,s.v,s.f,M,s.m)
bz={}
NM=dict(szklo=1,rama=0,bialy=0,drewno=0,taras=0,lamela=0,zielony=3,zielen=5,balustrada=6,panel=7)
# kazdy budynek to osobny obiekt budynek_000... (numer jak w scena2.json, domy po budynkach); siatki: fasady.py
for i,h in enumerate(sc['houses']):
    g=bz.setdefault(len(sc['buildings'])+i,Bryla())
    for m,p in h['faces']:
        k=len(g.v); g.v.extend(p); g.f.append(tuple(range(k,k+len(p)))); g.m.append(2 if m else 0)
def doklej(g,d):
    for m,(v,f) in d.items(): k=len(g.v); g.v.extend(map(tuple,v)); g.f.extend(tuple(i+k for i in q) for q in f); g.m.extend([NM[m]]*len(f))
FA=json.load(open(D+'/fasady.json')); doklej(bz.setdefault(75,Bryla()),FA['falowiec'])
for z,d in FA['siatki'].items(): doklej(bz.setdefault(int(z),Bryla()),d)
for z,g in bz.items(): g.make('budynek_%03d'%z)
g=Bryla()
MA=json.load(open(D+'/marina.json'))      # pomosty, odnogi i pale z lodzie.py
for p,z0,z1 in MA['plyty']: g.prism(p,z0,z1,4,bottom=True)
for x,y,z in MA['pale']: g.prism([(x-.16,y-.16),(x+.16,y-.16),(x+.16,y+.16),(x-.16,y+.16)],-1.2,z,4)
g.make('molo')
# istniejaca czerwona kladka do Kamienia Pomorskiego: os z ortofotomapy, wyglad i rozstaw podpor ze zdjec
KM=[mat('kladka_stal',(.78,.09,.03),.6),mat('kladka_deski',(.36,.27,.18),.9),mat('kladka_beton',(.62,.59,.52),.9)]
kv,kf,km=[],[],[]
Y0,Y1,HD=-385.,-738.,1.9; SK=math.hypot(1,.18744); L=(Y0-Y1)*SK; ux,uy=-.18744/SK,-1/SK
gz=lambda x,y: float(T[min(1349,int(675-y)),int(x+700)])
z_start=gz(.18744*Y0-27.418,Y0)+.12
def deck(s): return z_start+(HD-z_start)*min(1,s/16)      # lagodne zejscie na brzeg
def box(s0,s1,o0,o1,b0,b1,m,slope=True,pret=False):
    k=len(kv)
    for s in (s0,s1):
        q=deck(s) if slope else 0; x=.18744*Y0-27.418+ux*s; y=Y0+uy*s
        for o,b in ((o0,b0),(o1,b0),(o1,b1),(o0,b1)): kv.append((x-uy*o,y+ux*o,q+b))
    F=((0,1,2,3),(7,6,5,4),(1,5,6,2),(3,7,4,0))+(() if pret else ((0,4,5,1),(2,6,7,3)))   # prety bez niewidocznych koncow
    kf.extend([tuple(k+i for i in t) for t in F]); km.extend([m]*len(F))
cuts=[0,4,8,12,16,L]
for a,b in zip(cuts,cuts[1:]):
    box(a,b,-1.1,1.1,-.08,0,1)
    for e in (-1,1):
        i,o=sorted((e*1.1,e*1.24))
        box(a,b,i,o,-.42,.1,0); box(a,b,i,o,1.04,1.14,0); box(a,b,i+.04,o-.04,.86,.91,0)
s=0
while s<L:
    for e in (-1,1): i,o=sorted((e*1.1,e*1.22)); box(s,min(L,s+.1),i,o,.1,1.04,0,pret=True)
    s+=2
s=1
while s<L:
    for e in (-1,1): i,o=sorted((e*1.14,e*1.19)); box(s,s+.05,i,o,.1,.86,0,pret=True)
    s+=2
s=16
while s<L-1:
    box(s-.45,s+.45,-1.25,1.25,HD-1.2,HD-.42,2,False)
    for o in (-.75,.75): box(s-.17,s+.17,o-.17,o+.17,-1.5,HD-1.2,0,False)
    s+=9
mesh('kladka',kv,kf,KM,km)
# ploty, zywoploty, znaki, latarnie i szpalery z detale.py (kolory w wierzcholkach)
DE=np.load(D+'/detale.npz'); md=bpy.data.materials.new('detale'); md.use_nodes=True; at=md.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; md.node_tree.links.new(at.outputs[0],md.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
for k in('ogrodzenia','ulica'):
    o=mesh('detale_'+k,DE[k+'_v'].tolist(),DE[k+'_f'].tolist(),[md]); c=DE[k+'_c']; a=o.data.color_attributes.new('Col','BYTE_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel())
# tereny rekreacyjne: nawierzchnie i wyposazenie (rekreacja.py, rekobj.py)
RE=np.load(D+'/rek.npz')
for n,v,f,c in(('rekreacja_teren',SI['rekreacja_teren_v'],SI['rekreacja_teren_f'],np.load(D+'/rek_kol.npy')),('rekreacja',RE['v'],RE['f'],RE['c'])):
    o=mesh(n,v.tolist(),f.tolist(),[md]); a=o.data.color_attributes.new('Col','BYTE_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel())
# zielen projektowana: dachy zielone, rabaty i zywoploty (zielen.py)
ZI=np.load(D+'/zielen.npz'); o=mesh('zielen',ZI['v'].tolist(),ZI['f'].tolist(),[md]); a=o.data.color_attributes.new('Col','BYTE_COLOR','POINT'); a.data.foreach_set('color',np.c_[ZI['c'],np.ones(len(ZI['c']))].ravel())
# lodzie low poly: w pliku po jednej sztuce kazdego typu, kolory w wierzcholkach (kadlub bialy, barwiony na stronie)
LO=np.load(D+'/lodzie.npz'); wz={}; ml=bpy.data.materials.new('lodz'); ml.use_nodes=True; at=ml.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; ml.node_tree.links.new(at.outputs[0],ml.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
for k in sorted({n[:-2] for n in LO.files}):
    o=mesh(k,LO[k+'_v'].tolist(),LO[k+'_f'].tolist(),[ml]); c=LO[k+'_c']; a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel()); wz[k]=o
[bpy.data.objects.remove(bpy.data.objects[k]) for k in('cokol','woda')]   # strona ma wlasna tafle, a cokol jest w okolica.glb
bpy.ops.object.select_all(action='SELECT'); bpy.data.objects['teren_srodek'].hide_render=True; bpy.data.objects['teren_lacznik'].hide_render=True; bpy.ops.export_scene.gltf(filepath=D+'/lagoon.glb',export_format='GLB',export_image_format='NONE',export_normals=False,export_yup=True,use_selection=True)
PN=np.fromfile(D+'/panele.bin','<i2').reshape(-1,6)/np.array([50,50,50,50,100,1000]); a=PN[:,5]; dv=np.c_[np.cos(a),np.sin(a)]*PN[:,4:5]/2; gv=np.c_[-np.sin(a),np.cos(a)]*.035; Q=[PN[:,:2]+e*dv+o*gv for e,o in((-1,-1),(1,-1),(1,1),(-1,1))]; V=np.stack([np.c_[q,PN[:,2]+t*PN[:,3]] for t in(0,1) for q in Q],1).reshape(-1,3); mesh('panele',V.tolist(),[(8*i+c,8*i+(c+1)%4,8*i+4+(c+1)%4,8*i+4+c) for i in range(len(PN)) for c in range(4)],[M[0]])      # na stronie jako instancje
for t,x,y,k,s,_ in MA['lodzie']:                # rozstawienie w renderze i .blend
    for cz in('kadlub','reszta'): o=bpy.data.objects.new('lodka',wz['lodz_%s_%s'%(t,cz)].data); o.location=(x,y,0); o.rotation_euler=(0,0,k); o.scale=(s,s,s); C.collection.objects.link(o)
for o in wz.values(): bpy.data.objects.remove(o)
# drzewa tylko do renderu i pliku .blend
ln=bpy.data.materials.new; lisc=mat('liscie_istniejace',(.075,.115,.045),.95)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); ball=bpy.context.object; ball.data.materials.append(lisc); ball.location=(0,0,-500)
coll=bpy.data.collections.new('drzewa'); C.collection.children.link(coll)
for x,y,z,h in trees['pro']:
    o=bpy.data.objects.new('drzewo',ball.data); o.location=(x,y,z+h*.55); o.scale=(h*.33,h*.33,h*.48); coll.objects.link(o)
def kula(n,k):
    d=ball.data.copy(); d.materials.clear(); d.materials.append(mat(n,k,.95)); return d
NO=[kula('liscie_nowe',(.16,.30,.05)),kula('liscie_kolumnowe',(.10,.24,.05)),kula('wisnia',(.22,.38,.08)),kula('brzoza',(.24,.38,.08))]; RO=[(.27,.34),(.14,.42),(.29,.28),(.21,.38)]
for x,y,z,h,t in trees['nowe']: r,w=RO[int(t)]; o=bpy.data.objects.new('drzewo_nowe',NO[int(t)]); o.location=(x,y,z+h*(1-w)); o.scale=(h*r,h*r,h*w); coll.objects.link(o)
KK=[kula('krzew%d'%i,k) for i,k in enumerate(((.10,.2,.04),(.15,.27,.06),(.06,.14,.03),(.14,.28,.08),(.24,.36,.08),(.3,.42,.12),(.08,.12,.04)))]
for x,y,z,s,t in trees['krzewy']: o=bpy.data.objects.new('krzew',KK[int(t)]); o.location=(x,y,z+s*.3); o.scale=(s*.5,s*.5,s*.42); coll.objects.link(o)
pien=mat('pien',(.2,.14,.09)); bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=1,depth=1); pn=bpy.context.object; pn.data.materials.append(pien); pn.location=(0,0,-500)
for x,y,z,h in json.load(open(D+'/szpalery.json')):
    o=bpy.data.objects.new('szpaler',NO[0]); o.location=(x,y,z+h*.64); o.scale=(h*.25,h*.25,h*.36); coll.objects.link(o)
    o=bpy.data.objects.new('pien',pn.data); o.location=(x,y,z+h*.18); o.scale=(h*.018,h*.018,h*.36); coll.objects.link(o)
s=bpy.data.lights.new('slonce','SUN'); s.energy=4.2; s.angle=.02; s.color=(1,.93,.82); o=bpy.data.objects.new('slonce',s); o.rotation_euler=(math.radians(52),0,math.radians(-38)); C.collection.objects.link(o)
w=bpy.data.worlds.new('w'); C.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
from mathutils import Vector
cam=bpy.data.cameras.new('kamera'); cam.lens=42; cam.clip_end=5000; o=bpy.data.objects.new('kamera',cam); o.location=(-620,-900,520); o.rotation_euler=(Vector((-50,-120,0))-o.location).to_track_quat('-Z','Y').to_euler(); C.collection.objects.link(o); C.camera=o
C.render.engine='CYCLES'; C.cycles.samples=96; C.cycles.use_denoising=True; C.render.resolution_x=1600; C.render.resolution_y=1000; C.render.film_transparent=True; C.view_settings.view_transform='Filmic'; C.view_settings.look='Medium High Contrast'; C.view_settings.exposure=-.75
try:
    pr=bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX','CUDA'):
        try:
            pr.compute_device_type=t; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; C.cycles.device='GPU'; break
        except Exception: pass
except Exception as e: print(e)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D+'/lagoon.blend')
C.render.filepath=D+'/render.png'
if not os.environ.get('BEZ_RENDERU'): bpy.ops.render.render(write_still=True)
print('TROJKATY',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in C.collection.objects if o.type=='MESH'})
