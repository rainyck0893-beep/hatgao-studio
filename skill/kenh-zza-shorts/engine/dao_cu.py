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
    c.save(); c.translate(0, -4); c.scale(1.45, 1.45); mat2(c, bieu_cam, (-0.4, 0.3 * quay), chop, ex=15, ey=-4, my=60, t=t, quay=.4); c.restore()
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


_XOAI = {}


def _cay_xoai_co(c, x, y, t, lac, con, cao, seed, huong):
    """Cây xoài vẽ cọ: thân và tán dựng một lần (AS.VatCo), mỗi khung chỉ đặt lại; tán chia 3 mảng đung đưa lệch nhau."""
    import anh_sang as AS
    if (cao, seed) not in _XOAI:
        def dung():
            r = random.Random(seed); ch = cao * .62; hop = (-520, -640, 520, 40)
            chum = [(r.uniform(-330, 330), r.uniform(-430, -130), r.uniform(82, 128)) for _ in range(26)] + [(0, -300, 170), (-190, -260, 140), (200, -270, 140)]
            nhom = [[q for i, q in enumerate(sorted(chum, key=lambda q: q[1])) if i % 3 == g] for g in range(3)]
            def goc(c):                                              # thân + cỏ mọc quanh gốc: chân cây không còn cắt phẳng
                than_cay(c, 0, 0, ch, 42, huong=huong)
                for i, gx in enumerate((-104, -84, -58, -34, -8, 20, 44, 70, 96, 112)): bui_co(c, gx, 4 + 5 * (i % 3), r.uniform(26, 56), 700 + i, 9)
            return (AS.VatCo(goc, (-300, -int(ch) - 300, 300, 40), seed=4),
                    [AS.VatCo(lambda c, n=n, g=g: tan_la(c, n, huong, seed + g), hop, seed=6 + g, rung=.05, xe=1.2, co=8) for g, n in enumerate(nhom)])
        _XOAI[(cao, seed)] = AS.nho_dia('cay_xoai', repr((cao, seed, huong)), dung)
    than, tan = _XOAI[(cao, seed)]; px, py = x, y - cao * .62; than.ve(c, x, y)
    c.save(); c.translate(px, py); c.rotate(lac)
    for g, q in enumerate(tan):
        q.ve(c, 3 * math.sin(t * .9 + g * 2.1), 2 * math.sin(t * 1.2 + g), .006 * math.sin(t * 1.05 + g * 1.7) + lac * .12 * g)
        if g == 1:
            for i, (dx, dy) in enumerate(CAY_XOAI_TRAI):
                if i < len(con) and con[i]:
                    dy = dy - cao * .38; c.move_to(dx, dy - 70); c.curve_to(dx - 4, dy - 40, dx + 5, dy - 20, dx + 3, dy + 4); c.set_source_rgba(.24, .30, .10, 1); c.set_line_width(5); c.stroke()
                    trai_xoai(c, dx + 2, dy + 46, 1.0, .25 * math.sin(t * 2.2 + i) + .6 * lac)
    c.restore()


def cay_xoai(c, x, y, t=0.0, lac=0.0, con=(1, 1), cao=700, seed=31, ve_co=False, huong=(0.5, -0.85)):
    """Cây xoài sân vườn, gốc (x, y). lac: góc rung của tán (radian, xoay quanh chạc cây); con: trái xoài nào còn treo
    (theo CAY_XOAI_TRAI). Tán xanh đậm nhiều chùm lá, có trái xoài vàng treo lủng lẳng. ve_co=True: bản lá vẽ cọ (23/12), cùng toạ độ."""
    if ve_co:
        return _cay_xoai_co(c, x, y, t, lac, con, cao, seed, huong)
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


# ================================================================ đạo cụ Tập 8 Noel (Xưởng 23/12, trích ep08_noel.py)
# ep08_noel.py giữ bản riêng để hình Tập 8 không đổi; tập mới gọi các hàm dưới đây.

def mu_noel(c, x, y, s, rot=0.0, sq=1.0, sup=0.0, t=0.0, bay=0.0):
    """Nón ông già Noel QUÁ KHỔ chụp lên nón lá. Toạ độ (x, y, s) như gao2. sup 0..1: sụp che mắt; bay: chóp hất theo gió."""
    c.save(); c.translate(x, y); c.rotate(rot); k = s / 100.0; c.scale(k / math.sqrt(sq), k * sq)
    by = -74 + 66 * sup; lac = 0.25 * math.sin(t * 6) + bay
    c.move_to(-60, by); c.curve_to(-50, by - 70, 10, by - 120, 70 + 30 * lac, by - 95 + 20 * lac)
    c.curve_to(30, by - 70, 50, by - 30, 60, by); c.close_path()
    g = cairo.LinearGradient(-60, 0, 60, 0); g.add_color_stop_rgba(0, 0.85, 0.12, 0.14, 1); g.add_color_stop_rgba(1, 0.62, 0.05, 0.1, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.35, 0.05, 0.05, 1); c.set_line_width(2.4); c.stroke()
    for i in range(9):            # vành lông trắng xù
        ellipse(c, -66 + i * 16.5, by + 3 * math.sin(i * 2.1), 13, 15); c.set_source_rgba(1, 0.98, 0.95, 1); c.fill()
    ellipse(c, 72 + 30 * lac, by - 93 + 20 * lac, 17, 17); c.set_source_rgba(1, 0.98, 0.95, 1); c.fill_preserve()
    c.set_source_rgba(0.6, 0.55, 0.5, 1); c.set_line_width(1.6); c.stroke()
    c.restore()


