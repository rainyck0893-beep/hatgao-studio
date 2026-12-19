"""Bộ hiệu ứng "sinh động – vui vẻ" dùng chung cho mọi tập.

Gồm: biểu cảm khuôn mặt, nhịp chuyển động (overshoot, nảy), máy quay (zoom đập, rung),
chữ bật kiểu truyện tranh, hoa giấy, vệt tốc độ, bụi khi tiếp đất, vệt bóng mờ, caption nảy.
"""
import math, random
import cairocffi as cairo
from core import rgb, ease, lerp, ellipse, rrect, star4, FONT, W, H, wrap
import core as _core

INK = (0.18, 0.13, 0.1, 1)

# ---------------------------------------------------------------- timing curves
def back(x, s=1.9):
    """easeOutBack: vọt quá rồi về – cảm giác 'bật'."""
    x = max(0.0, min(1.0, x)); x -= 1
    return x * x * ((s + 1) * x + s) + 1

def elastic(x):
    x = max(0.0, min(1.0, x))
    if x in (0.0, 1.0):
        return x
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * (2 * math.pi) / 3) + 1

def hop(t, period=0.5, height=1.0):
    """Nảy tưng tưng: 0..height, chạm đất mỗi period giây."""
    return abs(math.sin(math.pi * t / period)) * height

def squash_from_hop(t, period=0.5, amount=0.18):
    """Bẹp khi chạm đất, dài ra khi bay lên (squash & stretch)."""
    ph = (t / period) % 1.0
    if ph < 0.12 or ph > 0.88:
        return 1 - amount
    return 1 + amount * 0.6 * math.sin(math.pi * ph)

