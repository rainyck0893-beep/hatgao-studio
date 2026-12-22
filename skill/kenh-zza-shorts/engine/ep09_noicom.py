"""Tập 9 – Hạt Gạo lạc vào nồi cơm điện (22/12, Duet, làm lại từ đầu). 30 giây.
Nối Tập 7: còn dính kẹo dừa đầy người → đi tìm chỗ tắm → tưởng nồi cơm điện là bồn tắm nước ấm → LẦN 1 nhảy, dính vào thành nồi rồi tuột;
LẦN 2 ngồi trúng nút mở nắp, bị hất văng; LẦN 3 lao vô được, tắm sướng quá vươn vai đụng nắp → nắp sập, cần NẤU gạt xuống →
20 phút sau Hạt Nếp mở nắp: gạo đã nở thành CƠM. Cú đuôi: Hạt Nếp nếm thử, chê lạt, chạy đi kiếm MUỐI (gợi Tập 10 Hạt Muối), nắp sập lần nữa (nối khung đầu)."""
import math, random
import numpy as np, cv2
import cairocffi as cairo
from core import ease, lerp, rgb, H
from fx import pop_text, caption_pop, back
from nang_cap import INK, gao2, nep2, bot, hau_ky, ve_chu_len, mat2, non_la, _el, _chi
from ep08_noel import proj
import boi_canh as BC, anh_sang as AS

CX, RIM, BASE, RW = 610, 1180, 1562, 205        # nồi: tâm, miệng, đáy, nửa bề rộng miệng
HX = CX + RW                                     # bản lề nắp (bên phải)
GS, GY = 185, 1427                               # Hạt Gạo: cỡ, tâm thân khi đứng
NS, NY = 180, 1434                               # Hạt Nếp
YT, YS = RIM - 88, RIM - 50                                    # tâm Hạt Gạo khi ngâm trong nồi
SUN = (200, 560)
T_NAP2, T_TOM, T_SAP, T_TING, T_MO, T_SAP2 = 8.7, 12.35, 14.75, 19.0, 21.2, 28.7


# ---------------------------------------------------------------- bối cảnh: gian bếp buổi sáng
def _tuong(c):
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.rectangle(-170, 0, 1420, 1400); c.rectangle(30, 330, 360, 460)
    g = cairo.LinearGradient(-170, 300, 1250, 1100)
    g.add_color_stop_rgba(0, *rgb('#6fb6ad')); g.add_color_stop_rgba(0.45, *rgb('#4d9a95')); g.add_color_stop_rgba(1, *rgb('#2f6f74'))
    c.set_source(g); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    rng = random.Random(9)
    for _ in range(70):                              # vết sơn cũ
        _el(c, rng.uniform(-160, 1240), rng.uniform(0, 960), rng.uniform(20, 90), rng.uniform(8, 30))
        c.set_source_rgba(*rgb(rng.choice(['#8accc2', '#2c6a6c'])), ) if False else c.set_source_rgba(*(rgb(rng.choice(['#8accc2', '#2c6a6c']))[:3]), 0.10); c.fill()
    for j, y in enumerate(range(985, 1400, 74)):     # gạch men trắng ngà
        for x in range(-180 + 37 * (j % 2), 1260, 74):
            c.rectangle(x + 2, y + 2, 70, 70); c.set_source_rgba(*rgb(rng.choice(['#e8e0cc', '#ddd3bb', '#efe8d6', '#d3cbb4']))); c.fill()
            if rng.random() < 0.16:                  # gạch hoa
                for k in range(4):
                    a = k * math.pi / 2 + math.pi / 4; _el(c, x + 37 + 13 * math.cos(a), y + 37 + 13 * math.sin(a), 10, 10)
                    c.set_source_rgba(*rgb('#3b7fa0')); c.fill()
                _el(c, x + 37, y + 37, 6, 6); c.set_source_rgba(*rgb('#e8a83a')); c.fill()
    c.rectangle(-170, 968, 1420, 18); c.set_source_rgba(*rgb('#8a5a33')); c.fill()
    # cửa sổ gỗ + song
    go, dam = rgb('#9a6337'), rgb('#5e3a1e')
    for (x, y, w, h) in ((12, 312, 396, 22), (12, 780, 396, 26), (12, 312, 22, 480), (386, 312, 22, 480)):
        c.rectangle(x, y, w, h); c.set_source_rgba(*go); c.fill_preserve(); c.set_source_rgba(*dam); c.set_line_width(3); c.stroke()
    for x in (105, 185, 265, 345):
        c.rectangle(x - 5, 334, 10, 446); c.set_source_rgba(*go); c.fill()
    c.rectangle(-10, 806, 440, 20); c.set_source_rgba(*rgb('#7a4a28')); c.fill()
    for i, x in enumerate((60, 330)):                # chậu hành trên bệ cửa
        c.move_to(x - 34, 746); c.line_to(x + 34, 746); c.line_to(x + 25, 806); c.line_to(x - 25, 806); c.close_path()
        c.set_source_rgba(*rgb('#c8653a')); c.fill_preserve(); c.set_source_rgba(*dam); c.stroke()
        for k in range(9):
            a = rng.uniform(-0.5, 0.5); L = rng.uniform(60, 120)
            c.move_to(x + rng.uniform(-22, 22), 748); c.curve_to(x + a * 20, 748 - L * 0.5, x + a * 50, 748 - L * 0.8, x + a * 100, 748 - L)
            c.set_source_rgba(*rgb(rng.choice(['#5f9f3a', '#7dbb4a', '#478a34']))); c.set_line_width(7); c.stroke()
    # kệ gỗ + hũ, treo vá, rổ
    for y in (560, 800):
        c.rectangle(560, y, 640, 22); c.set_source_rgba(*rgb('#8a5a33')); c.fill()
        c.rectangle(560, y + 22, 640, 10); c.set_source_rgba(0.1, 0.12, 0.12, 0.35); c.fill()
    for x, y, w, h, m, n in ((600, 560, 84, 120, '#d9a441', '#8a4b2a'), (706, 560, 70, 90, '#c94f3d', '#6d2a22'), (800, 560, 100, 140, '#e9dcc0', '#8a5a33'),
                             (930, 560, 76, 104, '#7fae58', '#3f6a35'), (1030, 560, 90, 126, '#c9793a', '#6b3a1c'),
                             (620, 800, 96, 100, '#e7ddcb', '#4a77a8'), (744, 800, 72, 130, '#a9432f', '#5a231a'), (842, 800, 96, 88, '#e0b45a', '#8a5a33')):
        g = cairo.LinearGradient(x, 0, x + w, 0); r0 = rgb(m)
        g.add_color_stop_rgba(0, *[min(1, v * 1.12) for v in r0[:3]], 1); g.add_color_stop_rgba(1, *[v * 0.72 for v in r0[:3]], 1)
        c.move_to(x + 8, y - h); c.curve_to(x - 6, y - h * 0.7, x - 4, y, x + 6, y); c.line_to(x + w - 6, y); c.curve_to(x + w + 4, y, x + w + 6, y - h * 0.7, x + w - 8, y - h)
        c.close_path(); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(3); c.stroke()
        c.rectangle(x + 4, y - h - 18, w - 8, 20); c.set_source_rgba(*rgb(n)); c.fill()
    for i, x in enumerate((980, 1050, 1120)):        # vá, chảo treo
        c.move_to(x, 832); c.line_to(x, 905); c.set_source_rgba(*rgb('#5b4a3c')); c.set_line_width(9); c.stroke()
        _el(c, x, 925, 26 + 4 * i, 26 + 4 * i); c.set_source_rgba(*rgb('#4c4f55')); c.fill_preserve(); c.set_source_rgba(0.15, 0.15, 0.17, 1); c.set_line_width(3); c.stroke()
        _el(c, x - 8, 917, 8, 8); c.set_source_rgba(1, 1, 1, 0.35); c.fill()


