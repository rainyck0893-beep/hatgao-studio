"""ĐX08 – Nền chi tiết vẽ thủ tục (cairo): ghe gỗ có vân, nhà ven sông, trái cây tô khối,
cây bẹo, hàng dừa. Mọi hàm vẽ vào context cairo, toạ độ pixel khung 1080×1920.
Dùng kèm anh_sang.py: vẽ mỗi lớp nền MỘT lần (Lop), không vẽ lại mỗi khung.

Ánh sáng mặc định: nắng sớm từ phía sau-bên phải (SUN_DX, SUN_DY) – đổi bằng dat_huong_nang().
"""
import math, random
import cairocffi as cairo
from core import rgb, ellipse, rrect

SUN_DX, SUN_DY = 0.55, -0.85      # hướng tới mặt trời (đơn vị), dùng cho đốm sáng và viền sáng
INK = rgb('#5b3f2a')


def dat_huong_nang(dx, dy):
    global SUN_DX, SUN_DY
    n = math.hypot(dx, dy) or 1
    SUN_DX, SUN_DY = dx / n, dy / n


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def khoi_tron(c, x, y, rx, ry, mau, vien=True, sang=0.55, toi=0.35, lw=2.2):
    """Khối tròn có tô bóng: sáng phía mặt trời, tối phía ngược lại, viền sáng mép."""
    base = rgb(mau)[:3]
    hi = _mix(base, (1, 0.97, 0.88), sang)
    lo = _mix(base, (0.25, 0.12, 0.08), toi)
    g = cairo.RadialGradient(x + SUN_DX * rx * 0.45, y + SUN_DY * ry * 0.45, max(rx, ry) * 0.08,
                             x, y, max(rx, ry) * 1.15)
    g.add_color_stop_rgb(0, *hi); g.add_color_stop_rgb(0.55, *base); g.add_color_stop_rgb(1, *lo)
    ellipse(c, x, y, rx, ry); c.set_source(g); c.fill_preserve()
    if vien:
        c.set_source_rgba(*_mix(lo, (0, 0, 0), 0.3), 0.8); c.set_line_width(lw); c.stroke()
    else:
        c.new_path()
    # viền sáng ngược nắng
    c.save(); ellipse(c, x, y, rx, ry); c.clip()
    ellipse(c, x - SUN_DX * rx * 0.18, y - SUN_DY * ry * 0.18, rx, ry)
    c.set_source_rgba(1, 0.92, 0.75, 0.0); c.set_line_width(max(2, rx * 0.16))
    rg = cairo.RadialGradient(x - SUN_DX * rx * 0.9, y - SUN_DY * ry * 0.9, max(rx, ry) * 0.9,
                              x - SUN_DX * rx * 0.9, y - SUN_DY * ry * 0.9, max(rx, ry) * 1.9)
    rg.add_color_stop_rgba(0, 1, 0.9, 0.7, 0); rg.add_color_stop_rgba(1, 1, 0.9, 0.7, 0.55)
    c.set_source(rg); c.stroke()
    c.restore()


# ------------------------------------------------------------------ trái cây
def trai_khom(c, x, y, s, rng):
    """Khóm (dứa): thân bầu dục vàng cam có mắt ô trám, ngọn lá xanh."""
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.32 + rng.uniform(-0.08, 0.08)
        L = s * (1.05 + 0.35 * (1 - abs(i - 3) / 3))
        c.move_to(x - s * 0.08, y - s * 0.8)
        c.curve_to(x + math.cos(a) * L * 0.3, y - s * 0.8 + math.sin(a) * L * 0.5,
                   x + math.cos(a) * L * 0.7, y - s * 0.8 + math.sin(a) * L * 0.9,
                   x + math.cos(a) * L, y - s * 0.8 + math.sin(a) * L)
        c.curve_to(x + math.cos(a) * L * 0.6, y - s * 0.8 + math.sin(a) * L * 0.85,
                   x + math.cos(a) * L * 0.25 + s * 0.1, y - s * 0.8 + math.sin(a) * L * 0.4, x + s * 0.08, y - s * 0.8)
        c.set_source_rgb(*_mix(rgb('#4f8a3a')[:3], (0.1, 0.25, 0.1), rng.uniform(0, 0.4))); c.fill()
    khoi_tron(c, x, y, s * 0.58, s * 0.85, '#e6a93a')
    c.save(); ellipse(c, x, y, s * 0.58, s * 0.85); c.clip()
    c.set_source_rgba(0.55, 0.3, 0.08, 0.55); c.set_line_width(max(1, s * 0.035))
    for k in range(-6, 7):
        c.move_to(x - s, y + k * s * 0.22 - s); c.line_to(x + s, y + k * s * 0.22 + s * 0.2); c.stroke()
        c.move_to(x + s, y + k * s * 0.22 - s); c.line_to(x - s, y + k * s * 0.22 + s * 0.2); c.stroke()
    c.restore()