def hop_qua(c, x, y, w, rot=0.0, mo=0.0, mau=None, mau_no=None):
    """Hộp quà nơ vàng (mặc định xanh lá như Tập 8), (x, y) = tâm đáy, w = bề rộng. mo 0..1: nắp bật lên.
    mau/mau_no: mã màu '#rrggbb' để đổi màu hộp, nơ (None = màu Tập 8)."""
    if mau is None:
        than, nap, vien = (0.2, 0.55, 0.32), (0.15, 0.45, 0.26), (0.1, 0.25, 0.15)
    else:
        m = rgb(mau)[:3]; than = m; nap = tuple(v * 0.8 for v in m); vien = tuple(v * 0.45 for v in m)
    if mau_no is None:
        day, no, no_vien = (1, 0.82, 0.25), (1, 0.78, 0.2), (0.6, 0.4, 0.05)
    else:
        n = rgb(mau_no)[:3]; day = no = n; no_vien = (n[0] * 0.6, n[1] * 0.5, n[2] * 0.2)
    c.save(); c.translate(x, y); c.rotate(rot)
    c.rectangle(-w / 2, -w * 0.8, w, w * 0.8); c.set_source_rgba(*than, 1); c.fill_preserve()
    c.set_source_rgba(*vien, 1); c.set_line_width(3); c.stroke()
    c.rectangle(-w * 0.08, -w * 0.8, w * 0.16, w * 0.8); c.set_source_rgba(*day, 1); c.fill()
    c.translate(0, -w * 0.8 - 90 * mo); c.rotate(-0.5 * mo)
    c.rectangle(-w * 0.56, -w * 0.18, w * 1.12, w * 0.18); c.set_source_rgba(*nap, 1); c.fill_preserve()
    c.set_source_rgba(*vien, 1); c.stroke()
    for sd in (-1, 1):
        ellipse(c, sd * w * 0.16, -w * 0.25, w * 0.16, w * 0.09); c.set_source_rgba(*no, 1); c.fill_preserve()
        c.set_source_rgba(*no_vien, 1); c.set_line_width(2); c.stroke()
    c.restore()


def vo_noel(c, x, y, t, keo=0.0, phong=0.0, lac=0.0, den=0.0, da=0.0):
    """Vớ Noel đỏ treo ở đinh (x, y). keo: giãn dài; phong: phồng; lac: góc lắc; den 0..1: quấn dây đèn; da: chân đạp làm đèn chớp nhanh."""
    c.save(); c.translate(x, y); c.rotate(lac); c.scale(1 + 0.22 * phong, 1 + 0.45 * keo)
    c.move_to(-62, 40); c.line_to(-62, 190); c.curve_to(-62, 255, 10, 262, 70, 258); c.curve_to(125, 255, 128, 200, 90, 190)
    c.curve_to(70, 185, 62, 180, 62, 150); c.line_to(62, 40); c.close_path()
    g = cairo.LinearGradient(-62, 0, 62, 0); g.add_color_stop_rgba(0, 0.88, 0.14, 0.16, 1); g.add_color_stop_rgba(1, 0.6, 0.05, 0.09, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.32, 0.04, 0.05, 1); c.set_line_width(3); c.stroke()
    for yy in (110, 165):          # sọc trắng
        c.rectangle(-60, yy, 120, 12); c.set_source_rgba(1, 0.96, 0.92, 0.9); c.fill()
    for i in range(8):             # cổ vớ lông trắng
        ellipse(c, -66 + i * 19, 22 + 4 * math.sin(i * 1.7), 16, 22); c.set_source_rgba(1, 0.98, 0.95, 1); c.fill()
    if den > 0:
        for j, yy in enumerate((70, 140, 205)):
            if den > j / 3:
                day_den(c, -70, 80 + 30 * (j == 2), yy - 25, t * (1 + 3 * da), vong=18, so=5, nhay=True)
    c.restore()


def chan_kech(c, t, x, y, s):
    """Hai chân que đạp loạn ló ra (nhân vật cắm đầu trong vớ, khay, nồi…). (x, y) = chỗ chân ló ra, s như gao2."""
    k = s / 100
    for sd, ph in ((-1, 0), (1, 1.9)):
        a = math.sin(t * 20 + ph)
        x0, y0 = x + sd * 14 * k, y; x1, y1 = x0 + sd * (18 + 26 * a) * k, y - (50 + 14 * a) * k
        c.move_to(x0, y0); c.curve_to(x0 + sd * 10 * k, y0 - 20 * k, x1, y1 + 15 * k, x1, y1)
        c.set_source_rgba(0.98, 0.95, 0.88, 1); c.set_line_width(13 * k); c.set_line_cap(1); c.stroke_preserve()
        c.set_source_rgba(0.37, 0.25, 0.16, 1); c.set_line_width(5 * k); c.stroke()
        ellipse(c, x1 + sd * 5 * k, y1 - 4 * k, 12 * k, 9 * k); c.set_source_rgba(0.37, 0.25, 0.16, 1); c.fill()
        for q in range(3):
            c.move_to(x1 + sd * (22 + 8 * q) * k, y1 - (12 - 10 * q) * k); c.line_to(x1 + sd * (36 + 8 * q) * k, y1 - (16 - 12 * q) * k)
            c.set_source_rgba(1, 1, 1, 0.8 * abs(a)); c.set_line_width(3 * k); c.stroke()


# ================================================================ đạo cụ Tập 7 Trái Dừa (Xưởng 23/12, trích ep07_dua.py)

