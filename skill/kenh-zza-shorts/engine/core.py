import math, random, sys, subprocess, os
import numpy as np
import cv2
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
OUT = os.path.dirname(os.path.abspath(__file__))

def rgb(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def lerp(a, b, t):
    return a + (b - a) * t

# ---------------------------------------------------------------- paper texture
rng = np.random.default_rng(7)
_n = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
_n = cv2.GaussianBlur(_n, (0, 0), 1.2)
_n = cv2.resize(_n, (W, H), interpolation=cv2.INTER_CUBIC)
_f = rng.normal(0, 1, (H, W)).astype(np.float32)
_f = cv2.GaussianBlur(_f, (0, 0), 0.8)
_lo = rng.normal(0, 1, (12, 7)).astype(np.float32)
_lo = cv2.resize(_lo, (W, H), interpolation=cv2.INTER_CUBIC)
tex = 243 + _n * 4 + _f * 3 + _lo * 4
TEX = np.clip(tex, 215, 255).astype(np.uint8)
TEX3 = cv2.merge([TEX, TEX, TEX])

def watercolor(arr_bgra, keep_alpha=False):
    """soft bleed + pigment blotches on a static background"""
    if keep_alpha:
        small = cv2.resize(arr_bgra, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        small = cv2.GaussianBlur(small, (0, 0), 1.6)
        soft = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
        return cv2.addWeighted(arr_bgra, 0.5, soft, 0.5, 0)
    bgr = arr_bgra[:, :, :3]
    small = cv2.resize(bgr, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 2.2)
    soft = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    mixed = cv2.addWeighted(bgr, 0.45, soft, 0.55, 0)
    # pigment variation
    blot = (rng.normal(0, 1, (24, 14)).astype(np.float32))
    blot = cv2.resize(blot, (W, H), interpolation=cv2.INTER_CUBIC)
    lut_scale = (1.0 + blot * 0.035)[..., None]
    mixed = np.clip(mixed.astype(np.float32) * lut_scale, 0, 255).astype(np.uint8)
    out = arr_bgra.copy()
    out[:, :, :3] = mixed
    out[:, :, 3] = 255
    return out

def new_surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)

def surface_to_array(s):
    s.flush()
    buf = s.get_data()
    a = np.frombuffer(buf, np.uint8).reshape(H, s.get_stride() // 4, 4)[:, :W, :]
    return a.copy()

def array_to_surface(a):
    a = np.ascontiguousarray(a)
    s = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    s._keep = a  # keep buffer alive
    return s

def make_bg(draw_fn, keep_alpha=False):
    s, c = new_surface()
    draw_fn(c)
    return array_to_surface(watercolor(surface_to_array(s), keep_alpha))

# ---------------------------------------------------------------- shapes
def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def star4(c, x, y, r, a, col=(1, 0.96, 0.75)):
    c.save(); c.translate(x, y)
    pts = []
    for k in range(8):
        ang = -math.pi / 2 + k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.22
        pts.append((rr * math.cos(ang), rr * math.sin(ang)))
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgba(col[0], col[1], col[2], a); c.fill()
    c.restore()

def small_grain(c, x, y, r, ang, col=(1, 1, 1), a=1.0, outline=True):
    c.save(); c.translate(x, y); c.rotate(ang)
    ellipse(c, 0, 0, r * 0.62, r)
    c.set_source_rgba(col[0], col[1], col[2], a); c.fill_preserve()
    if outline:
        c.set_source_rgba(0.55, 0.45, 0.33, 0.55 * a); c.set_line_width(max(1.2, r * 0.12)); c.stroke()
    else:
        c.new_path()
    c.restore()

# ---------------------------------------------------------------- the character
def grain(c, x, y, s, rot=0.0, eyes=1.0, smile=0.6, wave=0.0, arm_up=0.0,
          squash=1.0, look=0.0, hat_tilt=0.0, legs_sit=False, mouth=None, brows=None, star=False, kieu_mat=None, non_dy=0.0):
    """s ~ height of body in px/100"""
    c.save()
    c.translate(x, y); c.rotate(rot)
    k = s / 100.0
    c.scale(k / math.sqrt(squash), k * squash)
    ink = rgb('#6e5238')
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # legs
    c.set_source_rgba(*ink); c.set_line_width(5)
    if legs_sit:
        c.move_to(-12, 44); c.curve_to(-14, 62, -28, 64, -34, 68); c.stroke()
        c.move_to(12, 44); c.curve_to(14, 62, 28, 64, 34, 68); c.stroke()
        ellipse(c, -37, 69, 7, 4.5); c.fill(); ellipse(c, 37, 69, 7, 4.5); c.fill()
    else:
        c.move_to(-12, 44); c.line_to(-15, 72); c.stroke()
        c.move_to(12, 44); c.line_to(15, 72); c.stroke()
        ellipse(c, -18, 74, 8, 4.5); c.fill(); ellipse(c, 18, 74, 8, 4.5); c.fill()
    # arms
    c.set_line_width(5)
    # left arm (viewer left)
    la = math.radians(lerp(35, -55, arm_up))
    c.move_to(-31, 6)
    c.line_to(-31 - 26 * math.cos(la), 6 + 26 * math.sin(la)); c.stroke()
    ellipse(c, -31 - 28 * math.cos(la), 6 + 28 * math.sin(la), 5, 5); c.fill()
    # right arm: waves
    ra = math.radians(lerp(35, -60, max(arm_up, min(1, abs(wave) > 0 and 1 or 0))) + (15 * math.sin(wave) if wave else 0))
    c.move_to(31, 6)
    ex, ey = 31 + 26 * math.cos(ra), 6 + 26 * math.sin(ra)
    c.line_to(ex, ey); c.stroke()
    ellipse(c, 31 + 28 * math.cos(ra), 6 + 28 * math.sin(ra), 5, 5); c.fill()
    # body
    ellipse(c, 0, 0, 34, 50)
    g = cairo.RadialGradient(-10, -16, 4, 0, 0, 58)
    g.add_color_stop_rgba(0, 1, 1, 1, 1)
    g.add_color_stop_rgba(0.6, 0.99, 0.98, 0.95, 1)
    g.add_color_stop_rgba(1, 0.90, 0.86, 0.77, 1)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(*ink); c.set_line_width(3.2); c.stroke()
    # bóng vành nón đổ xuống trán (mềm, theo khối thân)
    c.save(); ellipse(c, 0, 0, 34, 50); c.clip()
    bg_ = cairo.LinearGradient(0, -50, 0, -14)
    bg_.add_color_stop_rgba(0, 0.45, 0.32, 0.22, 0.42); bg_.add_color_stop_rgba(1, 0.45, 0.32, 0.22, 0)
    c.rectangle(-40, -52, 80, 40); c.set_source(bg_); c.fill(); c.restore()
    # little grain tip mark
    c.set_source_rgba(0.75, 0.68, 0.55, 0.6); c.set_line_width(2)
    c.move_to(-4, 46); c.curve_to(-2, 49, 2, 49, 4, 46); c.stroke()
    # shine
    ellipse(c, -15, -22, 5, 9); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
    # face (biểu cảm dùng chung trong fx.py)
    from fx import face
    face(c, eyes=eyes, smile=smile, look=look, mouth=mouth, brows=brows, star=star, kieu_mat=kieu_mat)
    # non la (conical hat)
    c.save(); c.translate(0, -36 + non_dy); c.rotate(hat_tilt)
    c.move_to(0, -58)
    c.line_to(-62, 2)
    c.curve_to(-30, 12, 30, 12, 62, 2)
    c.close_path()
    hg = cairo.LinearGradient(-40, -50, 40, 10)
    hg.add_color_stop_rgba(0, *rgb('#f7e2a3'))
    hg.add_color_stop_rgba(1, *rgb('#d8ae59'))
    c.set_source(hg); c.fill_preserve()
    c.set_source_rgba(*rgb('#8f6a2f')); c.set_line_width(3); c.stroke()
    c.set_source_rgba(*rgb('#b88a3c', 0.65)); c.set_line_width(1.6)
    for f in (0.35, 0.6, 0.82):
        c.move_to(-62 * f, -58 + 60 * f); c.curve_to(-20 * f, -50 + 64 * f, 20 * f, -50 + 64 * f, 62 * f, -58 + 60 * f); c.stroke()
    c.restore()
    c.restore()

# ---------------------------------------------------------------- captions
FONT = 'Montserrat'

# ---- ĐX11: nhật ký hộp chữ. make.py bật khi render (NHAT_KY_CHU = []), ghi ra <video>_chu.json;
# kiem_duyet_tu_dong.py đọc để chấm Tương phản và Vùng an toàn theo hộp chữ thật, không đoán từ ảnh.
NHAT_KY_CHU = None
T_HIEN_TAI = 0.0


def ghi_hop_chu(c, x0, y0, x1, y1, chu, mau_chu, mau_nen, loai):
    """Ghi hộp chữ (toạ độ người dùng của c) đổi ra điểm ảnh khung. mau_nen None = chữ không có nền riêng."""
    if NHAT_KY_CHU is None:
        return
    p = [c.user_to_device(x, y) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    xs, ys = [q[0] for q in p], [q[1] for q in p]
    NHAT_KY_CHU.append(dict(t=round(T_HIEN_TAI, 3), hop=[round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))],
                            chu=str(chu)[:40], mau_chu=mau_chu, mau_nen=mau_nen, loai=loai))


def wrap(c, text, maxw):
    words = text.split(' ')
    lines, cur = [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if c.text_extents(t)[4] > maxw and cur:
            lines.append(cur); cur = w_
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines

def caption(c, text, alpha, y=1395, size=54):
    if alpha <= 0:
        return
    c.save()
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    lines = wrap(c, text, 840)
    lh = size * 1.32
    boxh = lh * len(lines) + 56
    widths = [c.text_extents(l)[4] for l in lines]
    boxw = max(widths) + 90
    bx, by = (W - boxw) / 2, y - boxh / 2
    rrect(c, bx + 6, by + 10, boxw, boxh, 34); c.set_source_rgba(0.25, 0.15, 0.05, 0.18 * alpha); c.fill()
    rrect(c, bx, by, boxw, boxh, 34); c.set_source_rgba(1, 0.985, 0.95, 0.88 * alpha); c.fill()
    if alpha > 0.5:
        ghi_hop_chu(c, bx, by, bx + boxw, by + boxh, text, '#4a2f17', '#fffbf2', 'caption')
    for i, l in enumerate(lines):
        tw = widths[i]
        c.move_to((W - tw) / 2, by + 28 + size * 0.95 + i * lh)
        c.set_source_rgba(*rgb('#4a2f17', alpha)); c.show_text(l)
    c.restore()

def title_text(c, text, alpha, y, size, col='#5a3a1c', weight=cairo.FONT_WEIGHT_BOLD, glow=True):
    c.save()
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight)
    c.set_font_size(size)
    lines = wrap(c, text, 920)
    lh = size * 1.25
    for i, l in enumerate(lines):
        tw = c.text_extents(l)[4]
        x0, y0 = (W - tw) / 2, y + i * lh
        if alpha > 0.5:
            ghi_hop_chu(c, x0, y0 - size * 0.95, x0 + tw, y0 + size * 0.25, l, col, '#fffaeb' if glow else None, 'title_text')
        if glow:
            c.move_to(x0, y0); c.text_path(l)
            c.set_source_rgba(1, 0.98, 0.92, 0.9 * alpha); c.set_line_width(size * 0.22)
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        c.move_to(x0, y0)
        c.set_source_rgba(*rgb(col, alpha)); c.show_text(l)
    c.restore()

def dip(c, t, dur, fin=0.45, fout=0.45, col='#fbf3e2'):
    a = 0.0
    if t < fin:
        a = 1 - ease(t / fin)
    if t > dur - fout:
        a = max(a, ease((t - (dur - fout)) / fout))
    if a > 0:
        c.set_source_rgba(*rgb(col, a)); c.paint()

def cap_alpha(t, dur, start=0.35, end_pad=0.5):
    return ease((t - start) / 0.4) * (1 - ease((t - (dur - end_pad)) / 0.35))

# ---------------------------------------------------------------- common scenery
def coconut(c, x, y, h, lean, col='#3f6b3a', trunk='#6b4a2e', alpha_=1.0):
    c.save()
    tx, ty = x + lean, y - h
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y); c.curve_to(x + lean * 0.2, y - h * 0.5, x + lean * 0.7, y - h * 0.85, tx, ty)
    c.set_source_rgba(*rgb(trunk, alpha_)); c.set_line_width(h * 0.045); c.stroke()
    for k in range(9):
        a = -math.pi + 0.25 + k * (math.pi - 0.5) / 8
        L = h * (0.38 + 0.05 * math.sin(k * 3.1))
        ca = math.cos(a)
        ex, ey = tx + L * ca, ty + L * (0.18 + 0.35 * (1 - abs(math.sin(a))))
        mx, my = tx + L * 0.55 * ca, ty - L * (0.25 + 0.2 * abs(math.sin(a)))
        c.move_to(tx, ty); c.curve_to(mx, my, mx + L * 0.2 * ca, my, ex, ey)
        c.set_source_rgba(*rgb(col, alpha_)); c.set_line_width(h * 0.05); c.stroke()
        # leaflets
        for j in range(1, 6):
            f = j / 6
            px = (1-f)**3*tx + 3*(1-f)**2*f*mx + 3*(1-f)*f*f*(mx + L*0.2*ca) + f**3*ex
            py = (1-f)**3*ty + 3*(1-f)**2*f*my + 3*(1-f)*f*f*my + f**3*ey
            c.move_to(px, py); c.line_to(px + ca * L * 0.08, py + L * 0.16 * (1 - f * 0.4))
            c.set_line_width(h * 0.022); c.stroke()
    ellipse(c, tx, ty + h * 0.02, h * 0.045, h * 0.04); c.set_source_rgba(*rgb(trunk)); c.fill()
    c.restore()