def trai_bi(c, x, y, s, rng):
    """Bí đỏ: tròn dẹt có múi, cuống xanh."""
    khoi_tron(c, x, y, s, s * 0.78, '#e8832f')
    c.save(); ellipse(c, x, y, s, s * 0.78); c.clip()
    c.set_source_rgba(0.6, 0.25, 0.05, 0.45); c.set_line_width(max(1.2, s * 0.06))
    for k in (-0.55, -0.2, 0.2, 0.55):
        c.move_to(x + k * s, y - s * 0.78); c.curve_to(x + k * s * 1.5, y - s * 0.2, x + k * s * 1.5, y + s * 0.2, x + k * s, y + s * 0.78)
        c.stroke()
    c.restore()
    c.move_to(x, y - s * 0.7); c.curve_to(x + s * 0.05, y - s * 0.95, x + s * 0.2, y - s * 1.0, x + s * 0.25, y - s * 1.02)
    c.set_source_rgb(*rgb('#5d7a2e')[:3]); c.set_line_width(max(2, s * 0.12)); c.stroke()


def trai_dua(c, x, y, s, rng, bo=False):
    """Dừa xanh; bo=True: trái đã chặt, lộ cơm trắng."""
    khoi_tron(c, x, y, s, s * 0.92, '#7fa64a')
    if bo:
        ellipse(c, x + SUN_DX * s * 0.2, y + SUN_DY * s * 0.2, s * 0.58, s * 0.42)
        c.set_source_rgb(*rgb('#f5f1e4')[:3]); c.fill_preserve()
        c.set_source_rgba(*rgb('#6f8f3a'), ); c.set_line_width(max(2, s * 0.1)); c.stroke()


def khoai_lang(c, x, y, s, ang, rng):
    c.save(); c.translate(x, y); c.rotate(ang)
    khoi_tron(c, 0, 0, s, s * 0.42, '#a4434f', toi=0.45)
    c.restore()


def dong_trai_cay(c, x, y, w, h, rng, loai=('khoai', 'bi', 'khom', 'dua')):
    """Đống nông sản trên ghe, xếp từ sau ra trước để có chiều sâu."""
    pts = []
    for _ in range(int(w * h / 900)):
        px = rng.uniform(x, x + w); py = rng.uniform(y, y + h)
        # vun hình gò: giữa cao hơn
        top = y + h * (0.55 - 0.55 * math.sin(math.pi * (px - x) / w))
        if py < top:
            continue
        pts.append((py, px))
    pts.sort()
    for py, px in pts:
        k = rng.choice(loai)
        sc = rng.uniform(0.8, 1.15)
        if k == 'khoai':
            khoai_lang(c, px, py, 26 * sc, rng.uniform(-0.6, 0.6), rng)
        elif k == 'bi':
            trai_bi(c, px, py, 22 * sc, rng)
        elif k == 'khom':
            trai_khom(c, px, py, 20 * sc, rng)
        else:
            trai_dua(c, px, py, 20 * sc, rng, bo=rng.random() < 0.25)


