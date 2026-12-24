# lagoon.blend + zielen z kadry.py -> FBX i lista rozstawienia dla Unreala. blender -b lagoon.blend -P ue_eksport.py -- . 1600 1 0
import os,sys,json,math
D=os.path.dirname(os.path.abspath(__file__)); src=open(D+'/kadry.py',encoding='utf8').read(); src=src[:src.index("# --- trawa: drobna faktura")]
exec(compile(src,D+'/kadry.py','exec'),globals()); OUT='G:/ZolcinoUE/Zrodla'
inst={}; poj=[]; zrodlo={}
for o in list(bpy.data.objects):
    if o.type!='MESH' or (o.location.z<-400) or not o.data.polygons: continue
    k=o.name.split('.')[0]
    if o.data.users>1 or k in('drzewo','drzewo_nowe','szpaler','pien','krzew','trz','lodka'):
        n=k+'_'+o.data.name.replace('.','_').replace(' ','_'); zrodlo[n]=o.data
        inst.setdefault(n,[]).append([round(v,3) for v in(*o.location,o.rotation_euler[2],*o.scale)])
    elif k not in('cokol','woda','teren_srodek','teren_lacznik'): poj.append(o)
def eksport(obs,plik):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.export_scene.fbx(filepath=OUT+'/'+plik,use_selection=True,object_types={'MESH'},mesh_smooth_type='OFF',use_mesh_modifiers=False,colors_type='LINEAR',bake_anim=False,path_mode='STRIP',axis_forward='-Z',axis_up='Y')
for o in poj:
    o.hide_render=False
    if o.name.startswith('budynek') : o.data.use_auto_smooth=True; o.data.auto_smooth_angle=math.radians(22); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
for o in poj:                                             # panele zawsze licem do gory (Unreal nie rysuje tylu scianek)
    k=[i for i,m in enumerate(o.data.materials) if m and m.name.split('.')[0]=='panel_sloneczny']
    for p in o.data.polygons:
        if p.material_index in k and p.normal.z<0: p.flip()
# --- balustrady budynkow do osobnej siatki: prawdziwa przezroczystosc nie dziala w Nanite
import bmesh
bv=[];bf=[]; bmat=None
for o in poj:
    if not o.name.startswith('budynek'): continue
    k=[i for i,m in enumerate(o.data.materials) if m and m.name.split('.')[0]=='balustrada']
    if not k: continue
    bmat=o.data.materials[k[0]]; w=[p for p in o.data.polygons if p.material_index in k]
    for p in w: n=len(bv); bv+=[tuple(o.matrix_world@o.data.vertices[i].co) for i in p.vertices]; bf.append(tuple(range(n,n+len(p.vertices))))
    if w: b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index in k],context='FACES'); b.to_mesh(o.data); b.free()
ob=bpy.data.objects.new('balustrady',siatka('balustrady',bv,bf,[bmat])); C.collection.objects.link(ob); poj.append(ob); print('SZKLO balustrady',len(bf))
# --- szklo: UV0 = (metry wzdluz sciany, metry nad podloga), UV1 = (numer pokoju bazowy, ziarno) dla wnetrz w materiale M_Szklo
OS=np.load(D+'/fal_os.npy'); SOS=np.r_[0,np.cumsum(np.linalg.norm(np.diff(OS,axis=0),axis=1))]; TOS=np.gradient(OS,axis=0); TOS/=np.linalg.norm(TOS,axis=1)[:,None]; ile_sz=0; PK=4.5
for o in poj:
    if not o.name.startswith('budynek'): continue
    me=o.data; mi=[i for i,m in enumerate(me.materials) if m and m.name.split('.')[0]=='szklo']; u0=me.uv_layers.new(name='UV0') if not me.uv_layers else me.uv_layers[0]; u1=me.uv_layers.new(name='UV1') if len(me.uv_layers)<2 else me.uv_layers[1]
    nr=int(o.name.split('_')[1][:3]); vs=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',vs); vs=vs.reshape(-1,3); sr=vs[:,:2].mean(0); a0=np.zeros((len(me.loops),2)); a1=a0.copy()
    for p in me.polygons:
        if p.material_index not in mi or abs(p.normal.z)>.5: continue
        q=vs[list(p.vertices)]; n=np.array(p.normal[:2]); n/=np.linalg.norm(n); t=np.array([-n[1],n[0]]); u=(q[:,:2]-sr)@t
        if nr==75:
            j=int(np.argmin(((OS-q[:,:2].mean(0))**2).sum(1))); c=TOS[j]@t
            if abs(c)>.6: u=np.sign(c)*(SOS[j]+(q[:,:2]-OS[j])@TOS[j])
        zd=q[:,2].min(); H=np.ptp(q[:,2]); 
        if nr==75 and zd<1.: zd=1.5
        b=math.floor(u.min()/PK); l=list(p.loop_indices); a0[l,0]=u-b*PK; a0[l,1]=q[:,2]-zd; a1[l,0]=b%97; a1[l,1]=(round(zd*3.1)*7+nr*13)%101+(.5 if H>3.35 else 0); ile_sz+=1
    a0[:,1]=1-a0[:,1]; u0.data.foreach_set('uv',a0.ravel()); u1.data.foreach_set('uv',a1.ravel())