def field_rows(c, y0, y1, seed, dark='#7a9a3c', light='#e3c25a', density=1.0, h0=18, h1=90):
    r = random.Random(seed)
    n = int(1400 * density)
    pts = []
    for i in range(n):
        f = r.random() ** 1.6
        y = lerp(y0, y1, f)
        x = r.uniform(-40, W + 40)
        pts.append((y, x, f))
    pts.sort()
    for y, x, f in pts:
        h = lerp(h0, h1, f) * r.uniform(0.7, 1.2)
        mix = r.random()
        col = [lerp(a, b, mix) for a, b in zip(rgb(dark)[:3], rgb(light)[:3])]
        sh = lerp(0.85, 1.0, f)
        c.set_source_rgba(col[0] * sh, col[1] * sh, col[2] * sh, 0.9)
        c.set_line_width(lerp(2, 7, f))
        c.move_to(x, y); c.curve_to(x + h * 0.1, y - h * 0.6, x + h * 0.3, y - h * 0.9, x + h * 0.38, y - h)
        c.stroke()

def rice_stalk(c, bx, by, top_x, top_y, sway, n_grains=14, scale=1.0, col_stem='#9aa83f', col_grain='#e9c45a'):
    tx, ty = top_x + sway, top_y
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(bx, by)
    c.curve_to(bx + sway * 0.1, lerp(by, ty, 0.5), tx - 20 * scale + sway * 0.6, ty + 90 * scale, tx, ty)
    c.set_source_rgba(*rgb(col_stem)); c.set_line_width(9 * scale); c.stroke()
    # leaf
    c.move_to(bx + 3, lerp(by, ty, 0.35))
    c.curve_to(bx - 70 * scale + sway * 0.3, lerp(by, ty, 0.55), bx - 120 * scale + sway * 0.5, lerp(by, ty, 0.6), bx - 160 * scale + sway * 0.7, lerp(by, ty, 0.5))
    c.curve_to(bx - 110 * scale + sway * 0.5, lerp(by, ty, 0.55), bx - 60 * scale, lerp(by, ty, 0.5), bx + 3, lerp(by, ty, 0.4))
    c.set_source_rgba(*rgb('#86a03a')); c.fill()
    # drooping panicle from top
    px, py = tx, ty
    pts = []
    for i in range(n_grains):
        f = i / (n_grains - 1)
        x = px + (60 + 40 * f) * f * scale + sway * 0.3 * f
        y = py + (-30 + 230 * f * f) * scale
        pts.append((x, y))
    c.move_to(px, py)
    for x, y in pts:
        c.line_to(x, y)
    c.set_source_rgba(*rgb('#a7a24a')); c.set_line_width(4 * scale); c.stroke()
    for i, (x, y) in enumerate(pts[1:]):
        for side in (-1, 1):
            small_grain(c, x + side * 11 * scale, y + 4 * scale, 11 * scale, side * 0.7 + 0.3, col=rgb(col_grain)[:3])
    return pts

def frame(fn, t, dur, bg='#fbf3e2'):
    """Render one frame of scene fn at local time t -> BGR uint8 with paper texture."""
    s, c = new_surface()
    c.set_source_rgba(*rgb(bg)); c.paint()
    r = fn(c, t, dur)
    if isinstance(r, np.ndarray):      # cảnh dựng bằng anh_sang.Canh trả thẳng ảnh BGR (ĐX08)
        return r
    a = surface_to_array(s)
    bgr = np.ascontiguousarray(a[:, :, :3])
    return cv2.multiply(bgr, TEX3, scale=1 / 255.0)
