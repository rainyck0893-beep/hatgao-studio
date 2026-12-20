# [Sản xuất – 1] Viền mảnh cho nhân vật 3D có khối: so Freestyle và Line Art (Grease Pencil) trên Cycles CPU
# Chạy: python3 vien_3d.py -- none|freestyle|lineart  (lineart cần GPU/EGL, không chạy trên máy không màn hình)
import bpy, time, sys, math
che_do = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'freestyle'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def vl(ten, mau):
    m = bpy.data.materials.new(ten); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*mau, 1)
    b.inputs['Roughness'].default_value = 0.55
    return m
than_m, nau_m, non_m = vl('than', (0.95, 0.93, 0.86)), vl('nau', (0.35, 0.2, 0.12)), vl('non', (0.85, 0.65, 0.3))
def them(o, m): o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=(0,0,1)); t = bpy.context.object; t.scale=(0.75,0.65,1.0); them(t, than_m)
for x in (-0.3, 0.3):  # chân dày (khối), không phải que
    bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.5, location=(x,0,0.25)); them(bpy.context.object, nau_m)
for x, g in ((-0.8, 35), (0.8, -35)):  # tay dày
    bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=0.6, location=(x,0,1.05), rotation=(0, math.radians(g+90), 0)); them(bpy.context.object, nau_m)
bpy.ops.mesh.primitive_cone_add(radius1=0.95, depth=0.45, location=(0,0,2.1)); them(bpy.context.object, non_m)
for x in (-0.25, 0.25):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(x,-0.62,1.15)); them(bpy.context.object, nau_m)
bpy.ops.mesh.primitive_plane_add(size=12); dat = them(bpy.context.object, vl('dat', (0.55, 0.75, 0.45)))
nen = bpy.data.collections.new('nen'); sc.collection.children.link(nen); sc.collection.objects.unlink(dat); nen.objects.link(dat)  # nền không vẽ viền
bpy.ops.object.camera_add(location=(0,-6.5,1.6), rotation=(math.radians(88),0,0)); sc.camera = bpy.context.object
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(30))); bpy.context.object.data.energy = 3.5
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.8, 0.65, 1)
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280
c = sc.cycles; c.samples = 8; c.use_denoising = True; c.denoising_prefilter = 'FAST'; c.adaptive_threshold = 0.1; c.max_bounces = 2
sc.view_settings.view_transform = 'Standard'
if che_do == 'freestyle':
    r.use_freestyle = True; r.line_thickness_mode = 'ABSOLUTE'; r.line_thickness = 2.4
    fs = sc.view_layers[0].freestyle_settings; fs.mode = 'EDITOR'
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('vien')
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('vien')
    ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
    ls.select_by_collection = True; ls.collection = nen; ls.collection_negation = 'EXCLUSIVE'
    st = ls.linestyle; st.color = (0.36, 0.22, 0.13); st.thickness = 2.4
elif che_do == 'lineart':
    gp = bpy.data.grease_pencils_v3.new('vien') if hasattr(bpy.data, 'grease_pencils_v3') else bpy.data.grease_pencils.new('vien')
    o = bpy.data.objects.new('vien', gp); sc.collection.objects.link(o)
    gp.layers.new('L'); mt = bpy.data.materials.new('mv'); bpy.data.materials.create_gpencil_data(mt); mt.grease_pencil.color = (0.36, 0.22, 0.13, 1); gp.materials.append(mt)
    md = o.modifiers.new('la', 'LINEART'); md.source_type = 'SCENE'; md.target_layer = 'L'; md.target_material = mt
    md.use_contour = True; md.use_crease = False; md.use_intersection = True; md.radius = 0.006
r.filepath = f'/tmp/vien_{che_do}.png'
t0 = time.time(); bpy.ops.render.render(write_still=True); print('KET_QUA', che_do, round(time.time()-t0, 2), 'giay/khung')
