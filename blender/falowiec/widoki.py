import bpy,math,sys,os
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__)); C=bpy.context.scene; c=C.camera; C.cycles.samples=64; sl=bpy.data.objects['slonce']; sl.rotation_euler=(math.radians(50),0,math.radians(-62)); C.view_settings.exposure=-.6; nt=C.world.node_tree; sk=nt.nodes.new('ShaderNodeTexSky'); sk.sky_type='NISHITA'; sk.sun_disc=False; sk.sun_elevation=math.radians(38); sk.sun_rotation=math.radians(242); nt.links.new(sk.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.17
KAM=dict(lot=((-330,-560,150),(-62,-230,10),34,1500,850),woda=((-290,-420,45),(-70,-250,22),32,1500,850),wieza=((-205,-400,50),(-48,-268,24),46,1500,1000),ulica=((-92,-184,9),(-44,-118,25),19,1200,1000),ogrod=((-175,-430,95),(-48,-230,22),40,1500,1000),bloki=((-150,-30,75),(-265,70,8),30,1500,1000),gora=((-60,-222,520),(-60,-222,0),38,1100,1000))
AN='analiza' in sys.argv
if AN:
    import json; J=json.load(open(D+'/../mapa.json')); lo,hi=J['k']; R=[(0,(.03,.12,.42)),(.35,(.07,.5,.62)),(.6,(.95,.8,.2)),(.8,(.93,.4,.05)),(1,(.7,.04,.03))]; V=[];F=[];K=[]
    for a,b,cx,d,z0,z1,h in J['m']:
        t=min(1,max(0,h/hi)); i=max(j for j in range(4) if R[j][0]<=t); u=(t-R[i][0])/(R[i+1][0]-R[i][0]); k=[x*(1-u)+y*u for x,y in zip(R[i][1],R[i+1][1])]; n=len(V); V+=[(a,b,z0),(cx,d,z0),(cx,d,z1),(a,b,z1)]; F.append((n,n+1,n+2,n+3)); K+=[(*k,1)]*4
    me=bpy.data.meshes.new('an'); me.from_pydata(V,[],F); q=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); q.data.foreach_set('color',[x for k in K for x in k]); m=bpy.data.materials.new('an'); m.use_nodes=True; nd=m.node_tree.nodes; e=nd.new('ShaderNodeVertexColor'); e.layer_name='Col'; m.node_tree.links.new(e.outputs[0],nd['Principled BSDF'].inputs['Base Color']); me.materials.append(m); C.collection.objects.link(bpy.data.objects.new('an',me))
for k in sys.argv[sys.argv.index('--')+1].split(','):
    p,t,le,w,h=KAM[k]; c.location=p; c.data.lens=le; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); C.render.resolution_x=w; C.render.resolution_y=h; C.render.film_transparent=False; C.render.filepath=D+'/%s_%s.png'%('an' if AN else 'w',k); bpy.ops.render.render(write_still=True)