def _do_ban(c):
    """Đồ đặt cuối bàn: bình thủy, chai nước mắm, rổ trứng – hơi nhoè."""
    c.save()
    g = cairo.LinearGradient(985, 0, 1115, 0); g.add_color_stop_rgba(0, *rgb('#f08a9a')); g.add_color_stop_rgba(1, *rgb('#a83f56'))
    c.rectangle(985, 1090, 130, 270); c.set_source(g); c.fill()
    c.move_to(995, 1090); c.line_to(1105, 1090); c.line_to(1080, 1030); c.line_to(1020, 1030); c.close_path(); c.set_source_rgba(*rgb('#d9dde0')); c.fill()
    for k in range(3):
        _el(c, 1050 + 18 * math.cos(k * 2.1), 1220 + 18 * math.sin(k * 2.1), 17, 17); c.set_source_rgba(1, 0.93, 0.6, 1); c.fill()
    c.move_to(-60, 1360); c.line_to(-60, 1180); c.curve_to(-60, 1140, -35, 1140, -35, 1090); c.line_to(-5, 1090); c.curve_to(-5, 1140, 20, 1140, 20, 1180); c.line_to(20, 1360); c.close_path()
    g = cairo.LinearGradient(-60, 0, 20, 0); g.add_color_stop_rgba(0, *rgb('#b05a1e')); g.add_color_stop_rgba(1, *rgb('#5a260c')); c.set_source(g); c.fill()
    c.rectangle(-58, 1220, 76, 80); c.set_source_rgba(*rgb('#f3e3b8')); c.fill()
    c.rectangle(-38, 1072, 36, 24); c.set_source_rgba(*rgb('#c0392b')); c.fill()
    for i, x in enumerate((95, 150, 205, 122, 178)):
        _el(c, x, 1305 - 34 * (i > 2), 32, 40); c.set_source_rgba(*rgb('#f0d3ae' if i % 2 else '#e8bd92')); c.fill_preserve(); c.set_source_rgba(*INK, 0.7); c.set_line_width(2.5); c.stroke()
    c.move_to(50, 1300); c.line_to(250, 1300); c.line_to(225, 1365); c.line_to(75, 1365); c.close_path(); c.set_source_rgba(*rgb('#b98a4a')); c.fill()
    for k in range(9):
        c.move_to(55 + 23 * k, 1302); c.line_to(76 + 18 * k, 1364); c.set_source_rgba(*rgb('#7d5a2a')); c.set_line_width(4); c.stroke()
    c.restore()


def _ban(c):
    c.rectangle(-170, 1355, 1420, 330); g = cairo.LinearGradient(0, 1355, 0, 1685)
    g.add_color_stop_rgba(0, *rgb('#a9692f')); g.add_color_stop_rgba(0.5, *rgb('#c98642')); g.add_color_stop_rgba(1, *rgb('#b87437')); c.set_source(g); c.fill()
    rng = random.Random(5)
    for x in range(-900, 2000, 190):                 # ván gỗ theo phối cảnh
        c.move_to(540 + (x - 540) * 0.72, 1355); c.line_to(540 + (x - 540) * 1.12, 1685); c.set_source_rgba(0.28, 0.14, 0.05, 0.55); c.set_line_width(4); c.stroke()
    for _ in range(80):
        y = rng.uniform(1362, 1680); x = rng.uniform(-160, 1240); L = rng.uniform(20, 90)
        c.move_to(x, y); c.line_to(x + (x - 540) * 0.08, y + L * 0.4); c.set_source_rgba(0.3, 0.15, 0.05, 0.22); c.set_line_width(rng.uniform(2, 5)); c.stroke()
    # nắng cửa sổ hắt trên bàn
    for i in range(4):
        x = 60 + i * 95; c.move_to(x, 1360); c.line_to(x + 70, 1360); c.line_to(x + 150, 1680); c.line_to(x + 60, 1680); c.close_path()
        c.set_source_rgba(1, 0.88, 0.55, 0.22); c.fill()
    c.rectangle(-170, 1685, 1420, 44); c.set_source_rgba(*rgb('#8a4f22')); c.fill()
    c.rectangle(-170, 1685, 1420, 6); c.set_source_rgba(*rgb('#e0a662')); c.fill()
    c.rectangle(-170, 1729, 1420, H - 1729); g = cairo.LinearGradient(0, 1729, 0, H)
    g.add_color_stop_rgba(0, *rgb('#3d2413')); g.add_color_stop_rgba(1, *rgb('#6b4124')); c.set_source(g); c.fill()
    for x in range(-160, 1250, 235):
        c.rectangle(x, 1765, 205, 200); c.set_source_rgba(0.55, 0.34, 0.18, 0.6); c.fill()


def _truoc(c):
    """Tiền cảnh nhoè: chén, đũa góc trái; ớt, lá góc phải."""
    c.move_to(-160, 1700); c.curve_to(-150, 1900, 170, 1900, 185, 1700); c.close_path(); c.set_source_rgba(*rgb('#f0ece0')); c.fill()
    c.move_to(-150, 1745); c.curve_to(-60, 1770, 80, 1770, 172, 1745); c.set_source_rgba(*rgb('#3b6fb6')); c.set_line_width(14); c.stroke()
    for d in (0, 34):
        c.move_to(20 + d, 1705); c.line_to(235 + d, 1652 + d * 0.4); c.set_source_rgba(*rgb('#7a3f1c')); c.set_line_width(15); c.stroke()
    for x, y, a in ((1010, 1790, -0.3), (1100, 1740, -0.7)):
        c.save(); c.translate(x, y); c.rotate(a); c.move_to(-90, 0); c.curve_to(-60, -45, 60, -40, 100, 10); c.curve_to(50, 30, -50, 45, -90, 0)
        c.set_source_rgba(*rgb('#d2342a')); c.fill(); c.move_to(-90, 0); c.line_to(-130, -22); c.set_source_rgba(*rgb('#4c8a35')); c.set_line_width(13); c.stroke(); c.restore()


def _vuon(c):
    """Vườn cau, chuối ngoài cửa sổ."""
    import nen_chi_tiet as N
    c.rectangle(-170, 660, 1420, 300); c.set_source_rgba(*rgb('#9cc46a')); c.fill()
    c.save(); c.scale(0.6, 0.6); N.hang_cay(c, -280, 1100, 1130, random.Random(3), cao=(260, 420)); c.restore()


_C = {}


def canh():
    if 'b' not in _C:
        cu = AS.Lop.mau_suong; AS.Lop.mau_suong = AS._hex('#cfe3d6')
        _C['b'] = AS.Canh(AS.troi(mat_troi=SUN, chan_troi=900, bang_mau='trua', seed=4),
                          lop=[AS.Lop(_vuon, z=5, mo=2.0, chat_lieu=0.3), AS.Lop(_tuong, z=1.9, mo=1.6, suong=0.04, chat_lieu=0.7), AS.Lop(_ban, z=1.0, mo=0, chat_lieu=0.8),
                               AS.Lop(_do_ban, z=1.2, mo=2.2, suong=0.0, chat_lieu=0.3)],
                          truoc=[AS.Lop(_truoc, z=0.62)], chan_troi=900, mat_troi=SUN, nuoc=False, hao_quang=0.22, bao_hoa=1.12, toi_vien=0.3)
        AS.Lop.mau_suong = cu
        # đồ cuối bàn vẽ trước mặt bàn vì z lớn hơn → đưa lên sau bàn
        l = _C['b'].lop; _C['b'].lop = [l[0], l[1], l[3], l[2]] if l[2].z <= l[3].z else [l[0], l[1], l[2], l[3]]
    return _C['b']


# ---------------------------------------------------------------- nồi cơm điện
def _vom(c, dx=0.0):
    """Đường vòm kính theo toạ độ bản lề (0, 0)."""
    c.move_to(-404 - dx, 2); c.curve_to(-412 - dx, -185, -325, -292 - dx, -205, -292 - dx)
    c.curve_to(-85, -292 - dx, 2 + dx, -185, -6 + dx, 2); c.close_path()


def noi_sau(c, nuoc, t):
    _el(c, CX, RIM, RW, 40); c.set_source_rgba(0.2, 0.2, 0.23, 1); c.fill()
    _el(c, CX, RIM + 5, RW - 16, 31); c.set_source_rgba(0.42, 0.44, 0.48, 1); c.fill()
    if nuoc > 0:
        _el(c, CX, RIM + 9, RW - 22, 25)
        g = cairo.LinearGradient(CX - 180, 0, CX + 180, 0); g.add_color_stop_rgba(0, 0.72, 0.93, 0.97, 1); g.add_color_stop_rgba(1, 0.36, 0.7, 0.82, 1)
        c.set_source(g); c.fill()


