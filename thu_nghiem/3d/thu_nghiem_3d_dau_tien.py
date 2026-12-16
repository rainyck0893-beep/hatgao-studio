import bpy, math, time, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
W, H = int(sys.argv[1]), int(sys.argv[2]); samples = int(sys.argv[3])
def mat(name, col, rough=0.5, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if sss: 
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.3, 0.25, 0.2)
    return m
# ground
bpy.ops.mesh.primitive_plane_add(size=40); g = bpy.context.object; g.data.materials.append(mat('g', (0.55, 0.36, 0.2), 0.8))
# rice body
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1, location=(0, 0, 1.6)); body = bpy.context.object
body.scale = (0.72, 0.68, 1.05); bpy.ops.object.shade_smooth()
body.data.materials.append(mat('rice', (0.97, 0.95, 0.9), 0.35, 0.25))
# hat
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=1.45, depth=0.9, location=(0, 0, 2.95)); hat = bpy.context.object
bpy.ops.object.shade_smooth(); hat.data.materials.append(mat('hat', (0.86, 0.68, 0.33), 0.7))
# eyes
for x in (-0.25, 0.25):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(x, -0.66, 1.8)); e = bpy.context.object
    e.scale = (1, 0.5, 1.3); bpy.ops.object.shade_smooth(); e.data.materials.append(mat('eye', (0.03, 0.02, 0.02), 0.1))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(x - 0.04, -0.72, 1.88)); h = bpy.context.object; h.data.materials.append(mat('hl', (1, 1, 1), 0.1))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(x * 1.9, -0.6, 1.55)); ch = bpy.context.object
    ch.scale = (1, 0.3, 0.6); ch.data.materials.append(mat('ck', (1, 0.5, 0.55), 0.6))
# lights & world
bpy.ops.object.light_add(type='SUN', location=(3, -4, 6)); sun = bpy.context.object; sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), math.radians(15), math.radians(35)); sun.data.angle = math.radians(8)
bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3)); fl = bpy.context.object; fl.data.energy = 250; fl.data.size = 4; fl.rotation_euler = (math.radians(60), 0, math.radians(-45))
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.85, 1.0, 1); world.node_tree.nodes['Background'].inputs[1].default_value = 0.8
# camera
bpy.ops.object.camera_add(location=(0, -6.5, 2.2), rotation=(math.radians(86), 0, 0)); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 40
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.render.filepath = f'/home/claude/t3d/frame_{W}.png'
t = time.time(); bpy.ops.render.render(write_still=True); print('render_s', round(time.time() - t, 2))
