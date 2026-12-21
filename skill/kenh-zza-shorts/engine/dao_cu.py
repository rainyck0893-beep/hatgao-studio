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


# ================================================================ Tập 5 – Noel miền Tây (sân vườn, cây gòn, đồ Noel)
def _gon_canh(x, y, cao):
    """Hình học cành cây gòn (cố định, không ngẫu nhiên): [(gốc x, gốc y, ngọn x, ngọn y, dày)]. Cành mọc ngang theo tầng."""
    out = []
    for i, f in enumerate((0.42, 0.55, 0.66, 0.77, 0.87, 0.95)):
        L = 330 * (1 - f) + 70
        for sd in (-1, 1):
            yy = y - cao * f + (12 if sd > 0 else 0)
            out.append((x, yy, x + sd * L, yy - 26 - 8 * i, max(5, 15 - 2 * i)))
    return out


def gon_trai(x, y, cao):
    """Vị trí treo trái gòn (đầu cuống) trên các cành – dùng cho trai_gon trong ve_xa."""
    pts = []
    for k, (x0, y0, x1, y1, _) in enumerate(_gon_canh(x, y, cao)):
        for f in ((0.55, 0.9) if k % 3 else (0.75,)):
            pts.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f + 4))
    return pts


def cay_gon(c, x, y, cao, rng):
    """Cây gòn mùa khô: thân thẳng xám xanh có rễ bạnh, cành ngang theo tầng, lá thưa (trái vẽ riêng bằng trai_gon)."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - 75, y); c.curve_to(x - 40, y - 30, x - 30, y - 90, x - 28, y - 160)
    c.line_to(x - 11, y - cao); c.line_to(x + 11, y - cao); c.line_to(x + 28, y - 160)
    c.curve_to(x + 30, y - 90, x + 44, y - 30, x + 80, y); c.close_path()
    g = cairo.LinearGradient(x - 40, 0, x + 40, 0)
    g.add_color_stop_rgba(0, *rgb('#7c8a76')); g.add_color_stop_rgba(0.45, *rgb('#a9b5a0')); g.add_color_stop_rgba(1, *rgb('#6a7765'))
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.3, 0.3, 0.25, 0.8); c.set_line_width(2.5); c.stroke()
    for k in range(9):                                   # vân ngang trên thân
        yy = y - 120 - k * cao * 0.08; c.move_to(x - 14, yy); c.curve_to(x - 4, yy - 4, x + 4, yy - 4, x + 14, yy)
        c.set_source_rgba(0.35, 0.38, 0.32, 0.45); c.set_line_width(2); c.stroke()
    for x0, y0, x1, y1, d in _gon_canh(x, y, cao):
        c.move_to(x0, y0); c.curve_to(x0 + (x1 - x0) * 0.4, y0, x1 - (x1 - x0) * 0.2, y1 + 8, x1, y1)
        c.set_source_rgba(*rgb('#77846f')); c.set_line_width(d); c.stroke()
        for f in (0.45, 0.8):                            # cành con + vài chùm lá thưa
            px, py = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            c.move_to(px, py); c.line_to(px + (x1 - x0) * 0.12, py - 30 - rng.uniform(0, 20))
            c.set_source_rgba(*rgb('#77846f')); c.set_line_width(max(3, d * 0.5)); c.stroke()
            if rng.random() < 0.45:                       # chùm lá xoè 5 lá nhỏ
                lx, ly = px + (x1 - x0) * 0.12, py - 40
                for k in range(5):
                    c.save(); c.translate(lx, ly); c.rotate(-1.2 + k * 0.6); ellipse(c, 0, -14, 5, 14)
                    c.set_source_rgba(*rgb(rng.choice(['#6f9446', '#86a854']))); c.fill(); c.restore()


def bong(c, x, y, r, a=1.0):
    """Một cụm bông gòn: nhiều chấm tròn trắng, đáy hơi xám xanh, có hạt đen nhỏ."""
    for dx, dy, k in ((0, 0, 1.0), (-0.55, 0.15, 0.7), (0.55, 0.1, 0.72), (-0.2, -0.45, 0.66), (0.3, -0.4, 0.6), (0, 0.35, 0.7)):
        ellipse(c, x + dx * r, y + dy * r, r * k * 0.62, r * k * 0.58)
        g = cairo.RadialGradient(x + dx * r - r * 0.15, y + dy * r - r * 0.2, 1, x + dx * r, y + dy * r, r * k * 0.7)
        g.add_color_stop_rgba(0, 1, 1, 1, a); g.add_color_stop_rgba(1, 0.84, 0.88, 0.94, a)
        c.set_source(g); c.fill()
    ellipse(c, x + r * 0.08, y + r * 0.05, r * 0.08, r * 0.06); c.set_source_rgba(0.2, 0.15, 0.12, 0.8 * a); c.fill()


def bong_gon_bay(c, t, x0, x1, y0, y1, n=30, seed=5, toc=120, r=(14, 30), a=1.0, nguoc=False):
    """Bông gòn bay xuống chậm, lắc lư như tuyết. nguoc=True: bay ngược lên (hiệu ứng tua lại)."""
    rr = random.Random(seed); hh = y1 - y0
    for i in range(n):
        x = rr.uniform(x0, x1); ph = rr.random(); v = toc * rr.uniform(0.7, 1.3); s = rr.uniform(*r)
        y = y0 + ((ph * hh + (-1 if nguoc else 1) * t * v) % hh)
        bong(c, x + 40 * math.sin(t * rr.uniform(1.2, 2.2) + i), y, s, a)


def trai_gon(c, x, y, s, nut=0.0, lac=0.0):
    """Trái gòn treo từ (x, y): vỏ nâu xanh thuôn dài. nut 0→1: vỏ tách đôi, bông trắng bung ra."""
    c.save(); c.translate(x, y); c.rotate(lac)
    c.move_to(0, -6); c.line_to(0, s * 0.12); c.set_source_rgba(*rgb('#5f5a3a')); c.set_line_width(4); c.stroke()
    cy = s * 0.12 + s * 0.5
    if nut > 0:
        bong(c, 0, cy, s * 0.42 * min(1, nut * 1.3))
    for sd in ((0,) if nut <= 0 else (-1, 1)):
        c.save(); c.translate(0, s * 0.12); c.rotate(sd * 0.55 * nut)
        ellipse(c, sd * s * 0.06 * nut, s * 0.5, s * (0.17 if nut <= 0 else 0.1), s * 0.5)
        g = cairo.LinearGradient(-s * 0.17, 0, s * 0.17, 0)
        g.add_color_stop_rgba(0, *rgb('#6d6a34')); g.add_color_stop_rgba(0.4, *rgb('#a39553')); g.add_color_stop_rgba(1, *rgb('#5c4f2c'))
        c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.3, 0.22, 0.12, 0.9); c.set_line_width(2.4); c.stroke()
        c.restore()
    c.restore()


def thiep_noel(c, x, y, s, rot=0.0, t=0.0):
    """Thiệp Noel cảnh tuyết: trời đêm, đồi tuyết, người tuyết, cây thông phủ tuyết, tuyết rơi. s = bề rộng."""
    w, h = s, s * 0.72
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -w / 2 + 6, -h / 2 + 8, w, h, 12); c.set_source_rgba(0.2, 0.1, 0.05, 0.3); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, 12); c.set_source_rgba(*rgb('#c8343a')); c.fill()
    m = w * 0.06; c.save(); rrect(c, -w / 2 + m, -h / 2 + m, w - 2 * m, h - 2 * m, 8); c.clip()
    c.set_source_rgba(*rgb('#24406e')); c.paint()
    c.move_to(-w / 2, h * 0.12); c.curve_to(-w * 0.2, -h * 0.05, w * 0.15, h * 0.2, w / 2, h * 0.02); c.line_to(w / 2, h); c.line_to(-w / 2, h)
    c.close_path(); c.set_source_rgba(0.96, 0.98, 1, 1); c.fill()
    tx, ty = w * 0.22, h * 0.15                          # cây thông phủ tuyết
    for k in range(3):
        yy = ty - k * h * 0.13; ww = w * (0.16 - k * 0.04)
        c.move_to(tx, yy - h * 0.17); c.line_to(tx - ww, yy); c.line_to(tx + ww, yy); c.close_path()
        c.set_source_rgba(*rgb('#2f7a4a')); c.fill()
        c.move_to(tx - ww * 0.5, yy - h * 0.085); c.line_to(tx + ww * 0.5, yy - h * 0.085); c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(w * 0.02); c.stroke()
    sx, sy = -w * 0.18, h * 0.12                         # người tuyết
    for rr_, yy in ((w * 0.09, sy), (w * 0.065, sy - w * 0.13)):
        ellipse(c, sx, yy, rr_, rr_); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(0.6, 0.7, 0.85, 1); c.set_line_width(2); c.stroke()
    c.move_to(sx, sy - w * 0.13); c.line_to(sx + w * 0.07, sy - w * 0.12); c.line_to(sx, sy - w * 0.115); c.close_path(); c.set_source_rgba(1, 0.55, 0.15, 1); c.fill()
    for ex in (-1, 1):
        ellipse(c, sx + ex * w * 0.022, sy - w * 0.15, 2.5, 2.5); c.set_source_rgba(0.1, 0.1, 0.1, 1); c.fill()
    rr = random.Random(3)
    for i in range(22):
        px = rr.uniform(-w / 2, w / 2); py = -h / 2 + ((rr.random() * h + t * 40) % h)
        ellipse(c, px, py, 3, 3); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
    c.restore(); c.restore()


def ly_da_bao(c, x, y, s, nghieng=0.0):
    """Ly đá bào siro dâu: ly thuỷ tinh, núi đá bào trắng xanh, siro đỏ chảy. (x, y) = đáy ly, s = chiều cao ly."""
    c.save(); c.translate(x, y); c.rotate(nghieng)
    c.move_to(-s * 0.28, -s); c.line_to(s * 0.28, -s); c.line_to(s * 0.2, 0); c.line_to(-s * 0.2, 0); c.close_path()
    c.set_source_rgba(0.85, 0.95, 1, 0.55); c.fill_preserve(); c.set_source_rgba(0.35, 0.5, 0.6, 0.9); c.set_line_width(3); c.stroke()
    c.move_to(-s * 0.32, -s * 0.98); c.curve_to(-s * 0.3, -s * 1.45, s * 0.3, -s * 1.45, s * 0.32, -s * 0.98); c.close_path()
    c.set_source_rgba(0.97, 0.99, 1, 1); c.fill_preserve(); c.set_source_rgba(0.6, 0.72, 0.85, 1); c.set_line_width(2.5); c.stroke()
    for dx in (-0.12, 0.05, 0.18):
        c.move_to(s * dx, -s * 1.3); c.curve_to(s * dx + 6, -s * 1.15, s * dx - 4, -s * 1.05, s * dx + 2, -s * 0.9)
        c.set_source_rgba(0.88, 0.15, 0.25, 0.9); c.set_line_width(s * 0.06); c.stroke()
    c.restore()


def day_den(c, x0, x1, y, t, vong=40, so=12, nhay=True):
    """Dây đèn Noel võng giữa 2 điểm, bóng màu nhấp nháy lệch nhịp."""
    c.move_to(x0, y); c.curve_to(x0 + (x1 - x0) * 0.3, y + vong * 1.3, x0 + (x1 - x0) * 0.7, y + vong * 1.3, x1, y)
    c.set_source_rgba(0.2, 0.25, 0.18, 0.9); c.set_line_width(3); c.stroke()
    mau = ('#ff4d4d', '#ffd23f', '#3ddc84', '#4dabff')
    for i in range(so):
        f = (i + 0.5) / so; px = x0 + (x1 - x0) * f; py = y + vong * 4 * f * (1 - f) + 10
        sang = 0.55 + 0.45 * math.sin(t * 6 + i * 1.7) if nhay else 1.0
        col = rgb(mau[i % 4])
        ellipse(c, px, py, 16 * sang, 16 * sang); c.set_source_rgba(col[0], col[1], col[2], 0.25 * sang); c.fill()
        ellipse(c, px, py, 6, 8); c.set_source_rgba(col[0], col[1], col[2], 0.6 + 0.4 * sang); c.fill()


def den_ong_sao(c, x, y, r, mau='#e8423a'):
    """Đèn ông sao 5 cánh treo hiên (trang trí Noel miền Tây), có tua giấy."""
    c.move_to(x, y - r * 1.4); c.line_to(x, y - r); c.set_source_rgba(0.3, 0.25, 0.2, 1); c.set_line_width(2); c.stroke()
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        (c.move_to if k == 0 else c.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path(); c.set_source_rgba(*rgb(mau)); c.fill_preserve(); c.set_source_rgba(*rgb('#ffd23f')); c.set_line_width(r * 0.1); c.stroke()
    for dx in (-0.4, 0, 0.4):
        c.move_to(x + dx * r, y + r * 0.5); c.line_to(x + dx * r * 1.2, y + r * 1.5); c.set_source_rgba(*rgb('#ffd23f')); c.set_line_width(3); c.stroke()


def nha_la(c, x, y, w, h, rng):
    """Nhà lá miền Tây: vách ván, mái lá dừa nước dày, cửa, cửa sổ, đèn ông sao treo hiên. (x, y) = góc trái dưới."""
    c.rectangle(x, y - h * 0.55, w, h * 0.55)
    g = cairo.LinearGradient(0, y - h * 0.55, 0, y); g.add_color_stop_rgba(0, *rgb('#b98f5f')); g.add_color_stop_rgba(1, *rgb('#94693f'))
    c.set_source(g); c.fill()
    for k in range(int(w / 22)):
        c.move_to(x + k * 22, y - h * 0.55); c.line_to(x + k * 22, y); c.set_source_rgba(0.35, 0.22, 0.12, 0.35); c.set_line_width(2); c.stroke()
    rrect(c, x + w * 0.38, y - h * 0.42, w * 0.22, h * 0.42, 4); c.set_source_rgba(*rgb('#4a2f1c')); c.fill()
    c.rectangle(x + w * 0.1, y - h * 0.4, w * 0.18, h * 0.16); c.set_source_rgba(*rgb('#3a2616')); c.fill()
    c.rectangle(x + w * 0.72, y - h * 0.4, w * 0.18, h * 0.16); c.fill()
    c.move_to(x - w * 0.12, y - h * 0.5); c.line_to(x + w * 0.5, y - h); c.line_to(x + w * 1.12, y - h * 0.5); c.close_path()
    g = cairo.LinearGradient(0, y - h, 0, y - h * 0.5); g.add_color_stop_rgba(0, *rgb('#c9a45f')); g.add_color_stop_rgba(1, *rgb('#9c7a3f'))
    c.set_source(g); c.fill()
    for k in range(70):                                  # sợi lá trên mái
        f = rng.random(); px = x - w * 0.1 + f * w * 1.2; py0 = y - h * 0.5 - (1 - abs(f - 0.5) * 2) * h * 0.5 * rng.uniform(0.2, 0.95)
        c.move_to(px, py0); c.line_to(px + rng.uniform(-6, 6), py0 + rng.uniform(25, 55))
        c.set_source_rgba(0.45, 0.32, 0.14, 0.45); c.set_line_width(2); c.stroke()
    c.move_to(x - w * 0.12, y - h * 0.5); c.line_to(x + w * 1.12, y - h * 0.5); c.set_source_rgba(0.4, 0.28, 0.12, 0.9); c.set_line_width(5); c.stroke()
    den_ong_sao(c, x + w * 0.49, y - h * 0.5 + 70, 36)


def hang_rao_tre(c, x0, x1, y, rng, cao=120):
    """Hàng rào tre: cọc đứng + 2 thanh ngang."""
    for yy in (y - cao * 0.75, y - cao * 0.35):
        c.move_to(x0, yy); c.line_to(x1, yy); c.set_source_rgba(*rgb('#a88d4f')); c.set_line_width(9); c.stroke()
    x = x0
    while x < x1:
        hh = cao * rng.uniform(0.9, 1.1)
        c.move_to(x, y); c.line_to(x, y - hh); c.set_source_rgba(*rgb('#b89b58')); c.set_line_width(12); c.stroke()
        c.move_to(x, y - hh * 0.5); c.line_to(x, y - hh * 0.52); c.set_source_rgba(0.4, 0.3, 0.15, 0.8); c.set_line_width(12); c.stroke()
        x += rng.uniform(38, 52)


# ================================================================ Tập 6 (Duet 20/12): Chú Trâu + vũng bùn
def trau(c, x, y, s, t=0.0, nam=0.0, lan=0.0, bieu_cam='ngai', chop=0.0, quay=0.0, nhai=True, bun=0.0):
    """Chú Trâu (nhìn nghiêng, mặt quay về bên trái). (x, y) = điểm đất dưới giữa bụng, s = nửa dài thân (px).
    Nhận diện: thân xám đá tròn trịa, sừng lưỡi liềm cong ra sau, sợi dây mũi đỏ nâu + chuông tre nhỏ ở cổ.
    nam: 0 đứng → 1 nằm (gập chân, hạ thân); lan: nghiêng lăn (radian); quay: cúi đầu xuống (0..1); bun: lớp bùn trên thân."""
    from nang_cap import mat2, _el
    k = s / 100.0; ha = 62 * nam
    c.save(); c.translate(x, y); c.scale(k, k)
    da = '#5f6670'; bung = '#8a919a'; vien = (0.25, 0.22, 0.22)
    for lx in (-62, -34, 42, 70):
        dai = 72 * (1 - 0.85 * nam)
        rrect(c, lx - 13, -72 + ha * 0.15, 26, dai + 4, 10); c.set_source_rgba(*rgb('#555b64')); c.fill_preserve()
        c.set_source_rgba(*vien, 1); c.set_line_width(3); c.stroke()
        if nam < 0.6:
            rrect(c, lx - 14, -12 + ha * 0.1, 28, 14, 5); c.set_source_rgba(*rgb('#3a3d42')); c.fill()
    c.translate(0, ha); c.rotate(lan)
    a = 0.35 * math.sin(t * 3.1)
    c.move_to(96, -128); c.curve_to(130, -110 + 20 * a, 126 + 30 * a, -70, 118 + 40 * a, -52)
    c.set_source_rgba(*rgb('#4a5058')); c.set_line_width(7); c.stroke()
    _el(c, 118 + 40 * a, -48, 9, 14); c.set_source_rgba(*rgb('#33363b')); c.fill()
    _el(c, 0, -112, 102, 64)
    g = cairo.LinearGradient(0, -176, 0, -48)
    g.add_color_stop_rgba(0, *rgb('#727a85')); g.add_color_stop_rgba(0.55, *rgb(da)); g.add_color_stop_rgba(1, *rgb(bung))
    c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    _el(c, -20, -150, 50, 14); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    if bun > 0:
        rr = random.Random(4)
        c.rectangle(-120, -100, 240, 60); c.set_source_rgba(0.42, 0.29, 0.17, 0.85 * bun); c.fill()
        for i in range(10):
            _el(c, rr.uniform(-90, 90), rr.uniform(-160, -90), rr.uniform(8, 18), rr.uniform(6, 12))
            c.set_source_rgba(0.42, 0.29, 0.17, 0.8 * bun); c.fill()
    c.restore(); c.set_source_rgba(*vien, 1); c.set_line_width(3.5); c.stroke()
    c.save(); c.translate(-92, -128); c.rotate(-0.55 * quay); c.translate(-30, 0)
    for sd in (-1, 1):   # sừng lưỡi liềm
        c.save(); c.translate(sd * 18, -34)
        c.move_to(0, 0); c.curve_to(sd * 30, -6, sd * 52, -26, sd * 44, -58)
        c.curve_to(sd * 40, -36, sd * 22, -18, sd * 2, -14); c.close_path()
        c.set_source_rgba(*rgb('#efe3c6')); c.fill_preserve(); c.set_source_rgba(*vien, 1); c.set_line_width(3); c.stroke()
        c.restore()
    for sd in (-1, 1):   # tai
        _el(c, sd * 44, -18, 17, 9); c.set_source_rgba(*rgb('#5b616b')); c.fill_preserve()
        c.set_source_rgba(*vien, 1); c.set_line_width(2.5); c.stroke()
        _el(c, sd * 44, -18, 9, 4); c.set_source_rgba(*rgb('#d99a9a')); c.fill()
    _el(c, 0, 0, 44, 46); c.set_source_rgba(*rgb('#666d77')); c.fill_preserve()
    c.set_source_rgba(*vien, 1); c.set_line_width(3.5); c.stroke()
    n = 3 * math.sin(t * 9) if nhai else 0
    _el(c, -2, 34 + n * 0.3, 34, 22 + n * 0.2); c.set_source_rgba(*rgb('#b9a7a3')); c.fill_preserve()
    c.set_source_rgba(*vien, 1); c.set_line_width(3); c.stroke()
    for sd in (-1, 1):
        _el(c, sd * 12, 32, 4.5, 6); c.set_source_rgba(0.3, 0.2, 0.2, 1); c.fill()
    c.arc(0, 40, 9, 0.2, math.pi - 0.2); c.set_source_rgba(*rgb('#9c3b2a')); c.set_line_width(3.5); c.stroke()   # dây mũi
    c.save(); c.translate(0, -4); c.scale(1.45, 1.45); mat2(c, bieu_cam, (-0.4, 0.3 * quay), chop, ex=15, ey=-4, my=60, t=t); c.restore()
    if bun > 0:
        _el(c, 18, -30, 14, 8); c.set_source_rgba(0.42, 0.29, 0.17, 0.85 * bun); c.fill()
    c.restore()
    c.move_to(-78, -84); c.curve_to(-70, -62, -54, -62, -46, -84); c.set_source_rgba(*rgb('#9c3b2a')); c.set_line_width(4); c.stroke()
    rrect(c, -70, -70, 16, 22, 4); c.set_source_rgba(*rgb('#d8b26a')); c.fill_preserve()
    c.set_source_rgba(*vien, 1); c.set_line_width(2); c.stroke()
    c.restore()


def vung_bun(c, x, y, rx, ry, t=0.0, truoc=False):
    """Vũng bùn ruộng. truoc=False: mặt bùn (vẽ trước nhân vật); True: mép bùn che phần dưới (vẽ sau nhân vật)."""
    c.save()
    if truoc:
        c.rectangle(x - rx - 20, y + 4, 2 * rx + 40, ry + 40); c.clip()
    ellipse(c, x, y + ry * 0.4, rx, ry)
    g = cairo.LinearGradient(0, y - ry, 0, y + ry)
    g.add_color_stop_rgba(0, *rgb('#8a6440')); g.add_color_stop_rgba(1, *rgb('#5e4026'))
    c.set_source(g); c.fill()
    for i in range(4):
        ph = (t * 0.6 + i * 0.25) % 1
        c.save(); c.translate(x - rx * 0.5 + i * rx * 0.33, y + ry * (0.1 + 0.3 * (i % 2))); c.scale(1, 0.2)
        c.arc(0, 0, 20 + 40 * ph, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(1, 0.95, 0.85, 0.25 * (1 - ph)); c.set_line_width(2.5); c.stroke()
    c.restore()


# ================================================================ vườn xoài (Hạt Gạo hái xoài, 21/12)
CAY_XOAI_TRAI = ((190, 185), (-60, 205))   # vị trí trái xoài treo so với tâm tán (dx, dy)


def tam_tan_xoai(x, y, cao=700):
    """Tâm tán cây xoài (điểm xoay khi cây rung) cho cây gốc (x, y)."""
    return x, y - cao


def vi_tri_trai_xoai(x, y, i, lac=0.0, cao=700):
    """Toạ độ khung cảnh của trái xoài thứ i đang treo (dùng làm điểm bắt đầu rơi)."""
    tx, ty = x, y - cao * 0.62
    dx, dy = CAY_XOAI_TRAI[i]
    dx, dy = dx, dy - cao * 0.38
    return (tx + dx * math.cos(lac) - dy * math.sin(lac), ty + dx * math.sin(lac) + dy * math.cos(lac) + 46)


def trai_xoai(c, x, y, s=1.0, rot=0.0, can=0.0):
    """Trái xoài cát chín vàng (x, y) = tâm trái, s = tỉ lệ (1 = dài 92 px). can 0..1: vết cắn ở má phải."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.move_to(0, -48); c.curve_to(34, -46, 44, -6, 30, 26); c.curve_to(20, 48, -14, 50, -26, 30)
    c.curve_to(-40, 6, -34, -44, 0, -48); c.close_path()
    g = cairo.RadialGradient(-12, -16, 4, 0, 0, 56)
    g.add_color_stop_rgba(0, 1, 0.93, 0.45, 1); g.add_color_stop_rgba(0.6, 0.98, 0.74, 0.16, 1); g.add_color_stop_rgba(1, 0.86, 0.5, 0.1, 1)
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    _el2 = lambda a, b, rx, ry: (c.save(), c.translate(a, b), c.scale(rx, ry), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore())
    _el2(22, -30, 16, 12); c.set_source_rgba(0.55, 0.72, 0.2, 0.55); c.fill()       # vai xoài còn ửng xanh
    _el2(-12, -22, 7, 12); c.set_source_rgba(1, 1, 1, 0.55); c.fill()
    if can > 0:
        for k in range(3):
            _el2(30, -4 + k * 17, 15 * can, 11 * can); c.set_source_rgba(1, 0.88, 0.35, 1); c.fill()
    c.restore()
    c.set_source_rgba(0.45, 0.25, 0.05, 1); c.set_line_width(3); c.stroke()
    c.move_to(0, -48); c.line_to(4, -64); c.set_source_rgba(0.35, 0.25, 0.12, 1); c.set_line_width(5); c.stroke()
    c.restore()