# ------------------------------------------------------------------ ghe gỗ
def _than_ghe(c, x, y, w, h, cong):
    """Đường bao thân ghe: (x,y) là mép trên giữa, cong = độ vểnh mũi/lái."""
    c.move_to(x - w / 2, y - cong)
    c.curve_to(x - w / 4, y + 4, x + w / 4, y + 4, x + w / 2, y - cong * 0.8)
    # mũi: vát nhọn xuống sống ghe, đáy dài và phẳng
    c.curve_to(x + w * 0.44, y + h * 0.35, x + w * 0.36, y + h, x + w * 0.22, y + h)
    c.line_to(x - w * 0.24, y + h)
    c.curve_to(x - w * 0.38, y + h, x - w * 0.46, y + h * 0.35, x - w / 2, y - cong)
    c.close_path()


def ghe_go(c, x, y, w, h, rng, mau='#7a4a2a', cong=None, mat=True, mui=True, hang=True, so_van=6):
    """Ghe gỗ miền Tây: ván gỗ chạy theo thân, vân gỗ, nẹp mạn, mắt ghe đỏ trắng ở mũi,
    mui (mái che) và đống hàng. y là mép trên (mạn ghe) ở giữa."""
    cong = h * 0.55 if cong is None else cong
    base = rgb(mau)[:3]
    # bóng mui + mui phía sau
    if mui:
        mx, mw, mh = x + w * 0.12, w * 0.34, h * 1.25
        c.rectangle(mx - mw / 2 + 6, y - mh, 8, mh); c.rectangle(mx + mw / 2 - 14, y - mh, 8, mh)
        c.set_source_rgb(*_mix(base, (0, 0, 0), 0.35)); c.fill()
        c.move_to(mx - mw / 2 - 18, y - mh + 10)
        c.curve_to(mx - mw / 4, y - mh - 34, mx + mw / 4, y - mh - 34, mx + mw / 2 + 18, y - mh + 10)
        c.line_to(mx + mw / 2 + 18, y - mh + 30); c.curve_to(mx + mw / 4, y - mh - 10, mx - mw / 4, y - mh - 10, mx - mw / 2 - 18, y - mh + 30)
        c.close_path()
        g = cairo.LinearGradient(0, y - mh - 34, 0, y - mh + 30)
        g.add_color_stop_rgb(0, *_mix(rgb('#3f7f86')[:3], (1, 0.95, 0.85), 0.35)); g.add_color_stop_rgb(1, *rgb('#2c5c63')[:3])
        c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.1, 0.15, 0.15, 0.7); c.set_line_width(2); c.stroke()
        c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(1.5)
        for k in range(1, 9):
            px = mx - mw / 2 - 18 + k * (mw + 36) / 9
            c.move_to(px, y - mh - 20); c.line_to(px, y - mh + 22); c.stroke()
    if hang:
        dong_trai_cay(c, x - w * 0.42, y - h * 0.95, w * 0.5, h * 1.0, rng)
    # thân
    c.save(); _than_ghe(c, x, y, w, h, cong); c.clip()
    g = cairo.LinearGradient(0, y - cong, 0, y + h)
    g.add_color_stop_rgb(0, *_mix(base, (1, 0.85, 0.6), 0.25)); g.add_color_stop_rgb(0.5, *base)
    g.add_color_stop_rgb(1, *_mix(base, (0.1, 0.05, 0.03), 0.45))
    c.set_source(g); c.paint()
    # ván gỗ theo đường cong thân, mỗi ván một sắc
    for i in range(so_van):
        f0 = i / so_van; dy = h * f0
        sac = _mix(base, (0, 0, 0) if i % 2 else (1, 0.9, 0.7), rng.uniform(0.04, 0.14))
        c.move_to(x - w / 2 - 10, y - cong + dy); c.curve_to(x - w / 4, y + 4 + dy, x + w / 4, y + 4 + dy, x + w / 2 + 10, y - cong * 0.8 + dy)
        c.line_to(x + w / 2 + 10, y - cong * 0.8 + dy + h / so_van); c.curve_to(x + w / 4, y + 4 + dy + h / so_van, x - w / 4, y + 4 + dy + h / so_van, x - w / 2 - 10, y - cong + dy + h / so_van)
        c.close_path(); c.set_source_rgba(*sac, 0.55); c.fill()
        # đường ghép ván
        c.move_to(x - w / 2 - 10, y - cong + dy); c.curve_to(x - w / 4, y + 4 + dy, x + w / 4, y + 4 + dy, x + w / 2 + 10, y - cong * 0.8 + dy)
        c.set_source_rgba(0.18, 0.1, 0.05, 0.55); c.set_line_width(1.6); c.stroke()
        # vân gỗ
        c.set_line_width(0.9)
        for _ in range(int(w / 40)):
            sx = rng.uniform(x - w / 2, x + w / 2); L = rng.uniform(30, 110); yy = y + 4 + dy + rng.uniform(0.2, 0.8) * h / so_van
            c.move_to(sx, yy)
            for k in range(1, 6):
                c.line_to(sx + L * k / 5, yy + math.sin(k * 1.3 + sx) * 1.6)
            c.set_source_rgba(0.2, 0.1, 0.05, rng.uniform(0.15, 0.35)); c.stroke()
    # tối dần về phía nước
    g2 = cairo.LinearGradient(0, y + h * 0.55, 0, y + h)
    g2.add_color_stop_rgba(0, 0, 0, 0, 0); g2.add_color_stop_rgba(1, 0.05, 0.08, 0.1, 0.45)
    c.set_source(g2); c.paint()
    c.restore()
    # nẹp mạn sáng (nắng chiếu)
    c.move_to(x - w / 2, y - cong); c.curve_to(x - w / 4, y + 4, x + w / 4, y + 4, x + w / 2, y - cong * 0.8)
    c.set_source_rgb(*_mix(base, (1, 0.88, 0.65), 0.45)); c.set_line_width(max(5, h * 0.09)); c.stroke()
    c.move_to(x - w / 2, y - cong + 6); c.curve_to(x - w / 4, y + 10, x + w / 4, y + 10, x + w / 2, y - cong * 0.8 + 6)
    c.set_source_rgba(0.15, 0.08, 0.04, 0.6); c.set_line_width(2); c.stroke()
    _than_ghe(c, x, y, w, h, cong); c.set_source_rgba(0.15, 0.08, 0.04, 0.85); c.set_line_width(2.4); c.stroke()
    # mũi ghe sơn đỏ + mắt ghe
    if mat:
        mx_, my_ = x + w / 2 - w * 0.09, y - cong * 0.45 + h * 0.18
        c.save(); _than_ghe(c, x, y, w, h, cong); c.clip()
        c.rectangle(x + w / 2 - w * 0.17, y - cong - 5, w * 0.2, h * 0.6); c.set_source_rgb(*rgb('#b8322a')[:3]); c.fill()
        c.restore()
        ellipse(c, mx_, my_, h * 0.16, h * 0.1); c.set_source_rgb(1, 0.98, 0.94); c.fill_preserve()
        c.set_source_rgb(0.1, 0.07, 0.05); c.set_line_width(2); c.stroke()
        ellipse(c, mx_ + 2, my_, h * 0.07, h * 0.08); c.set_source_rgb(0.1, 0.07, 0.05); c.fill()