# ---------------------------------------------------------------- face
def face(c, eyes=1.0, smile=0.6, look=0.0, mouth=None, brows=None, star=False,
         ex=12, ey=-4, erx=6.2, ery=8.5, cx=22, cy=9, my=10, cheek=0.55, kieu_mat=None):
    """Vẽ mặt trong toạ độ cục bộ của nhân vật (đơn vị 100 = chiều cao thân).
    eyes: 1 mở, 0.1 ngủ, -1 cười híp, 0.45 lim dim (mí nửa).
    mouth: None (theo smile) | 'o' ngạc nhiên | 'wide' cười lớn | 'wavy' lo lắng | 'yawn' ngáp
           | 'hoang' hoảng hốt (há to, thấy răng trên + lưỡi) | 'cuoi_to' cười ha hả (há to + lưỡi).
    kieu_mat: None | 'tron' mắt trợn tròng trắng to, con ngươi nhỏ (hoảng).
    brows: None | 'up' | 'angry' | 'worried'.  star: mắt sao lấp lánh."""
    lx = look * 4
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-ex, ex):
        if kieu_mat == 'tron':
            ellipse(c, sx + lx * 0.3, ey - 1, erx * 1.75, ery * 1.35); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve()
            c.set_source_rgba(*INK); c.set_line_width(2.6); c.stroke()
            ellipse(c, sx + lx, ey, erx * 0.55, ery * 0.5); c.set_source_rgba(*INK); c.fill()
            ellipse(c, sx + lx - 1.2, ey - 1.5, erx * 0.18, ery * 0.15); c.set_source_rgba(1, 1, 1, 1); c.fill()
            continue
        if star:
            star4(c, sx + lx, ey, ery * 1.25, 1, col=(1, 0.78, 0.15))
            star4(c, sx + lx, ey, ery * 0.6, 1, col=(1, 0.95, 0.6))
        elif eyes >= 0.9 or (0.18 < eyes < 0.9 and eyes != 0.45):
            ellipse(c, sx + lx, ey, erx, ery * eyes); c.set_source_rgba(*INK); c.fill()
            if eyes >= 0.9:   # tròng nâu ấm + 2 đốm sáng (mắt long lanh)
                c.save(); ellipse(c, sx + lx, ey, erx, ery * eyes); c.clip()
                g = cairo.RadialGradient(sx + lx, ey + ery * 0.45, 0.5, sx + lx, ey + ery * 0.45, ery * 0.9)
                g.add_color_stop_rgba(0, 0.62, 0.38, 0.2, 1); g.add_color_stop_rgba(1, 0.62, 0.38, 0.2, 0)
                c.set_source(g); c.paint(); c.restore()
            ellipse(c, sx + lx - 2, ey - 3 * eyes, erx * 0.4, ery * 0.32 * eyes); c.set_source_rgba(1, 1, 1, 1); c.fill()
            ellipse(c, sx + lx + 2.2, ey + 3 * eyes, erx * 0.17, ery * 0.13 * eyes); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
        elif eyes == 0.45:
            # lim dim: nửa dưới con ngươi + mí mắt nặng trĩu
            c.save(); c.rectangle(sx - 10, ey, 20, 20); c.clip()
            ellipse(c, sx + lx, ey, erx, ery); c.set_source_rgba(*INK); c.fill(); c.restore()
            c.move_to(sx - erx - 1.5, ey); c.line_to(sx + erx + 1.5, ey)
            c.set_source_rgba(*INK); c.set_line_width(3); c.stroke()
        elif eyes >= 0:
            c.move_to(sx - 6, ey + 1); c.curve_to(sx - 2, ey + 4, sx + 2, ey + 4, sx + 6, ey + 1)
            c.set_source_rgba(*INK); c.set_line_width(3); c.stroke()
        else:
            c.move_to(sx - 6, ey + 2); c.curve_to(sx - 3, ey - 5, sx + 3, ey - 5, sx + 6, ey + 2)
            c.set_source_rgba(*INK); c.set_line_width(3); c.stroke()
        if brows:
            by = ey - ery - 5
            side = 1 if sx > 0 else -1
            c.set_line_width(3)
            if brows == 'up':
                c.move_to(sx - 6, by - 2); c.curve_to(sx - 2, by - 7, sx + 2, by - 7, sx + 6, by - 2)
            elif brows == 'angry':
                c.move_to(sx - 6 * side, by - 5); c.line_to(sx + 6 * side, by + 2)
            elif brows == 'worried':
                c.move_to(sx - 6 * side, by + 2); c.line_to(sx + 6 * side, by - 4)
            c.set_source_rgba(*INK); c.stroke()
    for sx in (-cx, cx):
        ellipse(c, sx, cy, 7, 4.5); c.set_source_rgba(1, 0.5, 0.58, cheek); c.fill()
    if mouth in ('hoang', 'cuoi_to'):
        rong, sau = (11, 22) if mouth == 'hoang' else (13, 19)
        if mouth == 'hoang':
            c.move_to(-rong, my + 2); c.curve_to(-rong, my - 4, rong, my - 4, rong, my + 2)
            c.curve_to(rong + 1, my + sau * 0.9, -rong - 1, my + sau * 0.9, -rong, my + 2)
        else:
            c.move_to(-rong, my - 1); c.curve_to(-rong + 1, my + sau, rong - 1, my + sau, rong, my - 1); c.close_path()
        c.set_source_rgba(0.5, 0.15, 0.17, 1); c.fill_preserve()
        c.save(); c.clip()
        ellipse(c, 0, my + sau * 0.72, rong * 0.75, sau * 0.32); c.set_source_rgba(1, 0.45, 0.5, 1); c.fill()
        if mouth == 'hoang':
            c.rectangle(-rong, my - 6, rong * 2, 6.5); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.restore()
        c.set_source_rgba(*INK); c.set_line_width(2.6)
        if mouth == 'hoang':
            c.move_to(-rong, my + 2); c.curve_to(-rong, my - 4, rong, my - 4, rong, my + 2)
            c.curve_to(rong + 1, my + sau * 0.9, -rong - 1, my + sau * 0.9, -rong, my + 2)
        else:
            c.move_to(-rong, my - 1); c.curve_to(-rong + 1, my + sau, rong - 1, my + sau, rong, my - 1); c.close_path()
        c.stroke()
    elif mouth == 'o':
        ellipse(c, 0, my + 5, 5, 6.5); c.set_source_rgba(0.5, 0.18, 0.18, 1); c.fill_preserve()
        c.set_source_rgba(*INK); c.set_line_width(2.5); c.stroke()
    elif mouth == 'yawn':
        ellipse(c, 0, my + 6, 7, 9); c.set_source_rgba(0.5, 0.18, 0.18, 1); c.fill_preserve()
        c.set_source_rgba(*INK); c.set_line_width(2.5); c.stroke()
    elif mouth == 'wide':
        c.move_to(-12, my - 1); c.curve_to(-10, my + 18, 10, my + 18, 12, my - 1); c.close_path()
        c.set_source_rgba(0.55, 0.2, 0.2, 1); c.fill_preserve()
        c.set_source_rgba(*INK); c.set_line_width(2.5); c.stroke()
        ellipse(c, 0, my + 10, 5, 3.2); c.set_source_rgba(1, 0.5, 0.55, 1); c.fill()
    elif mouth == 'wavy':
        c.move_to(-8, my + 4); c.curve_to(-5, my + 1, -3, my + 1, 0, my + 4); c.curve_to(3, my + 7, 5, my + 7, 8, my + 4)
        c.set_source_rgba(*INK); c.set_line_width(2.8); c.stroke()
    elif smile > 0.8:
        c.move_to(-8, my - 1); c.curve_to(-6, my + 11, 6, my + 11, 8, my - 1); c.close_path()
        c.set_source_rgba(0.55, 0.2, 0.2, 1); c.fill_preserve()
        c.set_source_rgba(*INK); c.set_line_width(2.5); c.stroke()
    else:
        d = 4 + 8 * smile
        c.move_to(-7, my); c.curve_to(-4, my + d, 4, my + d, 7, my)
        c.set_source_rgba(*INK); c.set_line_width(3); c.stroke()
    c.restore()