def cay_xoai(c, x, y, t=0.0, lac=0.0, con=(1, 1), cao=700, seed=31):
    """Cây xoài sân vườn, gốc (x, y). lac: góc rung của tán (radian, xoay quanh chạc cây); con: trái xoài nào còn treo
    (theo CAY_XOAI_TRAI). Tán xanh đậm nhiều chùm lá, có trái xoài vàng treo lủng lẳng."""
    rng = random.Random(seed)
    # thân + rễ
    c.move_to(x - 46, y + 6); c.curve_to(x - 30, y - 120, x - 40, y - cao * 0.45, x - 22, y - cao * 0.62)
    c.line_to(x + 24, y - cao * 0.62); c.curve_to(x + 34, y - cao * 0.45, x + 26, y - 120, x + 50, y + 6); c.close_path()
    g = cairo.LinearGradient(x - 46, 0, x + 50, 0)
    g.add_color_stop_rgba(0, 0.52, 0.38, 0.26, 1); g.add_color_stop_rgba(0.5, 0.42, 0.3, 0.2, 1); g.add_color_stop_rgba(1, 0.3, 0.21, 0.14, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.22, 0.15, 0.1, 1); c.set_line_width(3.5); c.stroke()
    for k in range(7):          # vân vỏ cây
        yy = y - 40 - k * cao * 0.08
        c.move_to(x - 20 + rng.uniform(-8, 8), yy); c.curve_to(x - 6, yy - 18, x + 4, yy - 6, x + 14 + rng.uniform(-6, 6), yy - 26)
        c.set_source_rgba(0.25, 0.17, 0.11, 0.55); c.set_line_width(3); c.stroke()
    px, py = x, y - cao * 0.62
    c.save(); c.translate(px, py); c.rotate(lac)
    for sd in (-1, 1):          # cành chính
        c.move_to(sd * 8, 0); c.curve_to(sd * 60, -60, sd * 140, -120, sd * 230, -190)
        c.set_source_rgba(0.36, 0.25, 0.16, 1); c.set_line_width(26); c.set_line_cap(1); c.stroke()
    c.move_to(0, 0); c.curve_to(-6, -90, 10, -170, 0, -260); c.set_line_width(22); c.stroke()
    # tán lá: chùm tối phía sau → chùm sáng phía trước
    tan = [(rng.uniform(-330, 330), rng.uniform(-430, -120), rng.uniform(70, 120)) for _ in range(34)]
    for lop, (m0, m1) in enumerate((((0.13, 0.3, 0.12), (0.18, 0.36, 0.15)), ((0.2, 0.42, 0.16), (0.28, 0.52, 0.2)),
                                    ((0.3, 0.55, 0.2), (0.42, 0.66, 0.26)))):
        for i, (dx, dy, r) in enumerate(tan):
            if i % 3 != lop:
                continue
            rr = r * (1.15 - 0.15 * lop)
            sw = 4 * math.sin(t * 1.3 + i)
            c.save(); c.translate(dx + sw, dy - 30 * lop); c.scale(1, 0.78)
            c.arc(0, 0, rr, 0, 2 * math.pi); c.restore()
            g = cairo.RadialGradient(dx - rr * 0.3, dy - 30 * lop - rr * 0.4, 4, dx, dy - 30 * lop, rr)
            g.add_color_stop_rgba(0, *m1, 1); g.add_color_stop_rgba(1, *m0, 1)
            c.set_source(g); c.fill()
            for q in range(5):      # lá xoài dài nhọn ở mép chùm
                a = rng.uniform(0, 2 * math.pi); lx, ly = dx + sw + rr * 0.85 * math.cos(a), dy - 30 * lop + rr * 0.66 * math.sin(a)
                c.save(); c.translate(lx, ly); c.rotate(a + 0.3)
                c.move_to(-22, 0); c.curve_to(-6, -9, 10, -8, 24, 0); c.curve_to(10, 8, -6, 9, -22, 0)
                c.set_source_rgba(*m1, 1); c.fill(); c.restore()
    for i, (dx, dy) in enumerate(CAY_XOAI_TRAI):     # trái treo
        if i < len(con) and con[i]:
            dy = dy - cao * 0.38
            c.move_to(dx, dy - 60); c.line_to(dx + 3, dy + 4); c.set_source_rgba(0.3, 0.32, 0.12, 1); c.set_line_width(4); c.stroke()
            trai_xoai(c, dx + 2, dy + 46, 1.0, 0.25 * math.sin(t * 2.2 + i) + 0.6 * lac)
    c.restore()