def xuong_nho(c, x, y, w, h, rng, mau='#8a5a33'):
    """Xuồng ba lá nhỏ (cho nhân vật ngồi chèo)."""
    ghe_go(c, x, y, w, h, rng, mau=mau, cong=h * 0.45, mat=False, mui=False, hang=False, so_van=3)


def mai_cheo(c, x, y, L, ang, mau='#8a5a33'):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.move_to(0, 0); c.line_to(L * 0.72, 0); c.set_source_rgb(*rgb(mau)[:3]); c.set_line_width(7); c.stroke()
    rrect(c, L * 0.7, -12, L * 0.32, 24, 10); c.fill_preserve(); c.set_source_rgba(0.2, 0.1, 0.05, 0.7); c.set_line_width(2); c.stroke()
    c.restore()


# ------------------------------------------------------------------ cây bẹo
def cay_beo(c, x, y_chan, cao, rng, treo=('khom', 'bi', 'dua', 'khom', 'dua')):
    """Cây bẹo: sào tre có đốt, ngọn lá tre, treo mẫu hàng bằng dây."""
    top = y_chan - cao
    for side in (-1, 1):
        for k in range(5):
            a = -math.pi / 2 + side * (0.4 + k * 0.18)
            c.move_to(x, top + 30 + k * 10)
            c.curve_to(x + math.cos(a) * 40, top + 20 + math.sin(a) * 50, x + math.cos(a) * 80, top + 30 + math.sin(a) * 70,
                       x + math.cos(a) * 120, top + 60 + math.sin(a) * 40)
            c.set_source_rgba(*rgb('#6fa04a')[:3], 0.95); c.set_line_width(4); c.stroke()
            ex, ey = x + math.cos(a) * 120, top + 60 + math.sin(a) * 40
            c.save(); c.translate(ex, ey); c.rotate(a + side * 0.6)
            ellipse(c, 10, 0, 20, 5); c.set_source_rgb(*rgb('#7cb352')[:3]); c.fill(); c.restore()
    g = cairo.LinearGradient(x - 9, 0, x + 9, 0)
    g.add_color_stop_rgb(0, *rgb('#6f8c3c')[:3]); g.add_color_stop_rgb(0.65, *rgb('#c2cf7a')[:3]); g.add_color_stop_rgb(1, *rgb('#55722e')[:3])
    c.rectangle(x - 9, top, 18, cao); c.set_source(g); c.fill()
    c.set_source_rgba(0.25, 0.3, 0.1, 0.7); c.set_line_width(2.5)
    for k in range(1, int(cao / 90) + 1):
        c.move_to(x - 10, top + k * 90); c.line_to(x + 10, top + k * 90); c.stroke()
    for i, loai in enumerate(treo):
        side = -1 if i % 2 == 0 else 1
        ty = top + 110 + i * 70
        hx = x + side * (38 + 10 * (i % 3))
        c.move_to(x, ty - 30); c.line_to(hx, ty - 14); c.set_source_rgba(0.35, 0.25, 0.12, 0.9); c.set_line_width(2); c.stroke()
        if loai == 'khom':
            trai_khom(c, hx, ty + 12, 26, rng)
        elif loai == 'bi':
            trai_bi(c, hx, ty + 14, 26, rng)
        else:
            for dx in (-14, 14):
                trai_dua(c, hx + dx, ty + 18, 18, rng, bo=dx > 0 and i == 2)