# ---------------------------------------------------------------- camera
class Cam:
    """with Cam(c, zoom, cx, cy, shake, t): ... – zoom quanh (cx,cy) và rung máy."""
    def __init__(self, c, zoom=1.0, cx=540, cy=960, shake=0.0, t=0.0):
        self.c, self.z, self.cx, self.cy, self.sh, self.t = c, zoom, cx, cy, shake, t
    def __enter__(self):
        c = self.c; c.save()
        dx = self.sh * (math.sin(self.t * 71) + 0.5 * math.sin(self.t * 133))
        dy = self.sh * (math.cos(self.t * 59) + 0.5 * math.sin(self.t * 97))
        c.translate(self.cx + dx, self.cy + dy); c.scale(self.z, self.z); c.translate(-self.cx, -self.cy)
        return c
    def __exit__(self, *a):
        self.c.restore()

def punch(t, at, amount=0.08, dur=0.35):
    """Zoom đập theo nhịp: trả về hệ số cộng thêm cho zoom."""
    x = (t - at) / dur
    if x < 0 or x > 1:
        return 0.0
    return amount * math.sin(math.pi * x) * (1 - x * 0.3)

def shake_at(t, at, amp=14, dur=0.4):
    x = (t - at) / dur
    if x < 0 or x > 1:
        return 0.0
    return amp * (1 - x)

# ---------------------------------------------------------------- comic pop text
def burst(c, x, y, r, col, spikes=14, a=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    for k in range(spikes * 2):
        ang = k * math.pi / spikes
        rr = r if k % 2 == 0 else r * 0.72
        px, py = rr * math.cos(ang), rr * 0.7 * math.sin(ang)
        (c.move_to if k == 0 else c.line_to)(px, py)
    c.close_path()
    c.set_source_rgba(col[0], col[1], col[2], a); c.fill_preserve()
    c.set_source_rgba(0.35, 0.18, 0.08, a); c.set_line_width(5); c.stroke()
    c.restore()

def pop_text(c, text, x, y, t, t0, hold=0.9, size=96, col='#ffffff', stroke='#c0392b', bg=None, rot=-0.08):
    """Chữ bật kiểu truyện tranh: phóng to vọt quá, lắc nhẹ, rồi thu nhỏ biến mất."""
    x_ = t - t0
    if x_ < 0 or x_ > hold + 0.25:
        return
    s = back(x_ / 0.28, 2.6)
    if x_ > hold:
        s *= 1 - ease((x_ - hold) / 0.25)
    if s <= 0.01:
        return
    c.save()
    c.translate(x, y); c.rotate(rot + 0.05 * math.sin(x_ * 18) * max(0, 1 - x_ * 2)); c.scale(s, s)
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    tw = c.text_extents(text)[4]
    if bg is not None:
        burst(c, 0, -size * 0.32, max(tw * 0.68, size * 0.9), rgb(bg)[:3])
    if 0.28 <= x_ <= hold:          # chỉ ghi lúc chữ đã đứng yên (bỏ pha phóng vọt)
        _core.ghi_hop_chu(c, -tw / 2 - size * 0.1, -size * 1.05, tw / 2 + size * 0.1, size * 0.35, text, col, stroke, 'pop_text')
    c.move_to(-tw / 2, 0); c.text_path(text)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*rgb(stroke)); c.set_line_width(size * 0.2); c.stroke_preserve()
    c.set_source_rgba(*rgb(col)); c.fill()
    c.restore()

