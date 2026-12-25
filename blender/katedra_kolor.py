# Katedra bez tekstur: kazda sciana dostaje jeden z pieciu kolorow, dobrany z wypalonej tekstury (katedra.py)
import bpy,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/okolica/'; bpy.ops.wm.open_mainfile(filepath=D+'katedra.blend'); o=bpy.data.objects['okolica_katedra']; me=o.data
im=bpy.data.images.load(D+'katedra.png'); W,H=im.size; P=np.array(im.pixels[:]).reshape(H,W,4)[...,:3]; uv=me.uv_layers[0].data
KOL=dict(cegla=(176,120,102),jasna=(204,176,148),dach=(196,146,126),miedz=(150,184,172),tynk=(222,214,198)); lin=lambda c:[(v/255)**2.2 for v in c]
V=[];F=[];C=[];ile={};KP=[]
me.calc_loop_triangles(); mw=o.matrix_world
for p in me.polygons:
    u=np.array([uv[i].uv[:] for i in p.loop_indices]); c=u.mean(0); q=np.concatenate([c+(u-c)*t for t in(0,.3,.6,.85)]); px=P[np.clip((q[:,1]*H).astype(int),0,H-1),np.clip((q[:,0]*W).astype(int),0,W-1)]; m=np.median(px,axis=0); r,g,b=m
    if abs(p.normal.z)>.25: k='miedz' if g>r*.98 and g>.35 else 'dach'
    elif r>.6 and b>.45 and r-b<.22: k='tynk' if m.mean()<.9 else 'cegla'
    elif r>.5 and g>.36: k='jasna'
    else: k='cegla'
    KP.append(k)
# trojkaty jednej plaskiej sciany (wspolna krawedz, ta sama normalna) maja wspolny kolor: ten o najwiekszej powierzchni
par=list(range(len(me.polygons))); E={}
def fi(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
for p in me.polygons:
    for e in p.edge_keys: E.setdefault(tuple(sorted(tuple(round(c,2) for c in me.vertices[v].co) for v in e)),[]).append(p.index)
for l in E.values():
    for i in l:
        for j in l:
            if i<j and abs(me.polygons[i].normal.dot(me.polygons[j].normal))>.995: par[fi(i)]=fi(j)
SU={}
for p in me.polygons: q=SU.setdefault(fi(p.index),{}); q[KP[p.index]]=q.get(KP[p.index],0)+p.area
for p in me.polygons:
    q=SU[fi(p.index)]; k=max(q,key=q.get); ile[k]=ile.get(k,0)+round(p.area); n=len(V); V+=[tuple(mw@me.vertices[i].co) for i in p.vertices]; F.append(tuple(range(n,n+len(p.vertices)))); C+=[lin(KOL[k])+[1]]*len(p.vertices)
print('KOLORY m2',ile); n=bpy.data.meshes.new('okolica_katedra'); n.from_pydata(V,[],F); a=n.color_attributes.new('Col','BYTE_COLOR','POINT'); a.data.foreach_set('color',np.array(C).ravel())
m=bpy.data.materials.new('katedra_kolor'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeVertexColor'); t.layer_name='Col'; m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); n.materials.append(m)
bpy.data.objects.remove(o); q=bpy.data.objects.new('okolica_katedra',n); bpy.context.scene.collection.objects.link(q); bpy.ops.wm.save_as_mainfile(filepath=D+'katedra_kolor.blend')