def noi_truoc(c, t, den, rung, vet=0.0):
    dx = rung * math.sin(t * 62)
    c.save(); c.translate(dx, 0)
    for x in (-150, 150):
        c.rectangle(CX + x - 26, BASE - 12, 52, 18); c.set_source_rgba(0.16, 0.13, 0.13, 1); c.fill()
    def than():
        c.move_to(CX - RW, RIM); c.curve_to(CX - RW - 40, RIM + 110, CX - RW - 34, BASE - 60, CX - RW + 14, BASE - 6)
        c.curve_to(CX - 90, BASE + 4, CX + 90, BASE + 4, CX + RW - 14, BASE - 6)
        c.curve_to(CX + RW + 34, BASE - 60, CX + RW + 40, RIM + 110, CX + RW, RIM)
        c.curve_to(CX + RW - 10, RIM + 52, CX - RW + 10, RIM + 52, CX - RW, RIM); c.close_path()
    than(); g = cairo.LinearGradient(CX - RW - 30, 0, CX + RW + 30, 0)
    for k, m in ((0, '#f4685a'), (0.25, '#ea4f43'), (0.7, '#cc3631'), (1, '#8f2024')):
        g.add_color_stop_rgba(k, *rgb(m))
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    c.move_to(CX - RW - 60, BASE - 74); c.curve_to(CX - 80, BASE - 58, CX + 80, BASE - 58, CX + RW + 60, BASE - 74); c.line_to(CX + RW + 60, BASE + 20); c.line_to(CX - RW - 60, BASE + 20)
    c.close_path(); c.set_source_rgba(1, 0.95, 0.86, 1); c.fill()                      # chân nồi màu kem
    _el(c, CX - 165, RIM + 150, 20, 95); c.set_source_rgba(1, 1, 1, 0.3); c.fill()     # vệt bóng
    for hx, hy, s in ((CX - 118, RIM + 118, 1.0), (CX + 138, RIM + 150, 0.8), (CX + 88, RIM + 92, 0.5)):   # hoa mai
        for k in range(5):
            a = k * 1.2566 - 0.3; _el(c, hx + 19 * s * math.cos(a), hy + 19 * s * math.sin(a), 13 * s, 13 * s); c.set_source_rgba(1, 0.86, 0.36, 1); c.fill()
        _el(c, hx, hy, 8 * s, 8 * s); c.set_source_rgba(0.75, 0.3, 0.1, 1); c.fill()
    if vet > 0:                                                                        # vệt kẹo Hạt Gạo để lại lúc tuột
        c.move_to(CX - RW - 6, RIM + 92); c.curve_to(CX - RW - 20, RIM + 160, CX - RW - 6, RIM + 230, CX - RW + 2, RIM + 92 + 220 * vet)
        c.set_source_rgba(0.5, 0.27, 0.1, 0.8); c.set_line_width(46); c.set_line_cap(1); c.stroke()
    c.restore()
    than(); c.set_source_rgba(*INK, 1); c.set_line_width(5); c.stroke()
    # viền miệng nồi
    c.move_to(CX - RW, RIM); c.curve_to(CX - RW + 10, RIM + 52, CX + RW - 10, RIM + 52, CX + RW, RIM)
    c.set_source_rgba(*INK, 1); c.set_line_width(22); c.stroke_preserve(); c.set_source_rgba(0.93, 0.93, 0.92, 1); c.set_line_width(13); c.stroke()
    # bảng điều khiển: đèn NẤU / HÂM + cần gạt
    px, py = CX, RIM + 232
    c.save(); c.translate(px, py)
    for q, m in ((4, (0.25, 0.08, 0.06, 0.35)), (0, (1, 0.97, 0.9, 1))):
        c.new_sub_path(); r = 26
        for (ax, ay, a0) in ((92 - r, -66 + r, -90), (92 - r, 66 - r, 0), (-92 + r, 66 - r, 90), (-92 + r, -66 + r, 180)):
            c.arc(ax + q, ay + q * 1.5, r, math.radians(a0), math.radians(a0 + 90))
        c.close_path(); c.set_source_rgba(*m); c.fill_preserve(); c.set_source_rgba(*INK, 1 if q == 0 else 0); c.set_line_width(3.5); c.stroke()
    c.select_font_face('Montserrat', 0, 1); c.set_font_size(25)
    for x, ten, mau, on in ((-48, 'NẤU', (1, 0.16, 0.1), den == 1), (48, 'HÂM', (1, 0.72, 0.1), den == 2)):
        if on:
            g = cairo.RadialGradient(x, -34, 4, x, -34, 70 + 8 * math.sin(t * 9)); g.add_color_stop_rgba(0, *mau, 0.75); g.add_color_stop_rgba(1, *mau, 0)
            _el(c, x, -34, 80, 80); c.set_source(g); c.fill()
        _el(c, x, -34, 15, 15); c.set_source_rgba(*(mau if on else (0.5, 0.42, 0.38)), 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(3); c.stroke()
        _el(c, x - 4, -39, 5, 4); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
        w = c.text_extents(ten)[4]; c.move_to(x - w / 2, 10); c.set_source_rgba(0.4, 0.15, 0.1, 1); c.show_text(ten); c.new_path()
    c.rectangle(-9, 18, 18, 42); c.set_source_rgba(0.3, 0.22, 0.2, 1); c.fill()
    ky = 48 if den == 1 else 24
    _el(c, 0, ky, 25, 13); c.set_source_rgba(0.16, 0.14, 0.15, 1); c.fill(); _el(c, -5, ky - 4, 12, 4); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    c.restore()
    # nút mở nắp (mép trái)
    c.save(); c.translate(CX - RW - 8, RIM + 22); c.rotate(-0.25)
    _el(c, 0, 0, 38, 17); c.set_source_rgba(1, 0.83, 0.3, 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(4); c.stroke()
    _el(c, -6, -5, 18, 5); c.set_source_rgba(1, 1, 1, 0.6); c.fill(); c.restore()
    c.restore()


def nap(c, mo, t, rung, mu=0.0):
    """Nắp vòm kính. mo 0 đóng .. 1 mở; mu: hơi nước đọng."""
    c.save(); c.translate(HX + rung * math.sin(t * 62), RIM - 2 - abs(rung) * 0.9 * abs(math.sin(t * 41)) * (mo < 0.05)); c.rotate(1.72 * mo)
    _vom(c); g = cairo.LinearGradient(-400, -200, 0, 0)
    g.add_color_stop_rgba(0, 0.86, 0.97, 1, 0.30 + 0.5 * mu); g.add_color_stop_rgba(1, 0.65, 0.85, 0.92, 0.22 + 0.55 * mu)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.24, 0.36, 0.4, 0.95); c.set_line_width(5); c.stroke()
    c.move_to(-370, -75); c.curve_to(-362, -165, -325, -225, -275, -255); c.set_source_rgba(1, 1, 1, 0.85); c.set_line_width(15); c.set_line_cap(1); c.stroke()
    c.move_to(-376, -26); c.line_to(-374, -36); c.stroke()
    c.move_to(-48, -85); c.curve_to(-56, -145, -80, -195, -115, -225); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(9); c.stroke()
    c.rectangle(-222, -311, 34, 22); c.set_source_rgba(0.16, 0.14, 0.15, 1); c.fill()
    _el(c, -205, -321, 34, 16); c.set_source_rgba(0.9, 0.3, 0.26, 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(4); c.stroke()
    c.move_to(-410, 0); c.line_to(0, 0); c.set_source_rgba(*INK, 1); c.set_line_width(24); c.stroke_preserve(); c.set_source_rgba(0.95, 0.95, 0.94, 1); c.set_line_width(15); c.stroke()
    c.restore()


def hoi(c, x, y, t, a=0.6, n=7, cao=330, rong=70, co=60):
    """Hơi nước mềm: cụm khói tròn bay lên, nở dần, tan."""
    for i in range(n):
        ph = (t * 0.55 + i / n) % 1; r = co * (0.4 + 1.1 * ph)
        xx = x + rong * math.sin(i * 2.4 + t * 1.3) * (0.3 + ph); yy = y - cao * ph
        g = cairo.RadialGradient(xx, yy, r * 0.1, xx, yy, r); al = a * math.sin(math.pi * min(1, ph * 1.15)) ** 1.2
        g.add_color_stop_rgba(0, 1, 1, 1, al); g.add_color_stop_rgba(0.6, 1, 1, 1, al * 0.55); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        _el(c, xx, yy, r, r); c.set_source(g); c.fill()


def bong_bong(c, t, a=1.0, n=10):
    for i in range(n):
        ph = (t * 0.7 + i * 0.37) % 1; x = CX + 165 * math.sin(i * 1.9); y = RIM + 6 - 150 * ph * (0.5 + 0.5 * (i % 3) / 2); r = 7 + 9 * ((i * 0.53) % 1)
        _el(c, x + 8 * math.sin(t * 4 + i), y, r, r); c.set_source_rgba(0.85, 0.97, 1, 0.35 * a * (1 - ph)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 0.95 * a * (1 - ph)); c.set_line_width(2.5); c.stroke()


_HAT = None


def com(c, x, y, rx, ry, t=0.0):
    """Khối cơm nở: mặt ngoài toàn hạt cơm bông xù."""
    global _HAT
    if _HAT is None:
        r = random.Random(12); _HAT = []
        for k in range(46):
            a = k / 46 * 2 * math.pi; _HAT.append((1, a, r.uniform(0.95, 1.05), a + r.uniform(-0.9, 0.9), r.uniform(0.9, 1.25)))
        for k in range(170):
            _HAT.append((0, r.uniform(0, 2 * math.pi), math.sqrt(r.random()) * 0.95, r.uniform(0, math.pi), r.uniform(0.75, 1.1)))
    def hat(px, py, rot, k, gx, gy):
        c.save(); c.translate(px, py); c.rotate(rot); _el(c, 0, 0, gx * k, gy * k); c.restore()
    vien = [h for h in _HAT if h[0]]
    for _, a, d, rot, k in vien:
        hat(x + rx * d * math.cos(a), y + ry * d * math.sin(a), rot, k, 36, 24); c.set_source_rgba(*INK, 1); c.fill()
    for _, a, d, rot, k in vien:
        hat(x + rx * d * math.cos(a), y + ry * d * math.sin(a), rot, k, 31.5, 19.5); c.set_source_rgba(1, 0.995, 0.97, 1); c.fill()
    _el(c, x, y, rx, ry); g = cairo.RadialGradient(x - rx * 0.35, y - ry * 0.4, 10, x, y, max(rx, ry) * 1.15)
    g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(0.65, 0.985, 0.97, 0.93, 1); g.add_color_stop_rgba(1, 0.87, 0.82, 0.74, 1); c.set_source(g); c.fill()
    for v, a, d, rot, k in _HAT:
        if v:
            continue
        px, py = x + rx * d * math.cos(a), y + ry * d * math.sin(a)
        hat(px + 2.5, py + 4, rot, k, 23, 12.5); c.set_source_rgba(0.66, 0.56, 0.44, 0.5); c.fill()
        hat(px, py, rot, k, 22, 11.5); c.set_source_rgba(1, 1, 0.99, 0.95); c.fill()


def gao_com(c, x, y, p, bc, look, chop, t, tay=(0.0, 0.0), non=0.0, ep=1.0):
    """Hạt Gạo nở thành cơm: khối cơm to, mặt + nón nhỏ xíu trên đỉnh."""
    rx, ry = 222 * p / math.sqrt(ep), 200 * p * ep
    for sd, a in ((-1, tay[0]), (1, tay[1])):
        ang = math.radians(25 - 95 * a + (16 * math.sin(t * 36) if bc == 'hoang' else 0)); x0 = x + sd * rx * 0.93; y0 = y + 25
        _chi(c, x0, y0, x0 + sd * 74 * math.cos(ang), y0 + 74 * math.sin(ang), -sd * 14, day=12)
    com(c, x, y, rx, ry, t)
    c.save(); c.translate(x, y - ry * 0.12); c.scale(2.9 * p, 2.9 * p)
    _el(c, 0, 6, 33, 26); g = cairo.RadialGradient(0, 6, 4, 0, 6, 33); g.add_color_stop_rgba(0, 1, 1, 0.99, 0.95); g.add_color_stop_rgba(0.75, 1, 1, 0.98, 0.8); g.add_color_stop_rgba(1, 1, 1, 0.98, 0); c.set_source(g); c.fill()
    mat2(c, bc, look, chop, t=t); c.restore()
    c.save(); c.translate(x, y - ry + 78 + non); c.scale(1.85, 1.85); non_la(c, 0.09 * math.sin(t * 2.2)); c.restore()


def chen(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-46, -20); c.curve_to(-42, 26, -20, 34, 0, 34); c.curve_to(20, 34, 42, 26, 46, -20); c.close_path()
    c.set_source_rgba(0.96, 0.97, 0.98, 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(3.5); c.stroke()
    c.move_to(-43, -2); c.curve_to(-20, 8, 20, 8, 43, -2); c.set_source_rgba(0.23, 0.44, 0.72, 1); c.set_line_width(6); c.stroke()
    _el(c, 0, -20, 46, 9); c.set_source_rgba(0.82, 0.85, 0.88, 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(3); c.stroke()
    c.restore()


# ---------------------------------------------------------------- diễn biến
def S(T):
    g = dict(x=-400, y=GY, bc='vui', look=(1, 0), ta=(0, 0), tp=(0, 0), chan='dung', sq=1.0, rot=0.0, ndy=0.0, mh=0, bun=0.72, o='ban', keo=0.0)
    n = dict(x=-400, y=NY, bc='ngai', look=(1, 0), ta=(0, 0), tp=(0, 0), rot=0.0, sq=1.0, chop=0.0, chen=False, tren=False)
    o = dict(mo=0.0, den=0, rung=0.0, hoi=0.35, mu=0.0, vet=0.0, com=0.0, nuoc=1.0, sua=0.0)
    b = dict(p=0.0, bc='hoang', look=(0, 0), ta=0.4, tp=0.4, ep=1.0, dy=0.0, trong=False)
    X0 = 200
    # -------------------- nồi
    if T_NAP2 < T < T_SAP:
        o['mo'] = back((T - T_NAP2) / 0.3, 2.2) if T < T_NAP2 + 0.3 else 1 + 0.05 * math.sin((T - T_NAP2) * 14) * math.exp(-(T - T_NAP2 - 0.3) * 3)
        if T > T_SAP - 0.55:                                   # bị đụng: lung lay rồi sập
            k = (T - (T_SAP - 0.55)) / 0.55
            o['mo'] = 1 + 0.06 * math.sin(k * 14) * (k < 0.5) if k < 0.55 else 1 - ((k - 0.55) / 0.45) ** 2.2
    if T_SAP <= T < T_TING:
        k = T - T_SAP
        o.update(den=1 if k > 0.22 else 0, rung=9 * math.exp(-k * 7) + (min(1, max(0, k - 1.2) / 1.4) * 5.5), hoi=min(1, 0.35 + k * 0.35), mu=min(1, max(0, k - 2.3) / 0.7))
    if T_TING <= T < T_MO:
        o.update(den=2, hoi=0.7, mu=1.0)
    if T >= T_MO:
        o.update(den=2, hoi=1.0 if T < 23 else 0.55, nuoc=0)
        o['mo'] = back((T - T_MO) / 0.28, 2.4) if T < T_MO + 0.28 else 1 + 0.05 * math.sin((T - T_MO) * 14) * math.exp(-(T - T_MO - 0.28) * 3)
        if T > T_SAP2 - 0.6:
            k = (T - (T_SAP2 - 0.6)) / 0.6; o['mo'] = 1 + 0.06 * math.sin(k * 13) if k < 0.5 else max(0, 1 - ((k - 0.5) / 0.5) ** 2.2)
            if T > T_SAP2:
                o.update(rung=9 * math.exp(-(T - T_SAP2) * 7) + 2.5, mo=0.0, hoi=0.9, den=1)
    o['vet'] = min(1, max(0, T - 6.95) / 0.9)
    # -------------------- Hạt Gạo
    if T < 3.5:                                                # người dính kẹo, rũ hoài không ra
        g.update(x=lerp(-60, X0 + 60, ease((T - 1.0) / 0.8)), y=GY - 18 * abs(math.sin(T * 8)) * (T < 1.8), keo=1.0)
        if T < 1.9:
            g.update(bc='ngai', look=(0, 0.6))
        elif T < 2.6:
            g.update(bc='nham', rot=0.13 * math.sin(T * 34), ta=(0.6 + 0.3 * math.sin(T * 30), 0), tp=(0.6 - 0.3 * math.sin(T * 30), 0))   # giũ người
        else:
            g.update(bc='ngai', look=(0.2, 0.8), ta=(0.25, 0), tp=(0.6, 0))
    elif T < 5.9:                                              # thấy "bồn tắm"
        g.update(x=X0 + 60, keo=0.6)
        if T < 4.0:
            j = BC.nhay(T, 3.45, cao=70, da=0.08, bay=0.32, dap=0.25); g.update(bc='to_mo', look=(1, -0.5), y=GY + j['dy'], sq=j['squash'], ndy=j['non_dy'])
        elif T < 5.3:
            w = 0.5 + 0.35 * math.sin(T * 14); g.update(bc='thich', look=(1, -0.5), ta=(w, 0), tp=(w, 0), y=GY - 16 * abs(math.sin(T * 7)))
        else:
            g.update(bc='to_mo', look=(1, -1.2), x=lerp(X0 + 60, X0 + 25, ease((T - 5.3) / 0.4)))
    elif T < 8.0:                                              # LẦN 1: phóng lên, dính vào thành nồi, tuột
        if T < 6.6:
            j = BC.nhay(T, 5.95, cao=10, da=0.25, bay=0.4); p = min(1, max(0, (T - 6.2) / 0.4))
            g.update(x=lerp(X0 + 25, CX - RW - 62, p), y=GY + j['dy'] * (T < 6.2) - 210 * math.sin(p * math.pi * 0.62), sq=j['squash'] if T < 6.2 else 1.12, bc='tu_hao' if T < 6.45 else 'hoang', chan='bay' if T > 6.2 else 'dung',
                     ta=(1, 0), tp=(1, 0), ndy=-14 * p)
        else:
            y0 = GY - 210 * math.sin(math.pi * 0.62)
            if T < 7.0:                                        # dính cứng
                g.update(x=CX - RW - 62, y=y0, sq=1 + 0.25 * math.exp(-(T - 6.6) * 9), rot=0.12, bc='nham' if T < 6.8 else 'to_mo', look=(0, 0.9), ta=(0.9, 0), tp=(1.0, 0), chan='bay')
            else:
                p = min(1, (T - 7.0) / 0.75); g.update(x=lerp(CX - RW - 62, CX - RW - 88, p), y=lerp(y0, GY + 22, p ** 1.6), rot=0.12 * (1 - p), bc='hoang' if p < 1 else 'nham', ta=(0.9, 0), tp=(1.0, 0), chan='bay' if p < 1 else 'ngoi', mh=1)
                if p >= 1:
                    g.update(sq=1 - 0.2 * math.exp(-(T - 7.75) * 9), ta=(0, 0), tp=(0, 0))
        g['keo'] = 0.6
    elif T < 10.0:                                             # LẦN 2: ngồi trúng nút, nắp bật hất văng
        bx, by = CX - RW - 14, RIM - 78
        if T < 8.25:
            g.update(x=lerp(CX - RW - 88, 270, ease((T - 8.0) / 0.25)), bc='tu_hao', look=(1, -0.8), sq=1 - 0.2 * math.sin(math.pi * (T - 8.0) / 0.25))
        elif T < T_NAP2:
            p = (T - 8.25) / 0.45; g.update(x=lerp(270, bx, p), y=lerp(GY, by, p) - 170 * math.sin(math.pi * p), bc='thich', chan='bay', ta=(1, 0), tp=(1, 0), ndy=-20 * math.sin(math.pi * p))
        else:
            p = min(1, (T - T_NAP2) / 0.72); g.update(x=lerp(bx, 165, p), y=lerp(by, GY + 24, p) - 420 * math.sin(math.pi * p) * (1 - 0.25 * p), rot=-2 * math.pi * p, bc='hoang', chan='bay', mh=2, ndy=-34 * math.sin(math.pi * p), ta=(1, 0), tp=(1, 0))
            if p >= 1:
                k = T - T_NAP2 - 0.72; g.update(rot=0, chan='ngoi', bc='nham', sq=1 - 0.38 * math.exp(-k * 8) * math.cos(k * 20), ta=(0, 0), tp=(0, 0), ndy=0, mh=0)
    elif T < 11.5:                                             # quyết tâm, nhìn máy quay
        p = ease((T - 10.0) / 0.25); g.update(x=165, y=lerp(GY + 24, GY, p), bc='tu_hao', look=(0, 0), ta=(-1, 0), tp=(-1, 0))
        if T > 10.35:
            g.update(tp=(0.95 + 0.1 * math.sin(T * 12), 0), y=GY - 7 * abs(math.sin(T * 9)), bc='thich' if T < 11.0 else 'tu_hao')
    elif T < T_TOM:                                            # LẦN 3: lộn nhào vào nồi
        if T < 11.75:
            g.update(x=lerp(165, 155, ease((T - 11.5) / 0.25)), sq=1 - 0.3 * ease((T - 11.5) / 0.25), y=GY + 34 * ease((T - 11.5) / 0.25), bc='tu_hao', ta=(-1, 0), tp=(-1, 0))
        else:
            p = (T - 11.75) / (T_TOM - 11.75); g.update(x=lerp(155, CX, p), y=lerp(GY, YS + 40, p) - 520 * math.sin(math.pi * p) * (1 - 0.15 * p), rot=2 * math.pi * ease(p), bc='thich', chan='bay', ta=(1, 0), tp=(1, 0), ndy=-26 * math.sin(math.pi * p),
                                                        sq=1.1, o='bay' if p < 0.86 else 'noi')
    elif T < T_MO:                                             # trong nồi
        k = T - T_TOM; g.update(o='noi', x=CX - 25, y=(YS if T < T_SAP - 0.2 else lerp(YS, YT, ease((T - T_SAP + 0.2) / 0.35))) + 60 * math.exp(-k * 7) * math.cos(k * 16) + 5 * math.sin(T * 2.6), bun=0.72 * (1 - ease((k - 0.2) / 1.3)))
        if T < 12.9:
            g.update(bc='thich', ta=(0.5, 0), tp=(0.5, 0))
        elif T < 13.9:
            g.update(bc='tu_hao', rot=0.07 * math.sin(T * 5), ta=(0.35 + 0.25 * math.sin(T * 5), 0), tp=(0.35 - 0.25 * math.sin(T * 5), 0))
        elif T < T_SAP:                                        # vươn vai → tay đụng nắp
            q = ease((T - 13.9) / 0.3); g.update(bc='cuoi', x=CX - 25 + 45 * q, rot=0.13 * q, ta=(1.0 * q, 0), tp=(0.75 * q, 0))
        else:
            q = T - T_SAP; g.update(x=CX, rot=0, bun=0)
            if q < 0.6:
                g.update(bc='nham', sq=1 - 0.2 * math.exp(-q * 9), ta=(0.2, 0), tp=(0.2, 0))
            elif q < 1.3:
                g.update(bc='to_mo', look=(0, 0.9), ta=(0.4, 0), tp=(0.4, 0))
            else:
                g.update(bc='hoang', x=CX + 9 * math.sin(T * 31), look=(0, 0), ta=(1.0, 0), tp=(1.0, 0), mh=2, y=YT - 6 * abs(math.sin(T * 17)))
        if T > 17.7:
            g['o'] = 'an'; o['com'] = 1.0
    if T >= T_MO:                                              # nở thành cơm
        g['o'] = 'an'; k = T - T_MO; p = min(1, k / 0.55)
        b['p'] = 1 - 0.05 * math.exp(-k * 6); b['ep'] = 1 - 0.27 * math.exp(-k * 6) * math.cos(k * 15)
        if k < 0.7:
            b.update(bc='nham', ta=0.9, tp=0.9)
        elif T < 23.1:
            b.update(bc='to_mo', look=(-1, 0.4), ta=0.1, tp=0.1)
        elif T < 23.75:
            b.update(bc='to_mo', look=(0, 1.3), ta=0.0, tp=0.0)
        elif T < 25.0:
            b.update(bc='hoang', ta=1.0, tp=1.0, dy=-14 * math.exp(-(T - 23.75) * 5))
        elif T < 25.5:
            b.update(bc='ngai', look=(-1, 0.3), ta=0, tp=0)
        elif T < 26.6:
            q = T - 25.5; b.update(bc='nham' if q < 0.4 else 'cuoi', ep=1 - 0.2 * math.exp(-q * 5) * math.cos(q * 16), ta=0.3, tp=0.5)
        elif T < 27.9:
            b.update(bc='cuoi' if T < 27.0 else 'ngai', look=(-1, -0.5), ta=0.1, tp=0.3, ep=1 + 0.02 * math.sin(T * 24) * (T < 27.0))
        else:
            b.update(bc='to_mo' if T < 28.35 else 'hoang', look=(-1, 0.3) if T < 28.3 else (1, -1), ta=0.6, tp=0.6 + 0.3 * (T > 28.35))
        if T > T_SAP2 - 0.12:
            b.update(trong=T >= T_SAP2, bc='nham' if T < T_SAP2 + 0.35 else 'hoang', ep=1 - 0.12 * math.exp(-max(0, T - T_SAP2) * 8), dy=0)
        if T_SAP2 - 0.22 < T < T_SAP2:                         # nắp ép cơm xẹp dần
            q = ease((T - T_SAP2 + 0.22) / 0.22); b.update(p=1 - 0.04 * q, ep=1 - 0.24 * q, ta=0.6 + 0.3 * q, tp=0.9)
        if 21.6 < T:
            b['ep'] *= 1 + 0.012 * math.sin(T * 3.1)
    # -------------------- Hạt Nếp
    if T > 18.9:
        n.update(chen=True)
        if T < 19.9:
            n.update(x=lerp(-60, 235, ease((T - 18.9) / 0.95)), y=NY - 12 * abs(math.sin(T * 8)), bc='ngai', chop=1.0 if T < 19.1 else 0.0)
        elif T < 20.9:
            n.update(x=235, bc='thich', look=(1, -0.6), y=NY - 14 * abs(math.sin(T * 7)), ta=(0.9, 0))
        elif T < T_MO:                                         # với tay bấm nút
            p = (T - 20.9) / 0.3; n.update(x=lerp(235, 300, ease(p)), y=NY - 120 * math.sin(p * math.pi / 2), bc='tu_hao', tp=(1, 0), rot=0.12)
        elif T < 25.05:
            p = min(1, (T - T_MO) / 0.4); n.update(x=lerp(300, 230, ease(p)), y=lerp(NY - 120, NY, p ** 2) - 60 * math.sin(math.pi * p), bc='hoang' if T < 21.95 else ('to_mo' if T < 23.7 else 'cuoi'), look=(1, -0.6), rot=-0.25 * math.sin(math.pi * p),
                               ta=(0.9, 0) if T < 21.9 else (0, 0), y_=0)
            if T > 23.35:                                       # giật mình lùi ra rồi trở lại
                n['x'] = lerp(230, 80, ease((T - 23.35) / 0.4)) if T < 24.6 else lerp(80, 230, ease((T - 24.6) / 0.42)); n['y'] = NY - 12 * abs(math.sin(T * 10))
        elif T < 27.75:                                        # nhảy lên ôm cục cơm ấm, nếm thử
            p = min(1, (T - 25.05) / 0.45); X1, Y1 = CX - 245, RIM - 215
            n.update(tren=p > 0.55, x=lerp(230, X1, p), y=lerp(NY, Y1, p) - 190 * math.sin(math.pi * p) + (34 * math.exp(-(T - 25.5) * 5) * math.sin((T - 25.5) * 16) if p >= 1 else 0), rot=0.5 * p, bc='thich', chen=False,
                     look=(1, 0.2), ta=(0.7, 0), tp=(0.6, 0))
            if p >= 1:
                n.update(bc='cuoi' if T < 26.2 else ('tu_hao' if T < 26.6 else ('nham' if T < 27.0 else 'ngai')))
                if 26.35 < T < 26.75:
                    n['x'] += 14 * math.sin(math.pi * (T - 26.35) / 0.4)
        else:                                                  # tuột xuống chạy đi kiếm muối
            p = min(1, (T - 27.75) / 0.35); X1, Y1 = CX - 245, RIM - 215
            if p < 1:
                n.update(x=lerp(X1, 240, p), y=lerp(Y1, NY, p * p) - 60 * math.sin(math.pi * p), rot=0.5 * (1 - p), bc='thich', look=(-1, 0), ta=(1, 0), tp=(1, 0), chen=False)
            else:
                n.update(x=lerp(240, -260, (T - 28.1) / 0.65), y=NY - 20 * abs(math.sin(T * 17)), bc='thich', look=(-1, 0), ta=(0.9, 0), tp=(-1, 0), rot=-0.15, chen=False)
    return g, n, o, b


# ---------------------------------------------------------------- vẽ khung
def may(T, moc, rung=(0.0, 0.0)):
    cam = BC.may(T, moc, rung=rung); cam['may_x'] += 6 * math.sin(T * 0.6); cam['zoom'] *= 1 + 0.012 * math.sin(T * 0.5)
    Z, (cx, cy) = cam['zoom'], cam['tam_zoom']
    hut = 1920 - ((1920 - cy) * Z + cy + cam['rung'][1])
    if hut > 0:
        cam['rung'] = (cam['rung'][0], cam['rung'][1] + hut + 2)
    phai = (1080 - cx - cam['rung'][0]) / Z + cam['may_x'] + cx - 1238; trai = -155 - ((-cx - cam['rung'][0]) / Z + cam['may_x'] + cx)
    if phai > 0:
        cam['may_x'] -= phai
    elif trai > 0:
        cam['may_x'] += trai
    return cam


def _gao(c, g, T, chop):
    if g['keo'] > 0 and g['y'] > GY - 60:                      # sợi kẹo dính chân với mặt bàn
        for sd in (-1, 1):
            x0 = g['x'] + sd * 26; c.move_to(x0 - 26, 1566); c.curve_to(x0 - 6, 1550, x0 - 6, 1530, x0, g['y'] + 118); c.curve_to(x0 + 6, 1530, x0 + 6, 1550, x0 + 26, 1566)
            c.close_path(); c.set_source_rgba(0.55, 0.32, 0.12, 0.9 * g['keo']); c.fill()
    gao2(c, g['x'], g['y'], GS, g['bc'], g['look'], chop, g['ta'], g['tp'], g['chan'], g['sq'], g['rot'], g['ndy'], t=T, mo_hoi=g['mh'], bun=g['bun'])


_VG = None


def cham(img, tam=(0.5, 0.52)):
    """Chấm màu cuối: kéo đen nhẹ, tối góc (Sổ tay 38)."""
    global _VG
    if _VG is None:
        yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32); d = ((xx / 1080 - tam[0]) / 0.72) ** 2 + ((yy / 1920 - tam[1]) / 0.70) ** 2
        v = np.clip(1.03 - 0.30 * d ** 1.4, 0.55, 1.03); _VG = np.dstack([v * 0.99, v, v * 1.01])
    x = np.arange(256, dtype=np.float32) / 255; lut = np.clip((x - 0.035) * 1.05 + 0.055 * np.sin(2 * np.pi * (x - 0.5)) * 0.5, 0, 1) * 255
    return np.clip(cv2.LUT(img, lut.astype(np.float32)) * _VG, 0, 255).astype(np.uint8)


def ve(T, cam, chu):
    g, n, o, b = S(T); chop = 1.0 if (T % 2.9) < 0.12 else 0.0
    dong = o['mo'] < 0.06

    def nep(c):
        nep2(c, n['x'], n['y'], NS, n['bc'], n['look'], max(chop, n['chop']), tay_t=n['ta'], tay_p=n['tp'], rot=n['rot'], t=T)
        if n['chen']:
            chen(c, n['x'] - 58, n['y'] + 42, 1.05)

    def nv(c):
        sap = not dong and o['mo'] < 0.8 and (T_SAP - 0.6 < T < T_SAP or T > T_SAP2 - 0.6)
        if not dong and not sap:
            nap(c, o['mo'], T, o['rung'], max(0.15, 1 - (T - T_MO) / 0.35) if T_MO <= T < T_MO + 0.4 else 0.15)
        noi_sau(c, o['nuoc'], T)
        # trong nồi
        if g['o'] == 'noi':
            c.save()
            if dong:
                c.translate(HX, RIM - 2); _vom(c, 2); c.translate(-HX, -RIM + 2); c.rectangle(CX - RW, RIM - 2, 2 * RW, 60); c.clip()
            bong_bong(c, T, 1.0 if T < T_SAP else 1.3, 9 if T < T_SAP + 1 else 16)
            _gao(c, g, T, chop); c.restore()
            if o['nuoc'] > 0:                                  # nước che phần thân dưới
                c.save(); c.rectangle(CX - RW, RIM + 6, 2 * RW, 60); c.clip(); _el(c, CX, RIM + 9, RW - 20, 27); c.set_source_rgba(0.55, 0.85, 0.93, 0.8); c.fill()
                _el(c, g['x'], RIM + 9, 92 + 5 * math.sin(T * 6), 14); c.set_source_rgba(1, 1, 1, 0.75); c.set_line_width(4); c.stroke(); c.restore()
        elif dong and T < 12:
            c.save(); c.translate(HX, RIM - 2); _vom(c, 0); c.translate(-HX, -RIM + 2); c.clip(); bong_bong(c, T, 0.9, 8); hoi(c, CX, RIM, T, 0.4, 5, 190, 90, 60); c.restore()
        if o['com'] > 0 and dong and T < T_MO:
            c.save(); c.translate(HX, RIM - 2); _vom(c, 0); c.translate(-HX, -RIM + 2); c.rectangle(CX - RW, RIM - 2, 2 * RW, 60); c.clip(); com(c, CX, RIM - 70, 215, 150); c.restore()
        mo_ = ease((T - 17.05) / 0.62) if T < 17.74 else 1 - ease((T - 17.8) / 0.6)      # hơi nước phủ trắng nắp rồi tan: đổi gạo → cơm
        if 17.05 < T < 18.4 and mo_ > 0:
            c.save(); c.translate(HX, RIM - 2); _vom(c, 0); c.set_source_rgba(0.97, 0.985, 0.99, mo_); c.fill(); c.restore()
        if b['p'] > 0:
            c.save()
            if b['trong']:
                c.translate(HX, RIM - 2); _vom(c, 2); c.translate(-HX, -RIM + 2); c.rectangle(CX - RW, RIM - 2, 2 * RW, 60); c.clip()
                gao_com(c, CX, RIM - 98, 0.98, b['bc'], b['look'], chop, T, (0.9, 0.9), 26, 0.86 * b['ep'])
            else:
                gao_com(c, CX, RIM - 125 + b['dy'] + 200 * b['p'] * (1 - b['ep']), b['p'], b['bc'], b['look'], chop, T, (b['ta'], b['tp']), 0, b['ep'])
            c.restore()
        noi_truoc(c, T, o['den'], o['rung'], o['vet'])
        if dong:
            nap(c, 0.0, T, o['rung'], o['mu'])
        elif sap:
            nap(c, o['mo'], T, o['rung'], 0.15)
        if o['hoi'] > 0.4 or T > T_MO:
            hoi(c, CX + (150 if T > T_MO else 0), RIM - (270 if dong else 120), T, 0.42 * o['hoi'], 11, 430, 45, 95)
        if T_MO < T < T_MO + 1.2:                              # hơi phụt lúc bật nắp
            k = T - T_MO
            for i in range(12):
                a = -math.pi * (0.1 + 0.8 * i / 11); d = 420 * (1 - math.exp(-k * 5)); r = 60 + 110 * k
                g_ = cairo.RadialGradient(CX + d * math.cos(a), RIM - 150 + d * math.sin(a), 4, CX + d * math.cos(a), RIM - 150 + d * math.sin(a), r)
                g_.add_color_stop_rgba(0, 1, 1, 1, 0.75 * (1 - k / 1.2)); g_.add_color_stop_rgba(1, 1, 1, 1, 0); _el(c, CX + d * math.cos(a), RIM - 150 + d * math.sin(a), r, r); c.set_source(g_); c.fill()
        if T >= 25.05:                                         # chén bỏ lại trên bàn
            chen(c, 172, 1530, 1.05)
        if n['x'] > -300:
            nep(c)
        if g['o'] in ('ban', 'bay') and g['x'] > -300:
            _gao(c, g, T, chop)
        # vụn kẹo, bụi, nước
        bot(c, 230, 1540, T, 2.0, n=16, luc=0.55, seed=3, mau=(0.62, 0.38, 0.16)); bot(c, 230, 1540, T, 2.3, n=14, luc=0.5, seed=6, mau=(0.62, 0.38, 0.16))
        bot(c, CX - RW - 4, RIM + 5, T, 6.6, n=12, luc=0.4, seed=4, mau=(0.62, 0.38, 0.16))
        bot(c, 330, 1566, T, 7.75, n=16, luc=0.5, seed=5, mau=(1, 0.95, 0.85)); bot(c, 165, 1570, T, T_NAP2 + 0.72, n=26, luc=0.8, seed=7, mau=(1, 0.95, 0.85))
        bot(c, CX, RIM - 5, T, T_TOM, n=95, luc=1.75, seed=8, rong=1.2, mau=(0.78, 0.94, 1.0))
        for sd in (-1, 1):                                     # hạt cơm văng hai bên, không qua mặt
            bot(c, CX + sd * 275, RIM - 60, T, T_MO, n=16, luc=1.0, seed=9 + sd, rong=0.5, mau=(1, 1, 0.97))
    bong = [(CX, BASE + 6, 215, 17, 0.75), (CX + 60, BASE + 14, 250, 24, 0.35)]
    if g['o'] in ('ban', 'bay') and g['x'] > -300:
        k = max(0.25, 1 - max(0, GY - g['y']) / 500); bong.append((g['x'], 1566, 62 * k, 12 * k, 0.6 * k))
    if n['x'] > -300 and not n['tren']:
        k = max(0.25, 1 - max(0, NY - n['y']) / 500); bong.append((n['x'], 1566, 62 * k, 12 * k, 0.6 * k))
    img = canh().ve(T, ve_nhan_vat=nv, bong=bong, huong_nang=(-0.55, -0.8), co_nv=0.8, **cam)
    img = cham(hau_ky(img, proj(cam, *SUN), T, tia=0.16, hat=2.2, am=0.45))
    return ve_chu_len(img, lambda c: chu(c, cam, (g, n, o, b)))


def thoai(c, text, x, y, dx, dy, size=52):
    """Bong bóng thoại, đuôi cong gọn chỉ vào người nói (dx, dy)."""
    from core import rrect, ghi_hop_chu
    c.select_font_face('Montserrat', 0, 1); c.set_font_size(size); ls = text.split('\n'); lh = size * 1.27
    w = max(c.text_extents(l)[4] for l in ls) + 72; h = lh * len(ls) + 42
    ax = max(x - w / 2 + 70, min(x + w / 2 - 70, dx)); hy = y + h / 2 - 4; L = min(1.0, 150 / max(1.0, math.hypot(dx - ax, dy - hy)))
    tx, ty = ax + (dx - ax) * L, hy + (dy - hy) * L
    def duoi():
        c.move_to(ax - 26, hy); c.curve_to(ax - 14, hy + 30, tx - 6, ty - 20, tx, ty); c.curve_to(tx + 4, ty - 26, ax + 22, hy + 26, ax + 28, hy)
    duoi(); c.set_source_rgba(0.42, 0.2, 0.06, 1); c.set_line_width(10); c.set_line_join(1); c.stroke()
    rrect(c, x - w / 2, y - h / 2, w, h, 36); c.set_source_rgba(1, 0.99, 0.95, 1); c.fill_preserve(); c.set_source_rgba(0.42, 0.2, 0.06, 1); c.set_line_width(5); c.stroke()
    duoi(); c.close_path(); c.set_source_rgba(1, 0.99, 0.95, 1); c.fill()
    ghi_hop_chu(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, text, '#4a2f17', '#fffcf2', 'bong_thoai')
    for i, l in enumerate(ls):
        c.move_to(x - c.text_extents(l)[4] / 2, y - h / 2 + 21 + size * 0.98 + i * lh); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.show_text(l); c.new_path()


MOC_DAU = [(1.0, (240, 1400), (520, 1210), 2.0), (2.6, (255, 1395), (510, 1200), 2.1), (3.45, (270, 1390), (500, 1190), 2.0), (4.05, (470, 1270), (540, 1130), 1.36), (5.3, (470, 1265), (540, 1130), 1.42),
           (6.2, (440, 1290), (530, 1130), 1.5), (6.65, (390, 1290), (520, 1100), 1.85), (7.1, (380, 1310), (520, 1110), 1.9), (7.8, (400, 1340), (520, 1140), 1.6),
           (8.4, (440, 1250), (530, 1080), 1.45), (8.75, (430, 1180), (530, 1050), 1.4), (9.4, (330, 1290), (500, 1120), 1.5), (10.0, (230, 1390), (500, 1180), 2.0)]
MOC_GAG = [(10.0, (230, 1390), (500, 1180), 2.0), (11.2, (200, 1385), (500, 1180), 2.2), (11.7, (330, 1290), (500, 1130), 1.5), (12.1, (440, 1170), (530, 1040), 1.32), (12.45, (560, 1190), (540, 1080), 1.4),
           (13.0, (590, 1160), (540, 1080), 1.95), (13.9, (595, 1155), (540, 1080), 2.05), (14.35, (600, 1140), (510, 1060), 1.55), (14.8, (600, 1180), (520, 1060), 1.6), (15.2, (610, 1290), (530, 1330), 1.8),
           (15.75, (610, 1290), (530, 1330), 1.85), (16.25, (610, 1120), (530, 1160), 2.2), (17.2, (610, 1120), (530, 1160), 2.4), (18.0, (610, 1180), (530, 1080), 1.75)]
MOC_KET = [(18.0, (500, 1260), (540, 1150), 1.4), (18.9, (470, 1270), (540, 1150), 1.42), (20.0, (440, 1300), (540, 1150), 1.5), (20.9, (450, 1290), (540, 1150), 1.5), (21.25, (500, 1200), (540, 1130), 1.25),
           (22.0, (465, 1170), (530, 1120), 1.28), (23.1, (520, 1140), (530, 1110), 1.4), (23.75, (610, 1040), (530, 1050), 1.9), (24.7, (610, 1040), (530, 1050), 1.95), (25.2, (490, 1130), (530, 1110), 1.3),
           (26.0, (500, 1080), (530, 1080), 1.45), (27.0, (490, 1040), (530, 1090), 1.65), (27.7, (490, 1050), (530, 1090), 1.6), (28.2, (470, 1200), (530, 1130), 1.3), (28.75, (590, 1150), (530, 1110), 1.6), (30.0, (610, 1130), (530, 1090), 1.85)]


def scene_mo(c, t, dur):                                       # móc câu: kẹt trong nồi đang NẤU
    def chu(c, cam, st):
        pop_text(c, 'HẢ?!', 300, 385, t, 0.0, 0.3, 108, stroke='#6b3410', bg='#ff6b6b')
        if t > 0.5:
            pop_text(c, 'TUA LẠI…', 470, 385, t, 0.5, 0.6, 86, stroke='#2c3e50', bg='#dfe6e9')
            c.set_source_rgba(1, 1, 1, 0.22)
            for i in range(9):
                c.rectangle(0, (i * 230 + t * 2600) % 1920, 1080, 6); c.fill()
    return ve(16.35 + 0.8 * t, may(t, [(0, (610, 1210), (530, 1080), 1.95), (1.0, (610, 1200), (530, 1080), 1.75)], rung=(5 * math.sin(t * 60), 4 * math.cos(t * 47))), chu)


def _dau(c, x, y, cam):
    return proj(cam, x, y)


def scene_dau(c, t, dur):
    T = 1.0 + t
    r = BC.rung(T, 6.6, 12) if T < 7.6 else (BC.rung(T, 7.75, 8) if T < 8.6 else (BC.rung(T, T_NAP2, 14) if T < 9.3 else BC.rung(T, T_NAP2 + 0.72, 16)))

    def chu(c, cam, st):
        g = st[0]; hx, hy = proj(cam, g['x'], g['y'] - 175)
        if 1.35 < T < 3.4:
            thoai(c, 'Dính kẹo dừa đầy mình…\nphải đi tắm thôi!', 540, 640, hx, hy)
        if 3.75 < T < 5.0:
            thoai(c, 'Ủa? Có bồn tắm\nnước ấm kìa!', 400, 640, hx, hy)
        caption_pop(c, 'Nhưng thành bồn…\ncao quá trời!', T, 5.05, 6.3, size=54)
        pop_text(c, 'LẦN 1', 285, 680, T, 5.95, 0.32, 84, stroke='#6b3410', bg='#9ad0ff')
        pop_text(c, 'DÍNH!', 790, 630, T, 6.63, 0.42, 92, stroke='#6b3410', bg='#ffd35a')
        pop_text(c, 'TUỘT…', 730, 690, T, 7.2, 0.65, 84, stroke='#6b3410', bg='#ffd35a')
        pop_text(c, 'LẦN 2', 285, 560, T, 7.95, 0.3, 84, stroke='#6b3410', bg='#9ad0ff')
        pop_text(c, 'BẬT!', 775, 560, T, T_NAP2 + 0.03, 0.6, 118, stroke='#6b3410', bg='#ff9f43')
        pop_text(c, 'BẸP!', 620, 760, T, T_NAP2 + 0.74, 0.55, 96, stroke='#6b3410', bg='#ffd35a')
    return ve(T, may(T, MOC_DAU, rung=r), chu)


def scene_gag(c, t, dur):
    T = 10.0 + t
    r = BC.rung(T, T_TOM, 16) if T < 13.2 else (BC.rung(T, T_SAP, 26, 0.55) if T < 15.6 else ((3.5 * math.sin(T * 57), 3 * math.cos(T * 49)) if 16.1 < T < 17.7 else (0.0, 0.0)))

    def chu(c, cam, st):
        g = st[0]; hx, hy = proj(cam, g['x'], g['y'] - 175)
        if 10.15 < T < 11.35:
            thoai(c, 'Lần này…\nchắc ăn nè!', 440, 640, hx, hy, 58)
        pop_text(c, 'LẦN 3!', 720, 440, T, 11.45, 0.38, 92, stroke='#6b3410', bg='#ff6b6b')
        pop_text(c, 'TÕM!', 330, 640, T, T_TOM + 0.02, 0.6, 118, stroke='#1f4e6b', bg='#9ad0ff')
        if 13.0 < T < 14.2:
            thoai(c, 'Đã quá trời đã!', 430, 470, hx - 40, hy, 58)
        pop_text(c, 'SẬP!', 310, 400, T, T_SAP + 0.02, 0.5, 116, stroke='#6b3410', bg='#ff6b6b')
        if 15.62 < T < 17.0:
            thoai(c, 'Ủa… sao nóng\ndữ vậy trời?!', 450, 420, hx, hy)
    return ve(T, may(T, MOC_GAG, rung=r), chu)


def scene_ket(c, t, dur):
    T = 18.0 + t
    r = BC.rung(T, T_MO, 18, 0.5) if T < 22 else (BC.rung(T, 25.5, 9) if T < 26.5 else BC.rung(T, T_SAP2, 22, 0.5))

    def chu(c, cam, st):
        g, n, o, b = st; hx, hy = proj(cam, n['x'], n['y'] - 80)
        caption_pop(c, 'Hai mươi phút sau…', T, 18.0, 18.75, size=60)
        pop_text(c, 'TING!', 330, 640, T, T_TING, 0.7, 116, stroke='#6b3410', bg='#ffd35a')
        if 19.85 < T < 21.1:
            thoai(c, 'Thơm quá!\nCơm chín rồi!', 390, 640, hx, hy, 56)
        pop_text(c, 'PHỤT!', 365, 480, T, T_MO + 0.03, 0.55, 104, stroke='#6b3410', bg='#ff9f43')
        if 21.95 < T < 23.15:
            thoai(c, 'Ủa… cơm\nbiết đội nón?!', 340, 560, hx, hy, 56)
        pop_text(c, 'TRỜI ĐẤT ƠI!', 500, 440, T, 23.78, 1.0, 118, stroke='#a3281e')
        caption_pop(c, 'Gạo đi tắm nước nóng…\nra thành CƠM luôn!', T, 24.95, 26.55, y=400, size=56)
        if 26.7 < T < 27.95:
            thoai(c, 'Ấm ghê… mà lạt quá!\nĐể tớ kiếm MUỐI!', 470, 430, hx, hy, 52)
        caption_pop(c, 'Cơm nóng ăn với gì ngon nhất?\nTheo dõi để gặp Hạt Muối!', T, 28.15, 30.2, y=440, size=43)
        pop_text(c, 'SẬP!', 300, 700, T, T_SAP2 + 0.02, 0.45, 104, stroke='#6b3410', bg='#ff6b6b')
    return ve(T, may(T, MOC_KET, rung=r), chu)


SCENES = [(scene_mo, 1.0), (scene_dau, 9.0), (scene_gag, 8.0), (scene_ket, 12.0)]
MOOD = 'vui'
import am_thanh2 as _A2
try:
    import giong_cua_mieng as _GC; _GC.dang_ky(_A2)
except Exception as _e:
    print('Không có giọng cửa miệng:', _e)
_A2.GIONG_NV.update(gao=1.10, nep=1.02)      # anh Minh 22/12: tiếng nhân vật bớt trầm, giống em bé
SU_KIEN = [(0.04, 'cm_a_a_a', 0.9), (0.55, 'vut', 0.7),
           (1.95, 'hayza@gao', 0.5), (2.02, 'rung_cay', 0.35), (2.7, 'e@gao', 0.6), (3.5, 'oa@gao', 0.8), (3.55, 'pop', 0.5), (4.1, 'ting', 0.6), (4.6, 'hihi@gao', 0.6),
           (6.2, 'vut', 0.6), (6.62, 'bom', 0.5), (6.65, 'pop', 0.7), (7.02, 'vut', 0.35), (7.1, 'oa@gao', 0.6), (7.77, 'bom', 0.5),
           (8.25, 'vut', 0.6), (T_NAP2, 'go', 0.9), (T_NAP2 + 0.04, 'pop', 1.0), (T_NAP2 + 0.08, 'hoang@gao', 0.8), (T_NAP2 + 0.74, 'bom', 0.8),
           (10.12, 'cm_lan_nay_chac_an', 0.95), (11.75, 'vut', 1.0), (T_TOM + 0.03, 'bom', 1.0), (T_TOM + 0.05, 'cheo', 1.0), (T_TOM + 0.3, 'cheo', 0.5),
           (13.05, 'hihi@gao', 0.7), (13.5, 'cheo', 0.3), (14.0, 'cheo', 0.3), (14.25, 'go', 0.4), (14.45, 'go', 0.5),
           (T_SAP + 0.02, 'bom', 1.0), (T_SAP + 0.04, 'go', 0.9), (T_SAP + 0.24, 'go', 0.8), (16.6, 'cm_a_a_a', 0.95), (17.5, 'rung_cay', 0.3),
           (T_TING, 'ting', 1.0), (T_TING + 0.12, 'ting', 0.6), (19.25, 'go', 0.25), (19.6, 'go', 0.25), (20.0, 'oa@nep', 0.6), (21.05, 'vut', 0.4), (21.18, 'go', 0.7),
           (T_MO + 0.02, 'pop', 1.0), (T_MO + 0.03, 'bom', 0.8), (T_MO + 0.05, 'vut', 0.9), (21.4, 'hoang@nep', 0.6), (22.1, 'e@nep', 0.7),
           (23.82, 'cm_troi_dat_oi', 1.0), (25.1, 'vut', 0.5), (25.5, 'pop', 0.9), (25.75, 'haha@nep', 0.6), (26.5, 'pop', 0.4), (26.85, 'hayza@nep', 0.5),
           (27.85, 'pop', 0.4), (28.35, 'go', 0.3), (T_SAP2 + 0.02, 'bom', 0.9), (T_SAP2 + 0.05, 'go', 0.7), (T_SAP2 + 0.25, 'oa@gao', 0.5)]
NHAC_CHU_DE = [(0.0, 'nhan'), (1.0, 'chu_ky'), (2.9, 'nen', 14.6), (14.75, 'chu_ky_hut'), (18.2, 'nen', 27.2), (27.4, 'ket')]
NHAC, NEN, LANG, NEN_KIEU = 0.55, 0.6, [], 'bep'
HOP_VAT = [('scene_dau', 0.8, 2.4, 'Hạt Gạo', (165, 1250, 355, 1565), True), ('scene_dau', 3.2, 4.9, 'nồi cơm', (375, 935, 850, 1565)),
           ('scene_ket', 2.0, 3.0, 'Hạt Nếp', (150, 1360, 320, 1565), True), ('scene_ket', 4.2, 8.0, 'cục cơm', (385, 700, 835, 1565), True)]