def la_roi(c, t, t0, x0, x1, y0, n=14, seed=8, dur=2.2):
    """Lá xoài rơi lả tả sau khi cây bị rung tại t0, vùng ngang x0..x1, bắt đầu ở độ cao y0."""
    if t < t0 or t > t0 + dur:
        return
    rng = random.Random(seed); p = t - t0
    for i in range(n):
        x = rng.uniform(x0, x1); d = rng.uniform(0, 0.4); q = p - d
        if q < 0:
            continue
        yy = y0 + rng.uniform(-80, 60) + 260 * q + 40 * q * q; xx = x + 40 * math.sin(q * 5 + i)
        a = max(0.0, 1 - q / (dur - d))
        c.save(); c.translate(xx, yy); c.rotate(q * 4 + i)
        c.move_to(-20, 0); c.curve_to(-6, -8, 8, -8, 20, 0); c.curve_to(8, 8, -6, 8, -20, 0)
        c.set_source_rgba(0.3, 0.55, 0.2, a); c.fill(); c.restore()


def ro_tre(c, x, y, w=150, rot=0.0):
    """Rổ tre úp ngược (đứng lên được), (x, y) = tâm mép dưới, cao 0,46·w."""
    h = 0.46 * w
    c.save(); c.translate(x, y); c.rotate(rot)
    c.move_to(-w / 2, 0); c.line_to(-w * 0.38, -h); c.line_to(w * 0.38, -h); c.line_to(w / 2, 0); c.close_path()
    g = cairo.LinearGradient(0, -h, 0, 0)
    g.add_color_stop_rgba(0, 0.86, 0.7, 0.42, 1); g.add_color_stop_rgba(1, 0.68, 0.5, 0.26, 1)
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    c.set_source_rgba(0.45, 0.3, 0.14, 0.55); c.set_line_width(2)
    for i in range(-8, 9):
        c.move_to(i * w / 15, 0); c.line_to(i * w / 15 * 0.76, -h); c.stroke()
    for j in range(1, 5):
        c.move_to(-w, -h * j / 5); c.line_to(w, -h * j / 5); c.stroke()
    c.restore()
    c.set_source_rgba(0.35, 0.22, 0.1, 1); c.set_line_width(3); c.stroke()
    c.rectangle(-w / 2 - 4, -8, w + 8, 10); c.set_source_rgba(0.55, 0.38, 0.18, 1); c.fill()
    c.restore()