def caption_pop(c, text, t, start, end, y=440, size=56):
    """Caption bật vào (nảy) và trượt ra – sinh động hơn caption mờ dần."""
    if t < start or t > end + 0.3:
        return
    s = back((t - start) / 0.35, 1.7)
    a = min(1.0, (t - start) / 0.12) * (1 - ease((t - end) / 0.3))
    if a <= 0:
        return
    c.save()
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    lines = []
    for part in text.split('\n'):
        lines += wrap(c, part, 840)
    lh = size * 1.32
    widths = [c.text_extents(l)[4] for l in lines]
    boxw = max(widths) + 90; boxh = lh * len(lines) + 56
    c.translate(540, y); c.scale(s, s); c.rotate(-0.015)
    rrect(c, -boxw / 2 + 8, -boxh / 2 + 12, boxw, boxh, 36); c.set_source_rgba(0.35, 0.15, 0.05, 0.25 * a); c.fill()
    rrect(c, -boxw / 2, -boxh / 2, boxw, boxh, 36); c.set_source_rgba(1, 0.99, 0.95, 0.94 * a); c.fill_preserve()
    if t - start >= 0.35 and a > 0.5:
        _core.ghi_hop_chu(c, -boxw / 2 - 3, -boxh / 2 - 3, boxw / 2 + 3, boxh / 2 + 3, text, '#4a2f17', '#fffcf2', 'caption_pop')
    c.set_source_rgba(*rgb('#e8913a', a)); c.set_line_width(6); c.stroke()
    for i, l in enumerate(lines):
        c.move_to(-widths[i] / 2, -boxh / 2 + 28 + size * 0.95 + i * lh)
        c.set_source_rgba(*rgb('#4a2f17', a)); c.show_text(l)
    c.restore()

# ---------------------------------------------------------------- particles
def confetti(c, t, t0, cx=540, cy=900, n=70, spread=700, seed=1, dur=2.6):
    x_ = t - t0
    if x_ < 0 or x_ > dur:
        return
    r = random.Random(seed)
    cols = ['#ff5a5f', '#ffb400', '#00a699', '#7b61ff', '#ff8ad8', '#3ec1f3', '#8bd346']
    for i in range(n):
        ang = r.uniform(-math.pi, 0); sp = r.uniform(0.4, 1.0) * spread
        vx, vy = math.cos(ang) * sp, math.sin(ang) * sp * 1.3
        px = cx + vx * x_ + 25 * math.sin(x_ * 6 + i)
        py = cy + vy * x_ + 520 * x_ * x_
        a = 1 - ease((x_ - dur + 0.6) / 0.6)
        c.save(); c.translate(px, py); c.rotate(x_ * r.uniform(-8, 8) + i)
        c.scale(1, abs(math.cos(x_ * r.uniform(4, 9) + i)) + 0.15)
        c.rectangle(-9, -5, 18, 10); col = rgb(r.choice(cols))
        c.set_source_rgba(col[0], col[1], col[2], a); c.fill(); c.restore()

def speed_lines(c, x, y, ang, n=6, length=160, spread=120, t=0.0, a=0.7):
    """Vệt tốc độ phía sau vật đang lao đi (ang: hướng chuyển động)."""
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    bx, by = -math.cos(ang), -math.sin(ang)
    nx, ny = -by, bx
    for i in range(n):
        off = (i - (n - 1) / 2) / max(1, n - 1) * spread
        ph = (t * 3 + i * 0.37) % 1
        L = length * (0.5 + 0.5 * math.sin(i * 1.7 + t * 9) ** 2)
        sx = x + nx * off + bx * (40 + ph * 30)
        sy = y + ny * off + by * (40 + ph * 30)
        c.move_to(sx, sy); c.line_to(sx + bx * L, sy + by * L)
        c.set_source_rgba(1, 1, 1, a * (1 - ph * 0.5)); c.set_line_width(7); c.stroke()
    c.restore()

