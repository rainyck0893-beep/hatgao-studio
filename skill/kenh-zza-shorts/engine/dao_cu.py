"""ĐX07 – Thư viện đạo cụ và nhân vật phụ dùng chung (trích từ Tập 4 và cảnh mẫu ĐX08).
Mọi tập import từ đây thay vì viết lại:  from dao_cu import *
Nhân vật: giot (Giọt Mưa – lọn xoăn trên đỉnh), giot_nho, khach (khách chợ tí hon).
Hiệu ứng: vet_toc, hat_mua, hoi_nuoc, tia_set, chop. Đạo cụ: cum_may, bui_lua, song, sun_face."""
import math, random
import cairocffi as cairo
from core import *
from fx import *
import nen_chi_tiet as N

INKC = '#6e5238'


# ================================================================ nhân vật
def giot(c, x, y, s, rot=0.0, eyes=1.0, smile=0.6, mouth=None, brows=None, star=False, kieu_mat=None, look=0.0,
         arm_up=0.0, wave=0.0, squash=1.0, alpha=1.0, legs=True, curl=True, tint=0.0):
    """Giọt Mưa: thân giọt nước xanh trong (đỉnh nhọn, đáy tròn), đỉnh uốn thành LỌN XOĂN (dấu nhận diện),
    mắt to, má hồng, viền nâu. s ~ chiều cao thân/100. alpha < 1: đang bốc hơi. tint: 0 xanh trong → 1 xanh đậm."""
    c.save(); c.translate(x, y); c.rotate(rot)
    k = s / 100.0
    c.scale(k / math.sqrt(squash), k * squash)
    if alpha < 0.999:
        c.push_group()
    ink = rgb(INKC)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*ink); c.set_line_width(5)
    if legs:
        c.move_to(-12, 48); c.line_to(-15, 72); c.stroke(); c.move_to(12, 48); c.line_to(15, 72); c.stroke()
        ellipse(c, -18, 74, 8, 4.5); c.fill(); ellipse(c, 18, 74, 8, 4.5); c.fill()
    la = math.radians(lerp(35, -60, arm_up))
    c.move_to(-36, 16); c.line_to(-36 - 26 * math.cos(la), 16 + 26 * math.sin(la)); c.stroke()
    ellipse(c, -36 - 28 * math.cos(la), 16 + 28 * math.sin(la), 5, 5); c.fill()
    ra = math.radians(lerp(35, -60, 1 if wave else arm_up) + (15 * math.sin(wave) if wave else 0))
    c.move_to(36, 16); c.line_to(36 + 26 * math.cos(ra), 16 + 26 * math.sin(ra)); c.stroke()
    ellipse(c, 36 + 28 * math.cos(ra), 16 + 28 * math.sin(ra), 5, 5); c.fill()
    if curl:     # lọn xoăn trên đỉnh (vẽ trước thân để chân lọn nằm sau)
        c.move_to(0, -58); c.curve_to(2, -74, 20, -80, 22, -68); c.curve_to(23, -60, 12, -60, 13, -66)
        c.set_source_rgba(*ink); c.set_line_width(9); c.stroke_preserve()
        c.set_source_rgba(*rgb('#bfe6fb')); c.set_line_width(4.5); c.stroke()
    c.move_to(0, -62)
    c.curve_to(14, -38, 41, -14, 41, 14)
    c.arc(0, 14, 41, 0, math.pi)
    c.curve_to(-41, -14, -14, -38, 0, -62)
    c.close_path()
    a0 = (lerp(0.86, 0.55, tint), lerp(0.96, 0.8, tint), 1.0)
    a1 = (lerp(0.42, 0.2, tint), lerp(0.72, 0.5, tint), lerp(0.93, 0.85, tint))
    g = cairo.RadialGradient(-12, -4, 4, 0, 10, 62)
    g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(0.35, *a0, 1); g.add_color_stop_rgba(1, *a1, 1)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(*ink); c.set_line_width(3.2); c.stroke()
    ellipse(c, -21, -6, 5.5, 12); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
    ellipse(c, -15, -24, 3, 3.5); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
    c.move_to(-28, 30); c.curve_to(-20, 44, 0, 50, 14, 46); c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(3); c.stroke()
    face(c, eyes=eyes, smile=smile, look=look, mouth=mouth, brows=brows, star=star, kieu_mat=kieu_mat,
         ex=14, ey=10, cx=25, cy=24, my=26, cheek=0.6)
    if alpha < 0.999:
        c.pop_group_to_source(); c.paint_with_alpha(max(0.0, alpha))
    c.restore()


def giot_nho(c, x, y, s, t, i=0, alpha=1.0):
    """Giọt nước phụ (bạn của Giọt Mưa): nhỏ, không lọn xoăn, cười híp."""
    giot(c, x, y, s, rot=0.12 * math.sin(t * 6 + i), eyes=-1 if i % 2 else 1, smile=0.9, curl=False,
         arm_up=0.6 + 0.3 * math.sin(t * 9 + i), alpha=alpha, tint=0.35)