# ------------------------------------------------------------------ nhà ven sông, cây
def hang_nha(c, x0, x1, y_nuoc, rng, cao=(110, 190), so=None):
    """Dãy nhà sàn ven sông: vách ván, cửa sổ, mái tôn/ngói, mái che bạt màu, cột sàn trên nước."""
    x = x0
    mau_vach = ['#c9a77c', '#b89068', '#d8c3a0', '#a98a6a', '#cdb28a']
    mau_mai = ['#8a5a44', '#6b7d86', '#a1583f', '#7a6a5a', '#5f8a8f']
    mau_bat = ['#3f7fbf', '#c0463f', '#e0a43a', '#3f9a7a']
    while x < x1:
        w = rng.uniform(110, 190); h = rng.uniform(*cao); san = rng.uniform(20, 38)
        yb = y_nuoc - san
        # cột sàn
        c.set_source_rgb(*rgb('#5a4330')[:3])
        for k in range(4):
            c.rectangle(x + 8 + k * (w - 20) / 3, yb, 5, san + 6); c.fill()
        # vách
        mv = rgb(rng.choice(mau_vach))[:3]
        g = cairo.LinearGradient(x, 0, x + w, 0)
        g.add_color_stop_rgb(0, *_mix(mv, (0.2, 0.12, 0.08), 0.25)); g.add_color_stop_rgb(1, *_mix(mv, (1, 0.92, 0.75), 0.2))
        c.rectangle(x, yb - h, w, h); c.set_source(g); c.fill()
        c.set_source_rgba(0.3, 0.2, 0.12, 0.35); c.set_line_width(1)
        for k in range(int(w / 9)):
            c.move_to(x + k * 9, yb - h); c.line_to(x + k * 9, yb); c.stroke()
        # cửa sổ / cửa
        for k in range(int(w / 60)):
            wx = x + 18 + k * 60; wy = yb - h * 0.62
            c.rectangle(wx, wy, 30, 34); c.set_source_rgb(*rgb('#3a2a20')[:3]); c.fill()
            c.rectangle(wx - 6, wy, 6, 34); c.rectangle(wx + 30, wy, 6, 34); c.set_source_rgb(*_mix(mv, (0.3, 0.5, 0.5), 0.5)); c.fill()
        kieu = rng.random()
        if kieu < 0.4:   # nhà 2 tầng có ban công lan can
            yb2 = yb - h * 0.5
            c.rectangle(x - 6, yb2 - 6, w + 12, 10); c.set_source_rgb(*_mix(mv, (0.2, 0.1, 0.05), 0.45)); c.fill()
            c.set_source_rgba(0.95, 0.92, 0.85, 0.9); c.set_line_width(2)
            c.move_to(x - 4, yb2 - 26); c.line_to(x + w + 4, yb2 - 26); c.stroke()
            for k in range(int(w / 10) + 1):
                c.move_to(x - 4 + k * 10, yb2 - 26); c.line_to(x - 4 + k * 10, yb2 - 6); c.stroke()
            # chậu cây, quần áo phơi
            for k in range(rng.randint(1, 3)):
                px = x + rng.uniform(10, w - 20)
                khoi_tron(c, px, yb2 - 34, 10, 9, rng.choice(['#5f9a4a', '#d0574a', '#e8b03a']), vien=False)
        # mái
        mm = rgb(rng.choice(mau_mai))[:3]
        if kieu > 0.78:   # mái tôn bằng (mái chái)
            c.move_to(x - 16, yb - h + 4); c.line_to(x + w + 16, yb - h - 28); c.line_to(x + w + 16, yb - h - 18); c.line_to(x - 16, yb - h + 14)
        else:
            c.move_to(x - 14, yb - h + 6); c.line_to(x + w * 0.5, yb - h - h * 0.38); c.line_to(x + w + 14, yb - h + 6)
        c.close_path()
        g = cairo.LinearGradient(x, yb - h - h * 0.38, x + w, yb - h)
        g.add_color_stop_rgb(0, *_mix(mm, (1, 0.9, 0.75), 0.3)); g.add_color_stop_rgb(1, *_mix(mm, (0, 0, 0), 0.25))
        c.set_source(g); c.fill()
        c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(1.2)
        for k in range(int(w / 12)):
            px = x - 14 + k * 12
            c.move_to(px, yb - h + 6); c.line_to(x + w * 0.5 + (px - x - w * 0.5) * 0.2, yb - h - h * 0.3); c.stroke()
        # vết rỉ trên mái
        for k in range(rng.randint(2, 6)):
            rx_ = x + rng.uniform(0, w); ry_ = yb - h - rng.uniform(-4, h * 0.25)
            ellipse(c, rx_, ry_, rng.uniform(4, 12), rng.uniform(2, 5)); c.set_source_rgba(0.45, 0.22, 0.1, 0.35); c.fill()
        # dây phơi quần áo
        if rng.random() < 0.45:
            dy_ = yb - h * 0.2
            c.move_to(x + 6, dy_); c.curve_to(x + w * 0.3, dy_ + 8, x + w * 0.7, dy_ + 8, x + w - 6, dy_)
            c.set_source_rgba(0.2, 0.15, 0.1, 0.8); c.set_line_width(1.2); c.stroke()
            for k in range(rng.randint(2, 5)):
                qx = x + 14 + k * (w - 28) / 5
                rrect(c, qx, dy_ + 4, rng.uniform(10, 18), rng.uniform(16, 26), 2)
                c.set_source_rgb(*rgb(rng.choice(['#e06b5a', '#f2d06b', '#6aa3d8', '#ffffff', '#8bc48a']))[:3]); c.fill()
        # mái che bạt
        if rng.random() < 0.65:
            mb = rgb(rng.choice(mau_bat))[:3]
            c.move_to(x + 4, yb - h * 0.42); c.line_to(x + w - 4, yb - h * 0.42); c.line_to(x + w + 18, yb - h * 0.25); c.line_to(x - 14, yb - h * 0.25)
            c.close_path(); c.set_source_rgb(*mb); c.fill()
            c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(2)
            for k in range(int(w / 22)):
                c.move_to(x + 4 + k * 22, yb - h * 0.42); c.line_to(x - 14 + k * 23, yb - h * 0.25); c.stroke()
        x += w + rng.uniform(-10, 24)