def trai_dua(c, x, y, r, rot=0.0, nut=0.0):
    """Trái dừa xiêm xanh, (x, y) = tâm, r = bán kính. nut 0..1: vết nứt lan; ≥ 1: nắp bật, lộ cơm dừa trắng + nước."""
    c.save(); c.translate(x, y); c.rotate(rot)
    ellipse(c, 0, 0, r, r * 0.93)
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, 4, 0, 0, r * 1.1)
    g.add_color_stop_rgba(0, 0.86, 0.9, 0.45, 1); g.add_color_stop_rgba(0.55, 0.6, 0.72, 0.25, 1); g.add_color_stop_rgba(1, 0.42, 0.52, 0.16, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(4); c.stroke()
    ellipse(c, -r * 0.38, -r * 0.42, r * 0.18, r * 0.12); c.set_source_rgba(1, 1, 1, 0.45); c.fill()
    if nut < 1:                                 # núm nâu ba cánh + cuống
        for k in range(3):
            a = -math.pi / 2 + (k - 1) * 0.9
            ellipse(c, 14 * math.cos(a), -r * 0.86 + 6 * math.sin(a), 12, 7); c.set_source_rgba(0.5, 0.34, 0.16, 1); c.fill()
        c.move_to(0, -r * 0.9); c.line_to(5, -r * 0.9 - 22); c.set_source_rgba(0.42, 0.3, 0.14, 1); c.set_line_width(7); c.stroke()
    if 0 < nut < 1:
        n = int(2 + 6 * nut); c.move_to(-4, -r * 0.85)
        for i in range(n):
            c.line_to((14 if i % 2 else -10) + i * 3, -r * 0.85 + (i + 1) * r * 0.2)
        c.set_source_rgba(0.15, 0.1, 0.05, 1); c.set_line_width(4); c.stroke()
    if nut >= 1:
        ellipse(c, 0, -r * 0.62, r * 0.62, r * 0.2); c.set_source_rgba(1, 0.99, 0.94, 1); c.fill_preserve()
        c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(3); c.stroke()
        ellipse(c, 0, -r * 0.62, r * 0.4, r * 0.11); c.set_source_rgba(0.75, 0.9, 1, 0.9); c.fill()
    c.restore()


def chay(c, x, y, ang, L=230):
    """Chày gỗ giã, (x, y) = đầu cầm, ang = góc từ đầu cầm tới đầu nện, L = dài."""
    c.save(); c.translate(x, y); c.rotate(ang)
    c.move_to(0, -11); c.line_to(L * 0.55, -13); c.line_to(L, -24); c.line_to(L, 24); c.line_to(L * 0.55, 13); c.line_to(0, 11)
    c.close_path()
    g = cairo.LinearGradient(0, -24, 0, 24); g.add_color_stop_rgba(0, 0.82, 0.62, 0.4, 1); g.add_color_stop_rgba(1, 0.55, 0.37, 0.2, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(3.5); c.stroke()
    c.restore()


def khay(c, x, w, phan, lom=0.0, cat=0.0, y=1478, mau_keo=None):
    """Khay gỗ có lớp kẹo/bánh. x = tâm, w = rộng, y = mặt khay. Vẽ 2 lần: phan='sau' (lòng khay + mặt kẹo) trước nhân vật,
    phan='truoc' (vành trước, che phần chìm) sau nhân vật. cat 0..1: vạch cắt kẹo; lom: kẹo trào quanh chỗ lún.
    mau_keo '#rrggbb' đổi món (None = kẹo dừa nâu Tập 7)."""
    x0, x1, yt, yb = x - w / 2, x + w / 2, y, y + 82
    if mau_keo is None:
        k, k_sang, k_vach = (0.62, 0.4, 0.2), (0.8, 0.58, 0.32), (0.38, 0.22, 0.1)
    else:
        k = rgb(mau_keo)[:3]; k_sang = tuple(min(1, v * 1.3) for v in k); k_vach = tuple(v * 0.6 for v in k)
    if phan == 'sau':
        c.rectangle(x0 + 10, yt - 26, w - 20, 40); c.set_source_rgba(k[0], k[1], k[2], 1); c.fill()
        c.rectangle(x0 + 10, yt - 26, w - 20, 9); c.set_source_rgba(*k_sang, 0.9); c.fill()
        for i in range(1, 5):
            if cat * 5 > i:
                xx = x0 + 10 + i * (w - 20) / 5
                c.move_to(xx, yt - 26); c.line_to(xx, yt + 12); c.set_source_rgba(*k_vach, 0.9); c.set_line_width(3); c.stroke()
        return
    c.move_to(x0, yt); c.line_to(x1, yt); c.line_to(x1 - 16, yb); c.line_to(x0 + 16, yb); c.close_path()
    g = cairo.LinearGradient(0, yt, 0, yb); g.add_color_stop_rgba(0, 0.78, 0.56, 0.3, 1); g.add_color_stop_rgba(1, 0.56, 0.37, 0.18, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(4); c.stroke()
    for j in range(3):
        c.move_to(x0 + 14, yt + 20 + j * 20); c.line_to(x1 - 14, yt + 20 + j * 20)
        c.set_source_rgba(0.42, 0.27, 0.12, 0.35); c.set_line_width(3); c.stroke()
    if lom > 0:
        for dx, rr in ((-58, 26), (-22, 32), (22, 30), (58, 24)):
            ellipse(c, x + dx * w / 270, yt - 4, rr * lom, 14 * lom); c.set_source_rgba(k[0], k[1], k[2], 1); c.fill()
        ellipse(c, x - 30 * w / 270, yt - 10, 14 * lom, 4 * lom); c.set_source_rgba(0.95, 0.8, 0.55, 0.8); c.fill()


def keo_vien(c, x, y, s=1.0, rot=0.0):
    """Viên kẹo dừa gói giấy trắng xoắn hai đầu, (x, y) = tâm."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    for sd in (-1, 1):
        c.move_to(sd * 22, 0); c.line_to(sd * 42, -14); c.line_to(sd * 42, 14); c.close_path()
        c.set_source_rgba(0.98, 0.97, 0.92, 1); c.fill_preserve(); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(2.5); c.stroke()
    c.rectangle(-24, -15, 48, 30); c.set_source_rgba(0.98, 0.97, 0.92, 1); c.fill_preserve(); c.stroke()
    c.rectangle(-16, -10, 32, 20); c.set_source_rgba(0.62, 0.4, 0.2, 1); c.fill()
    c.restore()


def cay_can(c, x, y, ang):
    """Cây cán bột gỗ, (x, y) = tâm, ang = góc."""
    c.save(); c.translate(x, y); c.rotate(ang)
    c.rectangle(-70, -13, 140, 26); c.set_source_rgba(0.93, 0.8, 0.58, 1); c.fill_preserve()
    c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(3); c.stroke()
    for sd in (-1, 1):
        c.rectangle(sd * 70 + (0 if sd > 0 else -26), -6, 26, 12); c.set_source_rgba(0.75, 0.55, 0.32, 1); c.fill_preserve(); c.stroke()
    c.restore()


def voi_nuoc(c, x, y0, y1, t, a=1.0, rong=1.0):
    """Vòi nước phun thẳng lên từ y0 (miệng) tới y1 (đỉnh), có vương miện giọt ở đỉnh. Dùng cho mọi tập nước (dừa, vòi, giếng)."""
    if y0 - y1 < 10:
        return
    h = y0 - y1; c.move_to(x - 18 * rong, y0)
    for k in range(9):
        q = k / 8; c.line_to(x - (18 + 42 * q) * rong + 6 * math.sin(t * 30 + k), y0 - h * q)
    for k in range(8, -1, -1):
        q = k / 8; c.line_to(x + (18 + 42 * q) * rong + 6 * math.sin(t * 27 + k * 1.7), y0 - h * q)
    c.close_path()
    g = cairo.LinearGradient(x - 60 * rong, 0, x + 60 * rong, 0)
    g.add_color_stop_rgba(0, 0.62, 0.85, 1, 0.85 * a); g.add_color_stop_rgba(0.5, 0.97, 1, 1, 0.95 * a); g.add_color_stop_rgba(1, 0.6, 0.82, 0.98, 0.85 * a)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.25, 0.45, 0.65, 0.8 * a); c.set_line_width(3); c.stroke()
    rng = random.Random(3)
    for i in range(16):
        an = rng.uniform(math.pi * 1.05, math.pi * 1.95); d = 40 + 70 * ((t * 2.2 + i * 0.13) % 1)
        ellipse(c, x + d * math.cos(an) * 1.4 * rong, y1 + 20 + d * math.sin(an) * 0.6 + 40 * ((t * 2.2 + i * 0.13) % 1) ** 2, 8, 11)
        c.set_source_rgba(0.75, 0.92, 1, 0.9 * a); c.fill()


# ================================================================ đạo cụ Tập 9 Nồi cơm điện (Xưởng 23/12, trích ep09_noicom.py)
# ep09_noicom.py giữ bản riêng để hình Tập 9 không đổi; tập mới gọi các hàm dưới đây.
# Nồi đặt bằng (x, y, s): x = tâm nồi, y = đáy nồi (mặt bàn), s = tỉ lệ. Mặc định (610, 1562, 1.0) đúng chỗ đứng trong
# bối cảnh 'bep'. Thứ tự vẽ: nap (khi mở) → noi_sau → đồ trong nồi → noi_truoc → nap (khi đóng).
INK_NAU = (0.37, 0.25, 0.16)                          # viền nâu của nang_cap
NOI_X, NOI_Y, NOI_CAO, NOI_RW = 610, 1562, 382, 205      # chỗ đặt mặc định; miệng nồi cao 382 trên đáy, rộng nửa bên 205


def _dat_noi(c, x, y, s):
    """Dời gốc về toạ độ nồi chuẩn: từ đây vẽ như nồi đứng ở (NOI_X, NOI_Y), tỉ lệ 1."""
    c.translate(x, y); c.scale(s, s); c.translate(-NOI_X, -NOI_Y)


def _vom_noi(c, dx=0.0):
    """Đường vòm kính theo toạ độ bản lề (0, 0)."""
    c.move_to(-404 - dx, 2); c.curve_to(-412 - dx, -185, -325, -292 - dx, -205, -292 - dx)
    c.curve_to(-85, -292 - dx, 2 + dx, -185, -6 + dx, 2); c.close_path()


def cat_vom(c, x=NOI_X, y=NOI_Y, s=1.0, noi=2.0):
    """Cắt vùng vẽ còn trong lòng nồi đang ĐẬY NẮP (vòm kính + miệng nồi). Gọi giữa c.save() và c.restore()."""
    m = c.get_matrix(); _dat_noi(c, x, y, s); rim = NOI_Y - NOI_CAO
    c.translate(NOI_X + NOI_RW, rim - 2); _vom_noi(c, noi); c.translate(-NOI_X - NOI_RW, -rim + 2)
    c.rectangle(NOI_X - NOI_RW, rim - 2, 2 * NOI_RW, 60); c.clip(); c.set_matrix(m)


def noi_sau(c, x=NOI_X, y=NOI_Y, s=1.0, nuoc=1.0):
    """Lòng nồi cơm điện (vẽ TRƯỚC đồ trong nồi). nuoc > 0: có nước."""
    c.save(); _dat_noi(c, x, y, s); rim = NOI_Y - NOI_CAO
    ellipse(c, NOI_X, rim, NOI_RW, 40); c.set_source_rgba(0.2, 0.2, 0.23, 1); c.fill()
    ellipse(c, NOI_X, rim + 5, NOI_RW - 16, 31); c.set_source_rgba(0.42, 0.44, 0.48, 1); c.fill()
    if nuoc > 0:
        ellipse(c, NOI_X, rim + 9, NOI_RW - 22, 25)
        g = cairo.LinearGradient(NOI_X - 180, 0, NOI_X + 180, 0); g.add_color_stop_rgba(0, 0.72, 0.93, 0.97, 1); g.add_color_stop_rgba(1, 0.36, 0.7, 0.82, 1)
        c.set_source(g); c.fill()
    c.restore()


def noi_truoc(c, t, x=NOI_X, y=NOI_Y, s=1.0, den=0, rung=0.0, vet=0.0):
    """Thân nồi cơm điện đỏ hoa mai (vẽ SAU đồ trong nồi). den 0 tắt | 1 NẤU | 2 HÂM; rung: biên độ lắc (px); vet 0..1: vệt kẹo dính chảy bên trái."""
    c.save(); _dat_noi(c, x, y, s); rim = NOI_Y - NOI_CAO
    dx = rung * math.sin(t * 62)
    c.save(); c.translate(dx, 0)
    for x in (-150, 150):
        c.rectangle(NOI_X + x - 26, NOI_Y - 12, 52, 18); c.set_source_rgba(0.16, 0.13, 0.13, 1); c.fill()
    def than():
        c.move_to(NOI_X - NOI_RW, rim); c.curve_to(NOI_X - NOI_RW - 40, rim + 110, NOI_X - NOI_RW - 34, NOI_Y - 60, NOI_X - NOI_RW + 14, NOI_Y - 6)
        c.curve_to(NOI_X - 90, NOI_Y + 4, NOI_X + 90, NOI_Y + 4, NOI_X + NOI_RW - 14, NOI_Y - 6)
        c.curve_to(NOI_X + NOI_RW + 34, NOI_Y - 60, NOI_X + NOI_RW + 40, rim + 110, NOI_X + NOI_RW, rim)
        c.curve_to(NOI_X + NOI_RW - 10, rim + 52, NOI_X - NOI_RW + 10, rim + 52, NOI_X - NOI_RW, rim); c.close_path()
    than(); g = cairo.LinearGradient(NOI_X - NOI_RW - 30, 0, NOI_X + NOI_RW + 30, 0)
    for k, m in ((0, '#f4685a'), (0.25, '#ea4f43'), (0.7, '#cc3631'), (1, '#8f2024')):
        g.add_color_stop_rgba(k, *rgb(m))
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    c.move_to(NOI_X - NOI_RW - 60, NOI_Y - 74); c.curve_to(NOI_X - 80, NOI_Y - 58, NOI_X + 80, NOI_Y - 58, NOI_X + NOI_RW + 60, NOI_Y - 74); c.line_to(NOI_X + NOI_RW + 60, NOI_Y + 20); c.line_to(NOI_X - NOI_RW - 60, NOI_Y + 20)
    c.close_path(); c.set_source_rgba(1, 0.95, 0.86, 1); c.fill()                      # chân nồi màu kem
    ellipse(c, NOI_X - 165, rim + 150, 20, 95); c.set_source_rgba(1, 1, 1, 0.3); c.fill()     # vệt bóng
    for hx, hy, k_ in ((NOI_X - 118, rim + 118, 1.0), (NOI_X + 138, rim + 150, 0.8), (NOI_X + 88, rim + 92, 0.5)):   # hoa mai
        for k in range(5):
            a = k * 1.2566 - 0.3; ellipse(c, hx + 19 * k_ * math.cos(a), hy + 19 * k_ * math.sin(a), 13 * k_, 13 * k_); c.set_source_rgba(1, 0.86, 0.36, 1); c.fill()
        ellipse(c, hx, hy, 8 * k_, 8 * k_); c.set_source_rgba(0.75, 0.3, 0.1, 1); c.fill()
    if vet > 0:                                                                        # vệt kẹo Hạt Gạo để lại lúc tuột
        c.move_to(NOI_X - NOI_RW - 6, rim + 92); c.curve_to(NOI_X - NOI_RW - 20, rim + 160, NOI_X - NOI_RW - 6, rim + 230, NOI_X - NOI_RW + 2, rim + 92 + 220 * vet)
        c.set_source_rgba(0.5, 0.27, 0.1, 0.8); c.set_line_width(46); c.set_line_cap(1); c.stroke()
    c.restore()
    than(); c.set_source_rgba(*INK_NAU, 1); c.set_line_width(5); c.stroke()
    # viền miệng nồi
    c.move_to(NOI_X - NOI_RW, rim); c.curve_to(NOI_X - NOI_RW + 10, rim + 52, NOI_X + NOI_RW - 10, rim + 52, NOI_X + NOI_RW, rim)
    c.set_source_rgba(*INK_NAU, 1); c.set_line_width(22); c.stroke_preserve(); c.set_source_rgba(0.93, 0.93, 0.92, 1); c.set_line_width(13); c.stroke()
    # bảng điều khiển: đèn NẤU / HÂM + cần gạt
    px, py = NOI_X, rim + 232
    c.save(); c.translate(px, py)
    for q, m in ((4, (0.25, 0.08, 0.06, 0.35)), (0, (1, 0.97, 0.9, 1))):
        c.new_sub_path(); r = 26
        for (ax, ay, a0) in ((92 - r, -66 + r, -90), (92 - r, 66 - r, 0), (-92 + r, 66 - r, 90), (-92 + r, -66 + r, 180)):
            c.arc(ax + q, ay + q * 1.5, r, math.radians(a0), math.radians(a0 + 90))
        c.close_path(); c.set_source_rgba(*m); c.fill_preserve(); c.set_source_rgba(*INK_NAU, 1 if q == 0 else 0); c.set_line_width(3.5); c.stroke()
    c.select_font_face('Montserrat', 0, 1); c.set_font_size(25)
    for x, ten, mau, on in ((-48, 'NẤU', (1, 0.16, 0.1), den == 1), (48, 'HÂM', (1, 0.72, 0.1), den == 2)):
        if on:
            g = cairo.RadialGradient(x, -34, 4, x, -34, 70 + 8 * math.sin(t * 9)); g.add_color_stop_rgba(0, *mau, 0.75); g.add_color_stop_rgba(1, *mau, 0)
            ellipse(c, x, -34, 80, 80); c.set_source(g); c.fill()
        ellipse(c, x, -34, 15, 15); c.set_source_rgba(*(mau if on else (0.5, 0.42, 0.38)), 1); c.fill_preserve(); c.set_source_rgba(*INK_NAU, 1); c.set_line_width(3); c.stroke()
        ellipse(c, x - 4, -39, 5, 4); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
        w = c.text_extents(ten)[4]; c.move_to(x - w / 2, 10); c.set_source_rgba(0.4, 0.15, 0.1, 1); c.show_text(ten); c.new_path()
    c.rectangle(-9, 18, 18, 42); c.set_source_rgba(0.3, 0.22, 0.2, 1); c.fill()
    ky = 48 if den == 1 else 24
    ellipse(c, 0, ky, 25, 13); c.set_source_rgba(0.16, 0.14, 0.15, 1); c.fill(); ellipse(c, -5, ky - 4, 12, 4); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    c.restore()
    # nút mở nắp (mép trái)
    c.save(); c.translate(NOI_X - NOI_RW - 8, rim + 22); c.rotate(-0.25)
    ellipse(c, 0, 0, 38, 17); c.set_source_rgba(1, 0.83, 0.3, 1); c.fill_preserve(); c.set_source_rgba(*INK_NAU, 1); c.set_line_width(4); c.stroke()
    ellipse(c, -6, -5, 18, 5); c.set_source_rgba(1, 1, 1, 0.6); c.fill(); c.restore()
    c.restore()
    c.restore()


def nap(c, mo, t, x=NOI_X, y=NOI_Y, s=1.0, rung=0.0, mu=0.0):
    """Nắp vòm kính của nồi, bản lề bên phải. mo 0 đóng .. 1 mở; mu 0..1: hơi nước đọng mờ kính; rung: nắp nảy khi sôi."""
    c.save(); _dat_noi(c, x, y, s); rim = NOI_Y - NOI_CAO
    c.save(); c.translate(NOI_X + NOI_RW + rung * math.sin(t * 62), rim - 2 - abs(rung) * 0.9 * abs(math.sin(t * 41)) * (mo < 0.05)); c.rotate(1.72 * mo)
    _vom_noi(c); g = cairo.LinearGradient(-400, -200, 0, 0)
    g.add_color_stop_rgba(0, 0.86, 0.97, 1, 0.30 + 0.5 * mu); g.add_color_stop_rgba(1, 0.65, 0.85, 0.92, 0.22 + 0.55 * mu)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.24, 0.36, 0.4, 0.95); c.set_line_width(5); c.stroke()
    c.move_to(-370, -75); c.curve_to(-362, -165, -325, -225, -275, -255); c.set_source_rgba(1, 1, 1, 0.85); c.set_line_width(15); c.set_line_cap(1); c.stroke()
    c.move_to(-376, -26); c.line_to(-374, -36); c.stroke()
    c.move_to(-48, -85); c.curve_to(-56, -145, -80, -195, -115, -225); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(9); c.stroke()
    c.rectangle(-222, -311, 34, 22); c.set_source_rgba(0.16, 0.14, 0.15, 1); c.fill()
    ellipse(c, -205, -321, 34, 16); c.set_source_rgba(0.9, 0.3, 0.26, 1); c.fill_preserve(); c.set_source_rgba(*INK_NAU, 1); c.set_line_width(4); c.stroke()
    c.move_to(-410, 0); c.line_to(0, 0); c.set_source_rgba(*INK_NAU, 1); c.set_line_width(24); c.stroke_preserve(); c.set_source_rgba(0.95, 0.95, 0.94, 1); c.set_line_width(15); c.stroke()
    c.restore()
    c.restore()


def hoi(c, x, y, t, a=0.6, n=7, cao=330, rong=70, co=60):
    """Hơi nước mềm: cụm khói tròn bay lên, nở dần, tan."""
    for i in range(n):
        ph = (t * 0.55 + i / n) % 1; r = co * (0.4 + 1.1 * ph)
        xx = x + rong * math.sin(i * 2.4 + t * 1.3) * (0.3 + ph); yy = y - cao * ph
        g = cairo.RadialGradient(xx, yy, r * 0.1, xx, yy, r); al = a * math.sin(math.pi * min(1, ph * 1.15)) ** 1.2
        g.add_color_stop_rgba(0, 1, 1, 1, al); g.add_color_stop_rgba(0.6, 1, 1, 1, al * 0.55); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ellipse(c, xx, yy, r, r); c.set_source(g); c.fill()


def bong_bong(c, x, y, t, a=1.0, n=10, rong=165):
    """Bong bóng xà phòng/nước sôi nổi lên từ mặt nước. (x, y) = tâm mặt nước, rong = nửa bề rộng."""
    for i in range(n):
        ph = (t * 0.7 + i * 0.37) % 1; xx = x + rong * math.sin(i * 1.9); yy = y + 6 - 150 * ph * (0.5 + 0.5 * (i % 3) / 2); r = 7 + 9 * ((i * 0.53) % 1)
        ellipse(c, xx + 8 * math.sin(t * 4 + i), yy, r, r); c.set_source_rgba(0.85, 0.97, 1, 0.35 * a * (1 - ph)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 0.95 * a * (1 - ph)); c.set_line_width(2.5); c.stroke()


_HAT_COM = None


def com(c, x, y, rx, ry, t=0.0):
    """Khối cơm nở: mặt ngoài toàn hạt cơm bông xù. (x, y) = tâm, rx/ry = bán kính."""
    global _HAT_COM
    if _HAT_COM is None:
        r = random.Random(12); _HAT_COM = []
        for k in range(46):
            a = k / 46 * 2 * math.pi; _HAT_COM.append((1, a, r.uniform(0.95, 1.05), a + r.uniform(-0.9, 0.9), r.uniform(0.9, 1.25)))
        for k in range(170):
            _HAT_COM.append((0, r.uniform(0, 2 * math.pi), math.sqrt(r.random()) * 0.95, r.uniform(0, math.pi), r.uniform(0.75, 1.1)))
    def hat(px, py, rot, k, gx, gy):
        c.save(); c.translate(px, py); c.rotate(rot); ellipse(c, 0, 0, gx * k, gy * k); c.restore()
    vien = [h for h in _HAT_COM if h[0]]
    for _, a, d, rot, k in vien:
        hat(x + rx * d * math.cos(a), y + ry * d * math.sin(a), rot, k, 36, 24); c.set_source_rgba(*INK_NAU, 1); c.fill()
    for _, a, d, rot, k in vien:
        hat(x + rx * d * math.cos(a), y + ry * d * math.sin(a), rot, k, 31.5, 19.5); c.set_source_rgba(1, 0.995, 0.97, 1); c.fill()
    ellipse(c, x, y, rx, ry); g = cairo.RadialGradient(x - rx * 0.35, y - ry * 0.4, 10, x, y, max(rx, ry) * 1.15)
    g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(0.65, 0.985, 0.97, 0.93, 1); g.add_color_stop_rgba(1, 0.87, 0.82, 0.74, 1); c.set_source(g); c.fill()
    for v, a, d, rot, k in _HAT_COM:
        if v:
            continue
        px, py = x + rx * d * math.cos(a), y + ry * d * math.sin(a)
        hat(px + 2.5, py + 4, rot, k, 23, 12.5); c.set_source_rgba(0.66, 0.56, 0.44, 0.5); c.fill()
        hat(px, py, rot, k, 22, 11.5); c.set_source_rgba(1, 1, 0.99, 0.95); c.fill()


def gao_com(c, x, y, p, bc, look, chop, t, tay=(0.0, 0.0), non=0.0, ep=1.0):
    """Hạt Gạo nở thành CƠM: khối cơm to, mặt + nón nhỏ xíu trên đỉnh. p: cỡ (1 = đầy nồi), ep: bẹp/giãn, tay 0..1 giơ tay, non: nón lệch (px)."""
    from nang_cap import mat2, non_la, _chi
    rx, ry = 222 * p / math.sqrt(ep), 200 * p * ep
    for sd, a in ((-1, tay[0]), (1, tay[1])):
        ang = math.radians(25 - 95 * a + (16 * math.sin(t * 36) if bc == 'hoang' else 0)); x0 = x + sd * rx * 0.93; y0 = y + 25
        _chi(c, x0, y0, x0 + sd * 74 * math.cos(ang), y0 + 74 * math.sin(ang), -sd * 14, day=12)
    com(c, x, y, rx, ry, t)
    c.save(); c.translate(x, y - ry * 0.12); c.scale(2.9 * p, 2.9 * p)
    ellipse(c, 0, 6, 33, 26); g = cairo.RadialGradient(0, 6, 4, 0, 6, 33); g.add_color_stop_rgba(0, 1, 1, 0.99, 0.95); g.add_color_stop_rgba(0.75, 1, 1, 0.98, 0.8); g.add_color_stop_rgba(1, 1, 1, 0.98, 0); c.set_source(g); c.fill()
    mat2(c, bc, look, chop, t=t); c.restore()
    c.save(); c.translate(x, y - ry + 78 + non); c.scale(1.85, 1.85); non_la(c, 0.09 * math.sin(t * 2.2)); c.restore()


def chen(c, x, y, s=1.0):
    """Chén sứ trắng viền xanh, (x, y) = tâm chén."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-46, -20); c.curve_to(-42, 26, -20, 34, 0, 34); c.curve_to(20, 34, 42, 26, 46, -20); c.close_path()
    c.set_source_rgba(0.96, 0.97, 0.98, 1); c.fill_preserve(); c.set_source_rgba(*INK_NAU, 1); c.set_line_width(3.5); c.stroke()
    c.move_to(-43, -2); c.curve_to(-20, 8, 20, 8, 43, -2); c.set_source_rgba(0.23, 0.44, 0.72, 1); c.set_line_width(6); c.stroke()
    ellipse(c, 0, -20, 46, 9); c.set_source_rgba(0.82, 0.85, 0.88, 1); c.fill_preserve(); c.set_source_rgba(*INK_NAU, 1); c.set_line_width(3); c.stroke()
    c.restore()


# ================================================================ cây lá vẽ cọ (Lớp hình ảnh 23/12)
def tan_la(c, chum, huong=(0.5, -0.85), seed=5, day=1.0, la=26, mau=('#16401f', '#22602a', '#3c8a34', '#6fb63f', '#c0dc62')):
    """Tán lá bằng hàng nghìn nhát lá, 5 sắc từ lõi tối đến lá hứng nắng. chum: [(x, y, bán kính), ...]. Nặng: chỉ vẽ một lần (AS.VatCo hoặc AS.Lop)."""
    from core import rgb
    r = random.Random(seed); hx, hy = huong; M = [rgb(m)[:3] for m in mau]
    for x, y, R in chum:                                    # nền tối, để kẽ lá có chiều sâu
        c.save(); c.translate(x, y); c.scale(R * .93, R * .76); c.arc(0, 0, 1, 0, 6.29); c.restore(); c.set_source_rgba(*M[0], 1); c.fill()
    nhat = []
    for x, y, R in chum:
        for _ in range(int(R * R * .020 * day)):
            a, d = r.uniform(0, 6.29), math.sqrt(r.random()) * 1.10; u, v = d * math.cos(a), d * math.sin(a); sang = .46 + .42 * (u * hx + v * hy) / math.hypot(hx, hy) + r.gauss(0, .17)
            nhat.append((sang + (y + v * R) * -.0002, x + u * R, y + v * R * .82, a, sang))
    nhat.sort(key=lambda q: q[0])
    for _, x, y, a, sang in nhat:
        i = min(4, max(0, int(sang * 4.5 - .10))); L = la * r.uniform(.7, 1.25); w = L * r.uniform(.24, .36); m = M[i]; j = r.uniform(-.035, .035)
        c.save(); c.translate(x, y); c.rotate(a * .35 + r.gauss(1.1, .55)); c.move_to(-L / 2, 0); c.curve_to(-L * .2, -w, L * .25, -w, L / 2, 0); c.curve_to(L * .25, w, -L * .2, w, -L / 2, 0)
        c.set_source_rgba(m[0] + j, m[1] + j, m[2] + j * .5, 1); c.fill(); c.restore()


def than_cay(c, x, y, cao, w=46, canh=((-230, -190), (230, -190), (0, -260)), mau=('#8a6443', '#5d3f29', '#2f1e15'), huong=(0.5, -0.85), seed=2):
    """Thân cây có vỏ, rễ bè và cành chính; gốc (x, y), chạc ở y - cao."""
    from core import rgb
    r = random.Random(seed); s = 1 if huong[0] >= 0 else -1; top = y - cao
    def duong():
        c.move_to(x - w * 2.1, y + 8); c.curve_to(x - w * 1.1, y - 14, x - w * .95, y - cao * .30, x - w * .62, top); c.line_to(x + w * .62, top); c.curve_to(x + w * .85, y - cao * .30, x + w * 1.2, y - 14, x + w * 2.0, y + 6)
        c.curve_to(x + w * 1.0, y + 16, x + w * .4, y + 2, x, y + 14); c.curve_to(x - w * .5, y + 2, x - w * 1.2, y + 18, x - w * 2.1, y + 8); c.close_path()
    g = cairo.LinearGradient(x + s * w, 0, x - s * w * 1.1, 0)
    for k, m in ((0, 0), (.45, 1), (1, 2)): g.add_color_stop_rgba(k, *rgb(mau[m]))
    c.set_line_cap(1)
    for cx, cy in canh:
        for lw, m in ((w * .78, 2), (w * .52, 1)): c.move_to(x, top + 24); c.curve_to(x + cx * .25, top + cy * .3, x + cx * .6, top + cy * .6, x + cx, top + cy); c.set_source_rgba(*rgb(mau[m])); c.set_line_width(lw); c.stroke()
    duong(); c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    for _ in range(int(cao * .16)):
        px, py, L = x + r.uniform(-1.2, 1.2) * w, y - r.uniform(-.02, 1) * cao, r.uniform(26, 80); c.move_to(px, py); c.curve_to(px + r.uniform(-7, 7), py - L * .4, px + r.uniform(-7, 7), py - L * .7, px + r.uniform(-5, 5), py - L)
        sang = (px - x) * s > r.uniform(-.2, .6) * w; c.set_source_rgba(*rgb('#c09a6c' if sang else '#23150e')[:3], .38 if sang else .5); c.set_line_width(r.uniform(2, 6)); c.stroke()
    c.restore(); c.new_path()


def bui_co(c, x, y, cao, seed=1, n=16, mau=('#2c5a2c', '#4a8236', '#86ad4c')):
    """Bụi cỏ lá dài gốc (x, y): lá sau tối, lá trước sáng, gốc sẫm lẫn vào đất, có bóng dưới gốc."""
    from core import rgb
    r = random.Random(seed); c.save(); c.translate(x, y); c.scale(cao * .62, cao * .13); g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, .16, .12, .08, .55); g.add_color_stop_rgba(1, .16, .12, .08, 0); c.arc(0, 0, 1, 0, 6.29); c.set_source(g); c.fill(); c.restore()
    for i in range(n):
        a = r.gauss(0, .55); L = cao * r.uniform(.45, 1.1); w = cao * r.uniform(.022, .042); bx = x + r.gauss(0, cao * .15); by = y + r.uniform(-.05, .07) * cao; m = rgb(mau[min(2, i * 3 // n)])
        tx, ty = bx + math.sin(a) * L, by - math.cos(a) * L * .9; mx, my = bx + math.sin(a) * L * .25, by - L * .62
        c.move_to(bx, by + w); c.curve_to(bx - w, by, mx - w * 1.2, my, tx, ty); c.curve_to(mx + w * 1.6, my, bx + w * 1.3, by, bx, by + w); c.close_path()
        g = cairo.LinearGradient(bx, by, tx, ty); g.add_color_stop_rgba(0, m[0] * .45, m[1] * .45, m[2] * .5, 1); g.add_color_stop_rgba(.55, *m); g.add_color_stop_rgba(1, min(1, m[0] * 1.2 + .05), min(1, m[1] * 1.12 + .03), m[2], 1); c.set_source(g); c.fill()