def khach(c, x, y, s, chi=1.0, mau='#5d8a6a', huong=-1, kieu=0):
    """Khách đi chợ tí hon (đầu tròn, mặt cười híp, áo màu), tay chỉ về phía huong (-1 trái, 1 phải).
    chi 0→1: hạ tay → chỉ. kieu: 0 đầu trần, 1 nón lá, 2 tóc búi, 3 mũ vải."""
    c.save(); c.translate(x, y); c.scale(s / 100, s / 100)
    rrect(c, -30, -10, 60, 70, 22); c.set_source_rgb(*rgb(mau)[:3]); c.fill_preserve()
    c.set_source_rgba(0.2, 0.15, 0.1, 0.8); c.set_line_width(3); c.stroke()
    ellipse(c, 0, -40, 28, 30); c.set_source_rgb(*rgb('#f0c9a0')[:3]); c.fill_preserve(); c.stroke()
    if kieu == 1:
        c.move_to(0, -98); c.line_to(-46, -56); c.curve_to(-20, -50, 20, -50, 46, -56); c.close_path()
        c.set_source_rgb(*rgb('#e8c77a')[:3]); c.fill_preserve(); c.set_source_rgba(0.45, 0.3, 0.1, 0.9); c.set_line_width(2.5); c.stroke()
    elif kieu == 2:
        ellipse(c, 0, -58, 26, 14); c.set_source_rgb(0.15, 0.1, 0.08); c.fill(); ellipse(c, 14, -70, 10, 9); c.fill()
    elif kieu == 3:
        ellipse(c, 0, -60, 34, 9); c.set_source_rgb(*rgb('#7a8f5a')[:3]); c.fill(); ellipse(c, 0, -66, 22, 12); c.fill()
    for ex in (-9, 9):
        c.move_to(ex - 5, -42); c.curve_to(ex - 2, -48, ex + 2, -48, ex + 5, -42)
        c.set_source_rgba(0.25, 0.15, 0.1, 1); c.set_line_width(3); c.stroke()
    c.move_to(-9, -30); c.curve_to(-5, -20, 5, -20, 9, -30); c.close_path(); c.set_source_rgb(0.55, 0.2, 0.2); c.fill()
    for ex in (-17, 17):
        ellipse(c, ex, -32, 5, 3); c.set_source_rgba(1, 0.5, 0.55, 0.6); c.fill()
    ang = math.radians(lerp(40, -25, chi)); ax = huong * math.cos(ang); ay = math.sin(ang)
    c.move_to(huong * 22, 0); c.line_to(huong * 22 + ax * 52, ay * 52)
    c.set_source_rgba(0.2, 0.15, 0.1, 0.9); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    ellipse(c, huong * 22 + ax * 56, ay * 56, 7, 7); c.set_source_rgb(*rgb('#f0c9a0')[:3]); c.fill()
    c.restore()


# ================================================================ hiệu ứng
def vet_toc(c, x, y, ang, n=6, length=200, spread=200, t=0.0, a=0.8):
    """Vệt tốc độ màu xanh nước (thấy rõ trên trời sáng / mặt sông). ang: hướng chuyển động (radian)."""
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    bx, by = -math.cos(ang), -math.sin(ang); nx, ny = -by, bx
    for i in range(n):
        off = (i - (n - 1) / 2) / max(1, n - 1) * spread
        ph = (t * 3 + i * 0.37) % 1
        L = length * (0.55 + 0.45 * math.sin(i * 1.7 + t * 9) ** 2)
        sx = x + nx * off + bx * (60 + ph * 30); sy = y + ny * off + by * (60 + ph * 30)
        c.move_to(sx, sy); c.line_to(sx + bx * L, sy + by * L)
        c.set_source_rgba(0.35, 0.6, 0.9, a * (1 - ph * 0.5)); c.set_line_width(9); c.stroke()
        c.move_to(sx, sy); c.line_to(sx + bx * L, sy + by * L)
        c.set_source_rgba(1, 1, 1, a * 0.8 * (1 - ph * 0.5)); c.set_line_width(3.5); c.stroke()
    c.restore()