def hang_cay(c, x0, x1, y, rng, cao=(140, 260)):
    """Tán cây và dừa phía sau nhà (bóng mờ, sẽ được phủ sương theo độ sâu)."""
    x = x0
    while x < x1:
        if rng.random() < 0.45:
            h = rng.uniform(*cao); lean = rng.uniform(-0.25, 0.25)
            c.move_to(x, y); c.curve_to(x + lean * h * 0.3, y - h * 0.5, x + lean * h * 0.6, y - h * 0.8, x + lean * h, y - h)
            c.set_source_rgb(*rgb('#6b5a3e')[:3]); c.set_line_width(7); c.stroke()
            tx, ty = x + lean * h, y - h
            for k in range(8):
                a = k * math.pi / 4 + rng.uniform(-0.2, 0.2)
                c.move_to(tx, ty); c.curve_to(tx + math.cos(a) * 40, ty + math.sin(a) * 20 - 20, tx + math.cos(a) * 80, ty + math.sin(a) * 40,
                                               tx + math.cos(a) * 95, ty + math.sin(a) * 60 + 25)
                c.set_source_rgb(*rgb('#4f7a3c')[:3]); c.set_line_width(9); c.stroke()
            x += rng.uniform(40, 90)
        else:
            r = rng.uniform(45, 90)
            for k in range(5):
                khoi_tron(c, x + rng.uniform(-r, r) * 0.6, y - r * 0.8 - rng.uniform(0, r * 0.8), r * rng.uniform(0.6, 1), r * rng.uniform(0.55, 0.85),
                          rng.choice(['#5f8f4a', '#6e9a50', '#557f42']), vien=False, sang=0.35, toi=0.3)
            x += r * 1.4


