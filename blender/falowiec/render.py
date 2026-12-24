import bpy,json,math,sys,os,pickle
import numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; war=A[0]; kad=A[1].split(','); D=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(D+'/fal.json')); C=bpy.context.scene
st=json.load(open(D+'/stare.json'))      # obrysy starego i nowego budynku
def inside(P,x,y):
    r=False; j=len(P)-1
    for i in range(len(P)):
        if (P[i][1]>y)!=(P[j][1]>y) and x<(P[j][0]-P[i][0])*(y-P[i][1])/(P[j][1]-P[i][1])+P[i][0]: r=not r
        j=i
    return r
if war!='dzis':
    import bmesh; o=bpy.data.objects['zabudowa_4UMW']; bm=bmesh.new(); bm.from_mesh(o.data); V=[v for v in bm.verts if any(inside(p,v.co.x,v.co.y) for p in st['stary'])]; bmesh.ops.delete(bm,geom=V,context='VERTS'); bm.to_mesh(o.data); bm.free()
    for o in list(bpy.data.collections['drzewa'].objects):
        if any(inside(p,o.location.x,o.location.y) for p in st['nowy']): bpy.data.objects.remove(o)
    def mat(n,c,r=.7,me=0,sp=.3,al=1):
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me; b.inputs['Specular'].default_value=sp; b.inputs['Alpha'].default_value=al; return m
    K=dict(szklo=mat('f_szklo',(.045,.085,.1),.06,.35,.9),rama=mat('f_rama',(.05,.055,.06),.5),drewno=mat('f_drewno',(.42,.25,.12),.6),bialy=mat('f_bialy',(.82,.81,.78),.55),taras=mat('f_taras',(.5,.44,.36),.8),zielen=mat('f_zielen',(.14,.24,.05),.95),balustrada=mat('f_bal',(.5,.65,.68),.05,0,.6,.22),lamela=mat('f_lamela',(.52,.33,.16),.45,.1),piasek=mat('f_piasek',(.74,.68,.57),.7),trawa=mat('f_trawa',(.25,.4,.1),.95))
    for gr in('wsp','grunt',war):
        for n,(v,f) in J[gr].items():
            me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(K[n]); me.update(); C.collection.objects.link(bpy.data.objects.new('fal_'+n,me))
c=C.camera; C.cycles.samples=64; sl=bpy.data.objects['slonce']; sl.rotation_euler=(math.radians(50),0,math.radians(-62)); C.view_settings.exposure=-.6; nt=C.world.node_tree; sk=nt.nodes.new('ShaderNodeTexSky'); sk.sky_type='NISHITA'; sk.sun_disc=False; sk.sun_elevation=math.radians(38); sk.sun_rotation=math.radians(242); nt.links.new(sk.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.17
KAM=dict(lot=((-330,-560,150),(-62,-270,2),34,1500,850),woda=((-262,-372,40),(-112,-300,9),32,1500,850),blisko=((-208,-300,27),(-147,-262,14.5),42,1200,850),dziedz=((-62,-285,24),(-140,-262,11),26,1200,850),poludnie=((-52,-438,14),(-52,-362,10),28,1200,850),gora=((-60,-262,420),(-60,-262,0),38,1100,1000))
for k in kad:
    p,t,le,w,h=KAM[k]; c.location=p; c.data.lens=le; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); C.render.resolution_x=w; C.render.resolution_y=h; C.render.film_transparent=False; C.render.filepath=D+'/r_%s_%s.png'%(war,k); bpy.ops.render.render(write_still=True)