print('SZKLO',ile_sz)
bud=[o for o in poj if o.name.startswith('budynek')]; reszta=[o for o in poj if o not in bud]
print('POJ',[(o.name,len(o.data.polygons),[m.name for m in o.data.materials if m]) for o in reszta])
eksport(bud,'budynki.fbx'); eksport(reszta,'teren.fbx')
# --- laka i brzeg: rosliny rozstawione przez laka.py
def roslina(n,ile,r0,sz,wys,kol,kwiat=None,glow=.05,palka=False):
    v=[];f=[];mi=[]; m=[mat('trawa_'+n,kol)]+([mat('kwiat_'+n,kwiat)] if kwiat else [])
    for i in range(ile):
        a,q,h=rng.uniform(0,6.28),r0*math.sqrt(rng.random()),rng.uniform(.55,1.)*wys; x,y=q*math.cos(a),q*math.sin(a); b=rng.uniform(0,6.28); dx,dy=sz*math.cos(b),sz*math.sin(b); l=rng.uniform(.05,.35)*wys; k=len(v); X,Y=x+l*math.cos(a),y+l*math.sin(a); v+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x+dx*.6+l*.4*math.cos(a),y+dy*.6+l*.4*math.sin(a),h*.62),(X,Y,h)]; f.append((k,k+1,k+2,k+3)); mi.append(0)
        if kwiat and i%3==0:
            k=len(v)
            if palka: v+=[(X+.022*math.cos(e),Y+.022*math.sin(e),h+z_) for z_ in(-.2,.0) for e in(0,2.1,4.2)]; f+=[(k+e,k+(e+1)%3,k+3+(e+1)%3,k+3+e) for e in range(3)]; mi+=[1]*3
            else: g=glow*rng.uniform(.7,1.3); v+=[(X,Y,h-.4*g)]+[(X+g*math.cos(e),Y+g*math.sin(e),h+.25*g) for e in np.arange(6)*1.047]; f+=[(k,k+1+e,k+1+(e+1)%6) for e in range(6)]; mi+=[1]*6
    return siatka(n,v,f,m,mi)
RO=dict(murawa=roslina('murawa',90,1.,.012,.34,(.13,.19,.05)),wiechlina=roslina('wiechlina',90,1.,.009,.75,(.3,.27,.12)),turzyca=roslina('turzyca',110,.6,.014,.8,(.09,.15,.045)),rumian=roslina('rumian',54,.8,.007,.5,(.12,.2,.05),(.8,.78,.68),.035),chaber=roslina('chaber',54,.8,.007,.55,(.12,.19,.06),(.12,.16,.6),.03),jaskier=roslina('jaskier',54,.8,.007,.45,(.13,.21,.05),(.75,.55,.04),.028),krwawnica=roslina('krwawnica',45,.5,.012,1.1,(.12,.18,.06),(.4,.08,.32),.05),palka=roslina('palka',42,.6,.013,1.9,(.16,.21,.07),(.13,.06,.025),palka=True),oczeret=roslina('oczeret',40,1.,.011,1.6,(.2,.23,.08)))
for n,l in json.load(open(D+'/laka.json')).items(): zrodlo['trz_'+n]=RO[n]; inst['trz_'+n]=l
wz=[]
for n,me in zrodlo.items():
    o=bpy.data.objects.new(n,me.copy()); o.data.name=n; C.collection.objects.link(o); wz.append(o)
eksport(wz,'wzorce.fbx'); json.dump(inst,open(OUT+'/rozstawienie.json','w'))
import collections
for n,l in inst.items(): print('INST',n,len(l),len(zrodlo[n].polygons),[m.name for m in zrodlo[n].materials if m])
json.dump({m.name:list(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]+[m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value] for m in bpy.data.materials if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes},open(OUT+'/materialy.json','w'),indent=1)
import shutil; shutil.copy(D+'/tex_projekt.png',OUT+'/tex_projekt.png'); print('TEREN',float(T.min()),float(T.max()),float(T[1100:,300:500].min()))
