# Buổi học 19/12 – Sản xuất 1: tăng tốc render Cycles CPU + màu tươi + nón theo đà (tự viết)
# So sánh các cấu hình render 1 khung 720×1280 của cùng cảnh Hạt Gạo đơn giản.
# Dùng: python3 render_3d_nhanh.py thu_muc_ra
import bpy, math, time, sys
OUT = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
def vl(ten, mau, nham=0.5):
    m = bpy.data.materials.new(ten); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*mau, 1); b.inputs['Roughness'].default_value = nham
    return m
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(vl('dat', (0.30, 0.55, 0.18), 0.9))
bpy.ops.object.empty_add(location=(0, 0, 0)); goc = bpy.context.object
def gan(o, cha):
    o.parent = cha; o.matrix_parent_inverse = cha.matrix_world.inverted()
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(0, 0, 1.05))
than = bpy.context.object; than.scale = (0.72, 0.68, 1.05); bpy.ops.object.shade_smooth()
than.data.materials.append(vl('gao', (0.97, 0.95, 0.9), 0.35)); gan(than, goc)
# Nón gắn vào Empty "ban_le_non" ở đỉnh đầu → xoay trễ theo người (chuyển động kế tiếp)
bpy.ops.object.empty_add(location=(0, 0, 2.05)); ban_le = bpy.context.object; gan(ban_le, goc)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.4, depth=0.85, location=(0, 0, 2.4))
non = bpy.context.object; bpy.ops.object.shade_smooth(); non.data.materials.append(vl('non', (0.86, 0.62, 0.20), 0.7)); gan(non, ban_le)
for x in (-0.25, 0.25):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.13, location=(x, -0.64, 1.25))
    e = bpy.context.object; e.scale = (1, 0.5, 1.3); e.data.materials.append(vl('mat', (0.03, 0.02, 0.02), 0.1)); gan(e, goc)
# Thân nhảy (z) + nghiêng; nón xoay theo CHẬM 2 khung, biên độ ×1,6, rồi lắc tắt dần
THAN = [(1, 0, 0), (6, 0, -8), (9, 0.9, 6), (15, 1.6, 0), (21, 0, -4), (26, 0, 2), (32, 0, 0)]   # (khung, z, nghiêng độ)
for k, z, ng in THAN:
    goc.location.z = z; goc.rotation_euler.y = math.radians(ng)
    goc.keyframe_insert('location', index=2, frame=k); goc.keyframe_insert('rotation_euler', index=1, frame=k)
TRE, HE = 2, 1.6
for k, z, ng in THAN:
    ban_le.rotation_euler.y = math.radians(-ng * HE * 0.5)   # nghiêng ngược chiều thân = bị kéo lại
    ban_le.keyframe_insert('rotation_euler', index=1, frame=k + TRE)
for k, a in [(34, 5), (37, -3), (40, 1.5), (44, 0)]:            # lắc tắt dần sau khi người đã dừng
    ban_le.rotation_euler.y = math.radians(a); ban_le.keyframe_insert('rotation_euler', index=1, frame=k)
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 3.5
s.rotation_euler = (math.radians(50), math.radians(15), math.radians(35)); s.data.angle = math.radians(10)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.75, 1, 1)
bpy.ops.object.camera_add(location=(0, -8.5, 2.2), rotation=(math.radians(85), 0, 0)); sc.camera = bpy.context.object
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.frame_set(9)
CAUHINH = [  # (tên, rộng, cao, mẫu, ngưỡng nhiễu, số nảy, chế độ màu, lọc trước OIDN)
    ('720_16mau_ACCURATE', 720, 1280, 16, 0.1, 2, 'Standard', 'ACCURATE'),
    ('720_8mau_FAST', 720, 1280, 8, 0.1, 2, 'Standard', 'FAST'),
    ('540_8mau_FAST', 540, 960, 8, 0.1, 2, 'Standard', 'FAST'),
    ('540_16mau_FAST', 540, 960, 16, 0.1, 2, 'Standard', 'FAST'),
    ('360_16mau_FAST', 360, 640, 16, 0.1, 2, 'Standard', 'FAST'),
]
for ten, W, H, mau, ng, nay, vt, loc in CAUHINH:
    c = sc.cycles; c.samples = mau; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = loc
    c.use_adaptive_sampling = ng > 0
    if ng > 0: c.adaptive_threshold = ng
    c.max_bounces = nay; c.diffuse_bounces = min(nay, 2); c.glossy_bounces = min(nay, 2)
    c.transmission_bounces = nay; c.transparent_max_bounces = 4
    sc.view_settings.view_transform = vt; sc.view_settings.look = 'None'
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.filepath = f'{OUT}/{ten}.png'
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'{ten}: {W}x{H} {time.time()-t:.2f} s/khung', flush=True)
# kiểm tra nón trễ: góc nón vs thân ở vài khung
for k in (6, 8, 10, 22, 24, 34, 38):
    sc.frame_set(k)
    print(f'k{k}: than {math.degrees(goc.rotation_euler.y):5.1f}°  non {math.degrees(ban_le.rotation_euler.y):5.1f}°')
