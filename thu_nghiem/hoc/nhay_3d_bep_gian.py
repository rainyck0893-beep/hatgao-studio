# Buổi học 17/12 – Sản xuất 1: nhảy 3D có bẹp/giãn bằng bpy (tự viết)
# Ý chính: mọi phần thân gắn vào 1 Empty "goc" đặt ở CHÂN nhân vật, nên
# scale của goc bẹp từ mặt đất lên; vị trí z dùng nội suy BACK/QUAD theo pha.
# Dùng: python3 nhay_3d_bep_gian.py 360 640 16 1,6,9,14,21,23,26 thu_muc_ra
import bpy, math, time, sys
W, H, MAU = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
KHUNG = [int(x) for x in sys.argv[4].split(',')]
OUT = sys.argv[5]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
def vl(ten, mau, nham=0.5):
    m = bpy.data.materials.new(ten); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*mau, 1); b.inputs['Roughness'].default_value = nham
    return m
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(vl('dat', (0.45, 0.62, 0.3), 0.9))
bpy.ops.object.empty_add(location=(0, 0, 0)); goc = bpy.context.object; goc.name = 'goc'
def gan(o):
    o.parent = goc; o.matrix_parent_inverse = goc.matrix_world.inverted()
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(0, 0, 1.05))
than = bpy.context.object; than.scale = (0.72, 0.68, 1.05); bpy.ops.object.shade_smooth()
than.data.materials.append(vl('gao', (0.97, 0.95, 0.9), 0.35)); gan(than)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.4, depth=0.85, location=(0, 0, 2.4))
non = bpy.context.object; bpy.ops.object.shade_smooth(); non.data.materials.append(vl('non', (0.86, 0.68, 0.33), 0.7)); gan(non)
for x in (-0.25, 0.25):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.13, location=(x, -0.64, 1.25))
    e = bpy.context.object; e.scale = (1, 0.5, 1.3); e.data.materials.append(vl('mat', (0.03, 0.02, 0.02), 0.1)); gan(e)
# --- Bảng pha (khung @24fps): nghỉ → chuẩn bị → bật → đỉnh → rơi → tiếp đất → vọt → ổn định
PHA = [  # (khung, z, scale_z, nội suy đoạn TIẾP THEO)
    (1, 0.0, 1.00, 'SINE'),    # nghỉ
    (6, 0.0, 0.70, 'EXPO'),    # chuẩn bị: bẹp sâu
    (9, 0.9, 1.25, 'QUAD'),    # bật: giãn dọc, đang lên
    (14, 1.6, 1.00, 'QUAD'),   # đỉnh (giữ nhịp)
    (16, 1.6, 1.00, 'QUAD'),
    (21, 0.0, 1.20, 'EXPO'),   # chạm đất: còn giãn
    (23, 0.0, 0.65, 'BACK'),   # bẹp mạnh rồi vọt quá
    (30, 0.0, 1.00, 'SINE'),   # ổn định
]
for k, z, sz, _ in PHA:
    goc.location.z = z
    s = 1 / math.sqrt(sz)               # giữ thể tích: x,y bù cho z
    goc.scale = (s, s, sz)
    goc.keyframe_insert('location', index=2, frame=k)
    goc.keyframe_insert('scale', frame=k)
ad = goc.animation_data.action
# Blender 4.4+: fcurves nằm trong layers/strips/channelbags; bản cũ: action.fcurves
def cac_fcurve(a):
    if hasattr(a, 'fcurves') and len(a.fcurves):
        return list(a.fcurves)
    out = []
    for ly in a.layers:
        for st in ly.strips:
            for cb in st.channelbags:
                out += list(cb.fcurves)
    return out
for fc in cac_fcurve(ad):
    for i, kp in enumerate(fc.keyframe_points):
        kp.interpolation = PHA[i][3]
        kp.easing = 'EASE_OUT' if PHA[i][3] == 'BACK' else 'AUTO'
        if PHA[i][3] == 'BACK':
            kp.back = 2.0
# ánh sáng + máy quay
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 3.5
s.rotation_euler = (math.radians(50), math.radians(15), math.radians(35)); s.data.angle = math.radians(10)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.85, 1, 1)
bpy.ops.object.camera_add(location=(0, -8.5, 2.2), rotation=(math.radians(85), 0, 0)); sc.camera = bpy.context.object
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = MAU
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = W, H
for k in KHUNG:
    sc.frame_set(k); sc.render.filepath = f'{OUT}/k{k:02d}.png'
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'khung {k}: z={goc.location.z:.2f} sz={goc.scale.z:.2f} render {time.time()-t:.1f}s', flush=True)