def hat_mua(c, t, x0, x1, y0, y1, n=26, seed=3, toc=1400, a=0.6):
    """Hạt mưa rơi (vệt mảnh) trong khung chữ nhật – toạ độ cảnh."""
    r = random.Random(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        x = r.uniform(x0, x1); ph = r.random(); L = r.uniform(30, 60)
        y = y0 + ((ph * (y1 - y0) + t * toc) % (y1 - y0))
        c.move_to(x, y); c.line_to(x - 4, y - L)
        c.set_source_rgba(0.75, 0.88, 1.0, a); c.set_line_width(5); c.stroke()


def hoi_nuoc(c, x0, y0, t, a=0.5, n=3, spread=120):
    """Làn hơi nước uốn lượn bay lên."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        ph = (t * 0.6 + i / n) % 1
        x = x0 + (i - (n - 1) / 2) * spread; y = y0 - ph * 260
        c.move_to(x, y)
        for kk in range(1, 6):
            c.line_to(x + 22 * math.sin(kk * 0.9 + t * 3 + i), y - kk * 28)
        c.set_source_rgba(1, 1, 1, a * math.sin(ph * math.pi)); c.set_line_width(14); c.stroke()


def tia_set(c, x, y, L, a):
    c.save(); c.move_to(x, y)
    for p in [(x + 30, y + L * 0.25), (x - 10, y + L * 0.45), (x + 40, y + L * 0.7), (x + 5, y + L)]:
        c.line_to(*p)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(1, 0.92, 0.3, a); c.set_line_width(14); c.stroke_preserve()
    c.set_source_rgba(1, 1, 0.85, a); c.set_line_width(5); c.stroke(); c.restore()


def chop(c, t, at, a=1.0):
    """Lớp trắng chớp nhanh (chuyển cảnh/sét) – vẽ trong ve_chu."""
    x = t - at
    if 0 <= x < 0.3:
        c.set_source_rgba(1, 1, 1, a * (1 - x / 0.3)); c.paint()


# ================================================================ đạo cụ
def cum_may(c, x, y, w, rng, mau='#ffffff', bong='#c9d8ea', so=9):
    """Cụm mây tròn mềm, đáy phẳng (tô khối)."""
    h = w * 0.42
    N.khoi_tron(c, x, y, w * 0.5, h * 0.32, bong, vien=False, sang=0.2, toi=0.2)
    for i in range(so):
        f = (i + 0.5) / so
        px = x + (f - 0.5) * w * 0.85 + rng.uniform(-w * 0.04, w * 0.04)
        r_ = w * rng.uniform(0.13, 0.2) * (1 - 0.8 * abs(f - 0.5))
        py = y - r_ * 0.7 - rng.uniform(0, h * 0.25) * (1 - abs(f - 0.5) * 1.4)
        N.khoi_tron(c, px, py, r_ * 1.15, r_, mau, vien=False, sang=0.6, toi=0.22)


def bui_lua(c, x, y, h, rng, mau=('#6fa83f', '#7fb84a', '#5a9437')):
    """Bụi lúa non: nhiều lá cong mọc từ gốc (x, y), cao h."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(9):
        a = rng.uniform(-0.55, 0.55); L = h * rng.uniform(0.6, 1.0)
        ex, ey = x + math.sin(a) * L * 0.8, y - math.cos(a) * L
        c.move_to(x + rng.uniform(-3, 3), y)
        c.curve_to(x + math.sin(a) * L * 0.2, y - L * 0.5, ex - math.sin(a) * L * 0.1, ey + L * 0.15, ex, ey)
        col = rgb(rng.choice(mau)); c.set_source_rgba(col[0], col[1], col[2], 1); c.set_line_width(max(2.0, h * 0.06)); c.stroke()


def song(c, t, y0, amp, wl, toc, mau, mau2, bot=True, pha=0.0):
    """Dải sóng biển động (vẽ mỗi khung): mặt sóng sin 2 tần số từ y0 xuống đáy, bọt trắng trên ngọn.
    Trả về hàm yy(x) = độ cao mặt sóng tại x (để nhân vật nổi trên sóng)."""
    def yy(x):
        return y0 + amp * math.sin(2 * math.pi * x / wl + t * toc + pha) + amp * 0.35 * math.sin(2 * math.pi * x / (wl * 0.47) - t * toc * 1.3 + pha)
    c.move_to(-220, yy(-220))
    for x in range(-220, 1320, 20):
        c.line_to(x, yy(x))
    c.line_to(1320, H + 400); c.line_to(-220, H + 400); c.close_path()
    g = cairo.LinearGradient(0, y0 - amp, 0, y0 + 300)
    g.add_color_stop_rgba(0, *rgb(mau)); g.add_color_stop_rgba(1, *rgb(mau2))
    c.set_source(g); c.fill()
    if bot:
        c.move_to(-220, yy(-220))
        for x in range(-220, 1320, 20):
            c.line_to(x, yy(x))
        c.set_source_rgba(1, 1, 1, 0.85); c.set_line_width(7); c.stroke()
    return yy


def sun_face(c, x, y, r, t):
    """Ông Mặt Trời cười, tia nắng xoay (dùng làm vật xa: ve_xa=[(6, ham)])."""
    c.save(); c.translate(x, y)
    for i in range(12):
        a = i * math.pi / 6 + t * 0.6
        L = 1.5 + 0.12 * math.sin(t * 8 + i)
        c.move_to(math.cos(a) * r * 1.15, math.sin(a) * r * 1.15); c.line_to(math.cos(a) * r * L, math.sin(a) * r * L)
        c.set_source_rgba(1, 0.75, 0.2, 0.95); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    ellipse(c, 0, 0, r, r); c.set_source_rgba(*rgb('#ffc23d')); c.fill_preserve()
    c.set_source_rgba(*rgb('#d9861a')); c.set_line_width(5); c.stroke()
    c.scale(r / 50, r / 50)
    face(c, eyes=-1, smile=1.0, mouth='wide', ex=15, ey=-6, cx=26, cy=8, my=10, cheek=0.8)
    c.restore()
