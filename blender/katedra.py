# Katedra: okolica/katedra.gltf (SketchUp) -> polozenie z kat_fit.json, jedna tekstura 2048 px zamiast 157, wynik okolica/katedra.blend i katedra.png
import bpy,os,json,math,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D+'/okolica/katedra_zrodlo/katedra.gltf'); C=bpy.context.scene
F=json.load(open(D+'/kat_fit.json')); sx,a,dx,dy,sy=F['p']; c0,c1=F['c0'],F['c1']; z0=json.load(open(D+'/okolica/katedra_z.json')); a=math.radians(a)
M=[o for o in C.objects if o.type=='MESH' and len(o.data.polygons)]; bpy.ops.object.select_all(action='DESELECT')
for o in M: o.data=o.data.copy(); w=o.matrix_world.copy(); o.parent=None; o.data.transform(w); o.matrix_world.identity(); o.select_set(True)
bpy.context.view_layer.objects.active=M[0]; bpy.ops.object.join(); o=bpy.context.object; me=o.data; me.name=o.name='okolica_katedra'
v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); x=(v[:,0]-c0[0])*sx; y=(v[:,1]-c0[1])*sy; z=v[:,2]-v[:,2].min()+z0-.15
me.vertices.foreach_set('co',np.c_[x*math.cos(a)-y*math.sin(a)+c1[0]+dx,x*math.sin(a)+y*math.cos(a)+c1[1]+dy,z].ravel()); me.update()
for k in list(bpy.data.objects):
    if k!=o: bpy.data.objects.remove(k)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.delete_loose(); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.002); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.object.mode_set(mode='OBJECT')
stare=me.uv_layers.active.name; n=me.uv_layers.new(name='wypal')
for m in me.materials:                      # stare UV jawnie, zeby wypalanie nie wzielo nowych
    t=m.node_tree; u=t.nodes.new('ShaderNodeUVMap'); u.uv_map=stare
    for q in list(t.nodes):
        if q.type=='TEX_IMAGE' and not q.inputs['Vector'].is_linked: t.links.new(u.outputs[0],q.inputs['Vector'])
        if q.type=='BSDF_PRINCIPLED': q.inputs['Metallic'].default_value=0; q.inputs['Alpha'].default_value=q.inputs['Alpha'].default_value
me.uv_layers.active=n; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=.0015,area_weight=0,scale_to_bounds=False,correct_aspect=False); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin=.0012); bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('katedra',2048,2048)
for m in me.materials: q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=im; m.node_tree.nodes.active=q
C.render.engine='CYCLES'; C.cycles.samples=8; C.render.bake.use_pass_direct=False; C.render.bake.use_pass_indirect=False; C.render.bake.margin=6; bpy.ops.object.bake(type='DIFFUSE'); im.filepath_raw=D+'/okolica/katedra.png'; im.file_format='PNG'; im.save()
me.uv_layers.remove(me.uv_layers[stare]); [me.uv_layers.remove(l) for l in list(me.uv_layers) if l.name!='wypal']; me.materials.clear(); m=bpy.data.materials.new('katedra'); m.use_nodes=True; q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=im; m.node_tree.links.new(q.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); me.materials.append(m); me.polygons.foreach_set('material_index',[0]*len(me.polygons))
print('KATEDRA',len(me.polygons),z0); bpy.ops.wm.save_as_mainfile(filepath=D+'/okolica/katedra.blend')