def luc_binh(c, x, y, s, rng, hoa=True):
    """Cụm lục bình trôi: lá tròn bóng xanh, cuống phồng, chùm hoa tím nhạt."""
    for k in range(9):
        a = rng.uniform(-math.pi, 0); d = rng.uniform(0.2, 1.0) * s
        lx, ly = x + math.cos(a) * d * 1.3, y + math.sin(a) * d * 0.45
        c.save(); c.translate(lx, ly); c.rotate(rng.uniform(-0.6, 0.6))
        khoi_tron(c, 0, 0, s * rng.uniform(0.32, 0.46), s * rng.uniform(0.22, 0.32),
                  rng.choice(['#4f8f3f', '#5e9e46', '#467f3a']), vien=False, sang=0.5, toi=0.4)
        c.set_source_rgba(0.2, 0.35, 0.15, 0.6); c.set_line_width(max(1, s * 0.02))
        c.move_to(-s * 0.3, 0); c.line_to(s * 0.3, 0); c.stroke()
        c.restore()
    if hoa:
        for k in range(rng.randint(1, 3)):
            hx = x + rng.uniform(-0.5, 0.5) * s; hy = y - s * rng.uniform(0.4, 0.7)
            c.move_to(hx, y - s * 0.1); c.line_to(hx, hy); c.set_source_rgb(*rgb('#5f8f3a')[:3]); c.set_line_width(max(2, s * 0.05)); c.stroke()
            for j in range(6):
                khoi_tron(c, hx + rng.uniform(-0.12, 0.12) * s, hy - j * s * 0.07, s * 0.08, s * 0.06, '#b99ad6', vien=False, sang=0.6, toi=0.2)