def dust(c, x, y, t, t0, dur=0.6, n=7, size=34, r0=30, col=(1, 0.97, 0.9)):
    """Bụi phụt ra hai bên khi tiếp đất (r0: khoảng cách xuất phát từ tâm, col: màu bụi)."""
    x_ = t - t0
    if x_ < 0 or x_ > dur:
        return
    p = x_ / dur
    for i in range(n):
        side = -1 if i % 2 == 0 else 1
        k = (i // 2 + 1)
        px = x + side * (r0 + 70 * k * ease(p))
        py = y - 20 * k * math.sin(math.pi * p) * 0.6
        rr = size * (0.6 + 0.5 * p) * (1 - 0.15 * k)
        ellipse(c, px, py, rr, rr * 0.75)
        c.set_source_rgba(col[0], col[1], col[2], 0.8 * (1 - p)); c.fill()

def trail(c, draw_fn, positions, alpha=0.18):
    """Vệt bóng mờ: vẽ lại nhân vật ở các vị trí cũ, mờ dần (draw_fn(c, x, y, rot))."""
    for i, (x, y, rot) in enumerate(positions):
        c.push_group()
        draw_fn(c, x, y, rot)
        c.pop_group_to_source()
        c.paint_with_alpha(alpha * (i + 1) / len(positions))

def zzz(c, x, y, t, a=1.0):
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        c.save()
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(36 + 34 * ph)
        c.move_to(x + ph * 70, y - ph * 150)
        c.text_path('Z'); c.set_source_rgba(1, 1, 1, (1 - ph) * a); c.set_line_width(8); c.stroke_preserve()
        c.set_source_rgba(0.35, 0.3, 0.55, (1 - ph) * a); c.fill(); c.restore()

def sweat(c, x, y, r):
    c.save()
    c.move_to(x, y - r * 1.8); c.curve_to(x + r, y - r * 0.4, x + r, y + r, x, y + r)
    c.curve_to(x - r, y + r, x - r, y - r * 0.4, x, y - r * 1.8)
    c.set_source_rgba(0.55, 0.78, 0.95, 0.95); c.fill(); c.restore()


def mo_hoi(c, x, y, r, a=1.0):
    """Giọt mồ hôi xanh to có viền và đốm sáng (kiểu hoạt hình)."""
    c.save()
    c.move_to(x, y - r * 1.9); c.curve_to(x + r * 1.05, y - r * 0.4, x + r * 1.05, y + r, x, y + r)
    c.curve_to(x - r * 1.05, y + r, x - r * 1.05, y - r * 0.4, x, y - r * 1.9)
    g = cairo.LinearGradient(x - r, y - r, x + r, y + r)
    g.add_color_stop_rgba(0, 0.75, 0.9, 1, a); g.add_color_stop_rgba(1, 0.3, 0.6, 0.92, a)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(0.2, 0.42, 0.7, 0.9 * a); c.set_line_width(max(1.5, r * 0.12)); c.stroke()
    ellipse(c, x - r * 0.35, y - r * 0.1, r * 0.18, r * 0.35); c.set_source_rgba(1, 1, 1, 0.9 * a); c.fill()
    c.restore()


def vet_mo(c, cx, cy, r, a0, a1, n=3, mau=(0.42, 0.3, 0.2), a=0.55, day=4):
    """Vệt mờ chuyển động: các cung mảnh nối tiếp nhau phía sau tay/chân vung nhanh
    (quét từ góc a0 đến a1 quanh tâm khớp cx, cy, bán kính r)."""
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        rr = r * (0.75 + 0.25 * i / max(1, n - 1))
        c.new_sub_path(); c.arc(cx, cy, rr, min(a0, a1), max(a0, a1))
        c.set_source_rgba(*mau, a * (1 - i / (n + 1))); c.set_line_width(day * (1 - 0.25 * i)); c.stroke()
    c.restore()
