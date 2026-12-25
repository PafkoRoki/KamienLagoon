import bpy,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); G=np.load(D+'/okolica/geo.npz'); bpy.ops.wm.read_factory_settings(use_empty=True)
for n in('teren','cokol','miasto','pomosty'):
    me=bpy.data.meshes.new('okolica_'+n); v=G[n+'_v']; me.from_pydata(v.tolist(),[],G[n+'_f'].tolist()); m=bpy.data.materials.new(n); m.use_nodes=True
    if n=='teren':
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); l=me.uv_layers.new(); i=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',i); l.data.foreach_set('uv',np.c_[(v[:,0]+1000)/2000,(v[:,1]+1000)/2000][i].ravel())
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.new('x',2,2); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    if n+'_c' in G.files:
        c=G[n+'_c']; a=me.color_attributes.new('Col','BYTE_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel()); t=m.node_tree.nodes.new('ShaderNodeVertexColor'); t.layer_name='Col'; m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    me.materials.append(m); me.update(); o=bpy.data.objects.new('okolica_'+n,me); bpy.context.scene.collection.objects.link(o)
# katedra w Kamieniu Pomorskim: model SketchUp dopasowany do obrysu z mapy, tekstura wypalona w katedra.py
with bpy.data.libraries.load(D+'/okolica/katedra_kolor.blend') as (a,b): b.objects=['okolica_katedra']
bpy.context.scene.collection.objects.link(b.objects[0])
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=D+'/okolica.glb',export_format='GLB',export_image_format='NONE',export_normals=False,export_yup=True,use_selection=True)