def vong(c, x0, x1, y, vong_y=130, phia='sau', lac=0.0):
    """Võng dù sọc treo giữa 2 cọc tre (x0, x1) ở độ cao y, võng chùng xuống vong_y. phia='sau': cọc + nửa sau võng
    (vẽ trước nhân vật); 'truoc': mép trước võng (vẽ sau nhân vật, che nửa dưới người nằm)."""
    xm = (x0 + x1) / 2 + 20 * lac
    if phia == 'sau':
        for xx in (x0, x1):
            c.rectangle(xx - 12, y - 40, 24, 1560 - y + 40); c.set_source_rgba(0.6, 0.52, 0.3, 1); c.fill()
            for yy in range(int(y), 1550, 70):
                c.rectangle(xx - 14, yy, 28, 5); c.set_source_rgba(0.44, 0.38, 0.2, 1); c.fill()
        c.move_to(x0, y); c.curve_to(x0 + 80, y + vong_y * 0.9, x1 - 80, y + vong_y * 0.9, x1, y)
        c.set_source_rgba(0.35, 0.25, 0.15, 1); c.set_line_width(4); c.stroke()
        c.move_to(x0 + 70, y + 40); c.curve_to(xm - 60, y + vong_y + 10, xm + 60, y + vong_y + 10, x1 - 70, y + 40)
        c.curve_to(xm + 70, y + vong_y - 70, xm - 70, y + vong_y - 70, x0 + 70, y + 40); c.close_path()
        c.set_source_rgba(0.2, 0.45, 0.55, 1); c.fill()
        return
    c.move_to(x0 + 30, y + 14); c.curve_to(xm - 90, y + vong_y + 60, xm + 90, y + vong_y + 60, x1 - 30, y + 14)
    c.curve_to(xm + 110, y + vong_y - 10, xm - 110, y + vong_y - 10, x0 + 30, y + 14); c.close_path()
    g = cairo.LinearGradient(0, y, 0, y + vong_y + 60)
    g.add_color_stop_rgba(0, 0.95, 0.45, 0.25, 1); g.add_color_stop_rgba(1, 0.75, 0.28, 0.15, 1)
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    for k in range(-8, 9):       # sọc võng dù
        c.move_to(xm + k * 34, y); c.line_to(xm + k * 34 + 10, y + vong_y + 80)
        c.set_source_rgba(1, 0.86, 0.3, 0.55) if k % 2 else c.set_source_rgba(0.2, 0.45, 0.6, 0.55)
        c.set_line_width(12); c.stroke()
    c.restore()
    c.set_source_rgba(0.4, 0.15, 0.08, 1); c.set_line_width(3.5); c.stroke()
    for xx, sd in ((x0, 1), (x1, -1)):     # dây treo
        c.move_to(xx, y); c.line_to(xx + sd * 34, y + 16); c.set_source_rgba(0.3, 0.22, 0.12, 1); c.set_line_width(4); c.stroke()


def sao_choang(c, x, y, t, r=70, n=4):
    """Sao vàng xoay quanh đầu nhân vật bị choáng (vòng elip quanh (x, y))."""
    for i in range(n):
        a = t * 5 + i * 2 * math.pi / n
        sx, sy = x + r * math.cos(a), y + 0.32 * r * math.sin(a)
        c.save(); c.translate(sx, sy); c.rotate(a); c.move_to(0, -16)
        for k in range(10):
            rr = 16 if k % 2 == 0 else 7; aa = -math.pi / 2 + k * math.pi / 5
            c.line_to(rr * math.cos(aa), rr * math.sin(aa))
        c.close_path(); c.set_source_rgba(1, 0.85, 0.2, 1); c.fill_preserve()
        c.set_source_rgba(0.55, 0.35, 0.05, 1); c.set_line_width(2.5); c.stroke(); c.restore()
