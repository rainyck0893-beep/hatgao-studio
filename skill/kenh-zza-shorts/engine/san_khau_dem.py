"""SÂN KHẤU ĐÊM MIỀN TÂY (Duet 22/12) – bối cảnh tiệc nhạc ngoài trời + bộ đèn động bám phách.
Trời đêm trăng sao, sông, rặng dừa, cổng tre treo đèn lồng, giàn loa tre, bàn DJ mẹt tre, sàn gỗ bóng, khán giả hạt gạo.
    SK = SanKhau(); khung = SK.ve(T, cam, nv, den, ...)     # cam: dict của AS.khung_may/BC.may
den (bảng đèn từng khung): dict(nen=(b,g,r) ánh nền sàn 0..1, tia=[(x, góc, mở, (b,g,r), mạnh)], vung=[(x, y, rx, ry, (b,g,r), mạnh)], chop=0..1, vien=((b,g,r) trái, (b,g,r) phải), led=(b,g,r))"""
import math, random
import numpy as np, cv2
import cairocffi as cairo
from core import rgb, ease, lerp, rrect, coconut, W, H
from nang_cap import _el, non_la, INK, _than_gao
import anh_sang as AS

SAN_SAU, SAN_TRUOC = 1395, 1742          # mép sau, mép trước sàn
BAN_Y = 1012                              # mặt bàn DJ
LOA = [(152, 1330, 74), (152, 1145, 58), (928, 1330, 74), (928, 1145, 58), (300, 1345, 46), (780, 1345, 46)]
BONG = []                                 # bóng đèn dây: (x, y, màu)


def _troi(c):
    g = cairo.LinearGradient(0, 0, 0, 1400)
    for k, m in ((0, '#0b0c33'), (.35, '#1c1a5c'), (.62, '#4a2a86'), (.82, '#9a3f8f'), (1, '#f07f6e')): g.add_color_stop_rgba(k, *rgb(m))
    c.rectangle(-170, 0, 1420, H); c.set_source(g); c.fill(); r = random.Random(4)
    for _ in range(230):
        x, y, q = r.uniform(-160, 1240), r.uniform(0, 980) ** 1.0, r.random(); _el(c, x, y, 1 + 2.3 * q ** 3, 1 + 2.3 * q ** 3); c.set_source_rgba(1, .97, .9, (.35 + .6 * q) * (1 - y / 1150)); c.fill()
    for i in range(5):                    # dải mây tím mỏng
        y = 560 + i * 105; g = cairo.LinearGradient(-170, 0, 1250, 0); a = .10 + .04 * i; g.add_color_stop_rgba(0, 1, .6, .8, 0); g.add_color_stop_rgba(.3 + .1 * (i % 3), 1, .65, .82, a); g.add_color_stop_rgba(1, 1, .6, .8, 0)
        _el(c, 400 + 150 * (-1) ** i, y, 620, 26 + 6 * i); c.set_source(g); c.fill()
    mx, my = 540, 880                      # trăng tròn sau lưng DJ
    for R_, a in ((420, .10), (290, .14), (200, .20)):
        g = cairo.RadialGradient(mx, my, 60, mx, my, R_); g.add_color_stop_rgba(0, 1, .93, .72, a * 2); g.add_color_stop_rgba(1, 1, .8, .6, 0); _el(c, mx, my, R_, R_); c.set_source(g); c.fill()
    _el(c, mx, my, 136, 136); g = cairo.RadialGradient(mx - 34, my - 34, 10, mx, my, 142); g.add_color_stop_rgba(0, 1, .995, .92, 1); g.add_color_stop_rgba(1, 1, .86, .58, 1); c.set_source(g); c.fill()
    for x, y, q in ((-62, 4, 25), (44, -58, 17), (74, 22, 26), (-40, -72, 13)): _el(c, mx + x, my + y, q, q * .9); c.set_source_rgba(.93, .74, .45, .42); c.fill()


def _xa(c):
    """Sông + bờ xa + nhà sàn sáng đèn + ghe."""
    r = random.Random(8)
    c.move_to(-170, 1250)
    for x in range(-170, 1260, 30): c.line_to(x, 1210 - 34 * abs(math.sin(x * .011)) - r.uniform(0, 26))
    c.line_to(1250, 1300); c.line_to(-170, 1300); c.close_path(); c.set_source_rgba(*rgb('#2a1c55')); c.fill()
    for x in range(-120, 1200, 118):
        w, h = r.uniform(58, 86), r.uniform(36, 52); c.rectangle(x, 1262 - h, w, h); c.set_source_rgba(*rgb('#3a2358')); c.fill(); c.move_to(x - 12, 1262 - h); c.line_to(x + w / 2, 1262 - h - 34); c.line_to(x + w + 12, 1262 - h); c.close_path(); c.set_source_rgba(*rgb('#50305e')); c.fill()
        for q in range(2): c.rectangle(x + 12 + q * 26, 1262 - h + 12, 14, 18); c.set_source_rgba(1, .82, .4, 1); c.fill()
    c.rectangle(-170, 1262, 1420, 200); g = cairo.LinearGradient(0, 1262, 0, 1460); g.add_color_stop_rgba(0, *rgb('#c25a86')); g.add_color_stop_rgba(1, *rgb('#33226a')); c.set_source(g); c.fill()
    for _ in range(150):
        x, y = r.uniform(-160, 1240), r.uniform(1266, 1440); c.rectangle(x, y, r.uniform(12, 60), 2.4); c.set_source_rgba(*(r.choice([(1, .84, .5), (1, .6, .75), (.7, .6, 1)])), r.uniform(.2, .75)); c.fill()


def cay_dua(c, x, y, cao, nghieng, r, mau='#251c5a', sang='#5a3f96'):
    """Cây dừa bóng tối: thân cong có đốt, tàu lá thon có lá chét rủ, viền sáng nhẹ phía trăng."""
    tx, ty = x + nghieng, y - cao; n = 26
    for i in range(n):
        u = i / n; px = x + nghieng * u ** 1.7; w = 23 * (1 - .52 * u) + (10 * (1 - u) ** 6); _el(c, px, y - cao * u, w, cao / n * .72); c.set_source_rgba(*rgb(mau if i % 2 else '#2f2468')); c.fill()
    for k in range(13):
        a = -math.pi * (.04 + .92 * k / 12) + r.uniform(-.05, .05); L = cao * r.uniform(.33, .42); ru = .30 + .42 * abs(math.cos(a)); P_ = []
        for i in range(15): u = i / 14; P_.append((tx + L * u * math.cos(a), ty + L * u * math.sin(a) * (1 - .25 * u) + L * ru * u ** 2.3))
        for i in range(1, 15):
            (x0, y0), (x1, y1) = P_[i - 1], P_[i]; d = math.atan2(y1 - y0, x1 - x0); l = L * .30 * math.sin(math.pi * min(1, .14 + i / 15.5)) ** .8
            for sd in (-1, 1):
                g = d + sd * .95; ex, ey = x1 + l * math.cos(g), y1 + l * math.sin(g) * .75 + l * .42; c.move_to(x0, y0); c.curve_to((x1 + ex) / 2, (y1 + ey) / 2 - l * .12, ex, ey, ex, ey); c.curve_to((x1 + ex) / 2 + 3, (y1 + ey) / 2 + 5, x1, y1, x1, y1); c.close_path(); c.set_source_rgba(*rgb(sang if sd * math.cos(a) < 0 and k % 3 == 0 else mau)); c.fill()
        c.move_to(*P_[0]); [c.line_to(*q) for q in P_[1:]]; c.set_source_rgba(*rgb('#3a2c78')); c.set_line_width(4); c.stroke()
    for q in range(4): _el(c, tx - 22 + 15 * q, ty + 18 + 6 * (q % 2), 13, 15); c.set_source_rgba(*rgb('#3a2a66')); c.fill()


def _dua(c):
    r = random.Random(6)
    for x, h, le in ((-70, 1010, 130), (120, 730, -90), (985, 800, 85), (1150, 1060, -120)): cay_dua(c, x, 1420, h, le, r)


def _co_dinh(c):
    """Cổng tre, giàn loa, bệ DJ, sàn – mặt phẳng nhân vật."""
    r = random.Random(3)
    # sàn gỗ
    c.move_to(-170, SAN_SAU); c.line_to(1250, SAN_SAU); c.line_to(1250, SAN_TRUOC); c.line_to(-170, SAN_TRUOC); c.close_path(); g = cairo.LinearGradient(0, SAN_SAU, 0, SAN_TRUOC)
    g.add_color_stop_rgba(0, *rgb('#8a4b36')); g.add_color_stop_rgba(1, *rgb('#c9824d')); c.set_source(g); c.fill()
    for i in range(-14, 26):
        x = 540 + (i - 5.5) * 96; c.move_to(540 + (x - 540) * .80, SAN_SAU); c.line_to(540 + (x - 540) * 1.18, SAN_TRUOC); c.set_source_rgba(.25, .1, .1, .6); c.set_line_width(3.5); c.stroke()
        if i % 2: c.move_to(540 + (x - 540) * .80, SAN_SAU); c.line_to(540 + (x - 540) * 1.18, SAN_TRUOC); c.line_to(540 + (x + 96 - 540) * 1.18, SAN_TRUOC); c.line_to(540 + (x + 96 - 540) * .80, SAN_SAU); c.close_path(); c.set_source_rgba(1, .85, .6, .07); c.fill()
    for _ in range(120):
        y = r.uniform(SAN_SAU + 6, SAN_TRUOC - 6); x = r.uniform(-160, 1240); c.move_to(x, y); c.line_to(x + (x - 540) * .05, y + r.uniform(12, 50)); c.set_source_rgba(.3, .13, .08, .25); c.set_line_width(2.5); c.stroke()
    c.rectangle(-170, SAN_TRUOC, 1420, 12); c.set_source_rgba(*rgb('#ffd08a')); c.fill(); c.rectangle(-170, SAN_TRUOC + 12, 1420, H - SAN_TRUOC); g = cairo.LinearGradient(0, SAN_TRUOC, 0, H); g.add_color_stop_rgba(0, *rgb('#6a3346')); g.add_color_stop_rgba(1, *rgb('#1b1236')); c.set_source(g); c.fill()
    for x in range(-160, 1250, 62): c.rectangle(x, SAN_TRUOC + 16, 50, 200); c.set_source_rgba(.95, .6, .45, .13); c.fill()
    for x0, x1 in ((40, 345), (735, 1040)):       # phông vải tím sau loa (che khe hở)
        c.rectangle(x0, 1064, x1 - x0, SAN_SAU - 1060); g = cairo.LinearGradient(0, 1064, 0, SAN_SAU); g.add_color_stop_rgba(0, *rgb('#5a2f74')); g.add_color_stop_rgba(1, *rgb('#2a1748')); c.set_source(g); c.fill()
        for x in range(x0, x1, 26): c.rectangle(x, 1064, 11, SAN_SAU - 1060); c.set_source_rgba(.15, .05, .25, .35); c.fill()
        c.rectangle(x0 - 4, 1056, x1 - x0 + 8, 13); c.set_source_rgba(*rgb('#d8b45e')); c.fill()
    # hai giàn loa
    for x0, w in ((38, 228), (814, 228)):
        rrect(c, x0, 1052, w, 362, 16); g = cairo.LinearGradient(x0, 0, x0 + w, 0); g.add_color_stop_rgba(0, *rgb('#3a2a4f')); g.add_color_stop_rgba(.5, *rgb('#4e3a66')); g.add_color_stop_rgba(1, *rgb('#2c2040')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*rgb('#1a1230')); c.set_line_width(5); c.stroke()
        c.move_to(x0 + 6, 1238); c.line_to(x0 + w - 6, 1238); c.set_source_rgba(.1, .06, .18, 1); c.set_line_width(5); c.stroke()
        for y in (1066, 1400):
            for x in (x0 + 16, x0 + w - 16): _el(c, x, y, 5, 5); c.set_source_rgba(.85, .7, .5, 1); c.fill()
    for x0 in (252, 732): rrect(c, x0, 1288, 96, 118, 12); c.set_source_rgba(*rgb('#3b2c52')); c.fill_preserve(); c.set_source_rgba(*rgb('#1a1230')); c.set_line_width(4); c.stroke()
    # bệ DJ
    c.move_to(330, SAN_SAU + 10); c.line_to(352, BAN_Y + 20); c.line_to(728, BAN_Y + 20); c.line_to(750, SAN_SAU + 10); c.close_path(); g = cairo.LinearGradient(330, 0, 750, 0)
    for k, m in ((0, '#4b2a4c'), (.5, '#7d4358'), (1, '#43254a')): g.add_color_stop_rgba(k, *rgb(m))
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*rgb('#25143a')); c.set_line_width(5); c.stroke()
    for i in range(1, 9):                  # nẹp tre dọc
        x = 340 + i * 44; c.move_to(540 + (x - 540) * .9, BAN_Y + 26); c.line_to(x, SAN_SAU + 6); c.set_source_rgba(1, .75, .45, .16); c.set_line_width(9); c.stroke()
    # cổng tre
    for x in (-8, 1088):
        c.rectangle(x - 17, 470, 34, SAN_SAU - 460); g = cairo.LinearGradient(x - 17, 0, x + 17, 0); g.add_color_stop_rgba(0, *rgb('#d8b45e')); g.add_color_stop_rgba(1, *rgb('#7c5a2a')); c.set_source(g); c.fill()
        for y in range(520, 1390, 118): c.rectangle(x - 19, y, 38, 9); c.set_source_rgba(.42, .28, .1, 1); c.fill()
    for y, d in ((560, 26), (612, 16)):
        c.rectangle(-170, y - d / 2, 1420, d); g = cairo.LinearGradient(0, y - d / 2, 0, y + d / 2); g.add_color_stop_rgba(0, *rgb('#e3c06a')); g.add_color_stop_rgba(1, *rgb('#80592a')); c.set_source(g); c.fill()
        for x in range(-130, 1240, 126): c.rectangle(x, y - d / 2 - 1, 8, d + 2); c.set_source_rgba(.42, .28, .1, 1); c.fill()
    # đèn pha
    for x in (90, 270, 450, 630, 810, 990): rrect(c, x - 21, 612, 42, 48, 9); c.set_source_rgba(*rgb('#2b2140')); c.fill_preserve(); c.set_source_rgba(*rgb('#120c22')); c.set_line_width(3.5); c.stroke(); _el(c, x, 660, 19, 8); c.set_source_rgba(1, .97, .85, 1); c.fill()
    # đèn lồng
    for x, y, m in ((180, 742, '#ff5a4a'), (360, 722, '#ffb52e'), (720, 722, '#4fd0c0'), (902, 742, '#ff6fae')):
        c.move_to(x, 620); c.line_to(x, y - 44); c.set_source_rgba(.2, .12, .2, 1); c.set_line_width(3); c.stroke(); _el(c, x, y, 40, 44); g = cairo.RadialGradient(x, y, 4, x, y, 46); m0 = rgb(m); g.add_color_stop_rgba(0, 1, .96, .7, 1); g.add_color_stop_rgba(.55, *m0); g.add_color_stop_rgba(1, m0[0] * .7, m0[1] * .6, m0[2] * .6, 1); c.set_source(g); c.fill()
        for d in (-22, 0, 22): _el(c, x, y, abs(d) + .1, 44); c.set_source_rgba(.4, .1, .1, .35); c.set_line_width(2); c.stroke()
        for yy in (-46, 40): rrect(c, x - 17, y + yy, 34, 9, 3); c.set_source_rgba(*rgb('#e2b04a')); c.fill()
        for q in range(-2, 3): c.move_to(x + q * 5, y + 50); c.line_to(x + q * 6, y + 82); c.set_source_rgba(*rgb('#ffcf5a')); c.set_line_width(2.6); c.stroke()


def _day_bong():
    ms = ['#ffd75a', '#ff7a6b', '#7be0ff', '#a6f07a', '#ff9be0']; n = 0
    for x0, x1, y0, v in ((-90, 320, 505, 96), (320, 760, 505, 120), (760, 1170, 505, 96), (-90, 540, 900, 130), (540, 1170, 900, 130)):
        N = 9 if v < 125 else 13
        for i in range(N + 1):
            u = i / N; BONG.append((lerp(x0, x1, u), y0 - (0 if y0 < 600 else 150 * abs(2 * u - 1) * 0) + v * 4 * u * (1 - u) * .75, ms[n % 5], n)); n += 1
_day_bong(); BONG[:] = [b for b in BONG if b[1] < 700]


def _glow(r, mau):
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); d = np.sqrt(x * x + y * y) / r; a = np.clip(1 - d, 0, 1) ** 2.2; return a[..., None] * np.float32(mau)


class SanKhau:
    def __init__(s):
        tat = dict(suong=0.0, chat_lieu=0.0)
        s.l_troi = AS.Lop(_troi, z=6, mo=0, suong=0.0, k=1); s.l_xa = AS.Lop(_xa, z=3.2, mo=1.6, suong=0.0, k=1); s.l_dua = AS.Lop(_dua, z=1.9, mo=1.0, suong=0.0, k=2); s.l_san = AS.Lop(_co_dinh, z=1.0, mo=0, suong=0.0, k=2, chat_lieu=.45)
        s.sprites = {}; y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); s.xx, s.yy = x * 4, y * 4
        d = ((x * 4 - 540) / 800) ** 2 + ((y * 4 - 900) / 1220) ** 2; s.vig = cv2.merge([cv2.resize(np.clip(1.05 - .42 * d ** 1.3, .5, 1.05).astype(np.float32), (W, H))] * 3)
        s.gr = np.random.default_rng(7).normal(0, 1, (H // 2, W // 2)).astype(np.float32)

    # toạ độ cảnh → khung
    @staticmethod
    def pr(cam, x, y, z=1.0):
        p = 1 / z; ze = 1 + (cam['zoom'] - 1) * p; cx, cy = cam['tam_zoom']; return (x - cam['may_x'] * p - cx) * ze + cx + cam['rung'][0] * p, (y - cy) * ze + cy + cam['rung'][1] * p, ze

    def ctx(s, cam, z=1.0, nho=1):
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // nho, H // nho); c = cairo.Context(sf); c.scale(1 / nho, 1 / nho); x0, y0, ze = s.pr(cam, 0, 0, z); c.translate(x0, y0); c.scale(ze, ze); return sf, c
    @staticmethod
    def arr(sf): sf.flush(); return np.frombuffer(sf.get_data(), np.uint8).reshape(sf.get_height(), sf.get_stride() // 4, 4)[:, :sf.get_width()]

    def ve(s, T, cam, nv, den, dong=None, truoc=None, eq=None, nap=0.0, bong=(), khan_gia=None, sau=None):
        """nv(c, guong): vẽ nhân vật (gọi 2 lần: hình thật và bóng gương trên sàn). dong(c): vật động sau nhân vật (loa, bàn DJ). truoc(c): vật trước nhân vật. eq: 12 cột 0..1."""
        khung = np.zeros((H, W, 3), np.uint8); mx, Z, tam, rg = cam['may_x'], cam['zoom'], cam['tam_zoom'], cam['rung']
        for l in (s.l_troi, s.l_xa, s.l_dua): im, a, b = l.bien(mx, Z + 1e-6, tam, rg); AS._ghep(khung, im, a, b)
        den_troi = khung
        im, a, b = s.l_san.bien(mx, Z + 1e-6, tam, rg); AS._ghep(khung, im, a, b)
        sf, c = s.ctx(cam); s._dong(c, T, den, eq, nap); (dong(c) if dong else None); AS._ghep(khung, s.arr(sf))
        f = khung.astype(np.float32)
        # bản đồ sáng: trời giữ nguyên, sàn/đồ vật nhân đèn
        al = im[:, :, 3]; al4 = cv2.resize(al, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
        lm = np.empty((H // 4, W // 4, 3), np.float32); lm[:] = den['nen']
        for (x, y, rx, ry, mau, m) in den.get('vung', ()):
            X, Y, ze = s.pr(cam, x, y); q = ((s.xx - X) / (rx * ze)) ** 2 + ((s.yy - Y) / (ry * ze)) ** 2; lm += np.exp(-q * 1.4)[..., None] * np.float32(mau) * m
        lm = lm * al4 + (1 - al4) * (.82 + .3 * den.get('chop', 0)); f *= cv2.resize(lm, (W, H), interpolation=cv2.INTER_LINEAR)
        # bóng gương + bóng đổ
        if nv:
            sf, c = s.ctx(cam, nho=2); nv(c, True); g = s.arr(sf).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 2.2); g = cv2.resize(g, (W, H)); ys = s.pr(cam, 0, SAN_TRUOC)[1]; g[int(max(0, min(H, ys))):] = 0
            A = g[:, :, 3:] / 255 * .30; f = f * (1 - A) + g[:, :, :3] * .30
        if bong:
            m = np.zeros((H // 2, W // 2), np.uint8)
            for (x, y, rx, ry, dm) in bong: X, Y, ze = s.pr(cam, x, y); cv2.ellipse(m, (int(X / 2), int(Y / 2)), (max(1, int(rx * ze / 2)), max(1, int(ry * ze / 2))), 0, 0, 360, int(255 * dm), -1, cv2.LINE_AA)
            m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 5 * Z), (W, H)).astype(np.float32)[..., None] / 255; f *= 1 - .72 * m
        # tia đèn sau nhân vật (cộng sáng)
        f += s._tia(cam, den, T, 1.0)
        khung = np.clip(f, 0, 255).astype(np.uint8)
        if sau: sf, c = s.ctx(cam); sau(c); AS._ghep(khung, s.arr(sf))
        if nv:
            sf, c = s.ctx(cam); nv(c, False); a = s.arr(sf); ys, xs = np.where(a[::4, ::4, 3] > 0)
            if len(ys):
                y0, y1, x0, x1 = max(0, ys.min() * 4 - 24), min(H, ys.max() * 4 + 28), max(0, xs.min() * 4 - 24), min(W, xs.max() * 4 + 28)
                k = np.ascontiguousarray(khung[y0:y1, x0:x1]); AS._ghep(k, s._vien(a[y0:y1, x0:x1], den, Z)); khung[y0:y1, x0:x1] = k
        if truoc: sf, c = s.ctx(cam); truoc(c); AS._ghep(khung, s.arr(sf))
        f = khung.astype(np.float32); f += s._tia(cam, den, T, .22)
        khung = np.clip(f, 0, 255).astype(np.uint8)
        if khan_gia: sf, c = s.ctx(cam, .78, 2); s._khan_gia(c, T, khan_gia, den); g = cv2.resize(cv2.GaussianBlur(s.arr(sf), (0, 0), 1.2), (W, H)); AS._ghep(khung, g)
        return s._hau(khung, T, den)

    def _vien(s, a, den, Z):
        """Ánh đèn hai bên: viền màu trái/phải + hơi ám màu nền, mặt vẫn sáng rõ."""
        al = a[:, :, 3].astype(np.float32) / 255; f = a.astype(np.float32); L, R_ = den['vien']; hh, ww = al.shape; k = Z ** .5
        def lech(dx, dy): return cv2.warpAffine(al, np.float32([[1, 0, dx], [0, 1, dy]]), (ww, hh))
        f[:, :, :3] *= np.float32(den.get('am', (1.0, .97, .97)))
        for mau, dx in ((L, 7 * k), (R_, -7 * k)):
            v = np.clip(al - lech(dx, 4 * k), 0, 1); v = cv2.GaussianBlur(v, (0, 0), 2.2 * k) * al; v = np.clip(v * 1.5, 0, .9)[..., None]; f[:, :, :3] = f[:, :, :3] * (1 - v) + np.float32(mau) * 255 * v * al[..., None]
        return np.clip(f, 0, 255).astype(np.uint8)

    def _tia(s, cam, den, T, he):
        h4, w4 = H // 4, W // 4; o = np.zeros((h4, w4, 3), np.float32)
        for (x, goc, mo, mau, m) in den.get('tia', ()):
            if m <= 0.01: continue
            X, Y, ze = s.pr(cam, x, 655); X, Y = X / 4, Y / 4; dx, dy = s.xx / 4 - X, s.yy / 4 - Y; ca, sa = math.cos(goc), math.sin(goc); doc = dx * sa + dy * ca; ngang = np.abs(dx * ca - dy * sa); r = 3.5 * ze + np.maximum(doc, 0) * mo
            b = np.clip(1 - ngang / r, 0, 1) ** 1.1 * (doc > 0) * np.exp(-np.maximum(doc, 0) / (330 * ze)) * np.clip(doc / 4, 0, 1); o += b[..., None] * np.float32(mau) * (m * 120)
        for (x, y, m, n) in BONG:                    # bóng đèn dây
            X, Y, ze = s.pr(cam, x, y); sang = den.get('bong', lambda n: 1.0)(n)
            if -60 < X < W + 60 and -60 < Y < H and sang > .03 and he > .5: s._cong(o, _spr(s, m, int(11 * ze)), X / 4, Y / 4, sang * 210)
        if he > .5:
            for x in (90, 270, 450, 630, 810, 990): X, Y, ze = s.pr(cam, x, 660); s._cong(o, _spr(s, '#fff2d0', int(16 * ze)), X / 4, Y / 4, 90 + 90 * den.get('chop', 0))
            for x, y, m in ((180, 742, '#ff5a4a'), (360, 722, '#ffb52e'), (720, 722, '#4fd0c0'), (902, 742, '#ff6fae')): X, Y, ze = s.pr(cam, x, y); s._cong(o, _spr(s, m, int(34 * ze)), X / 4, Y / 4, 105)
        return cv2.resize(cv2.GaussianBlur(o, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_LINEAR) * he
    @staticmethod
    def _cong(o, g, x, y, m):
        r = g.shape[0] // 2; x0, y0 = int(x) - r, int(y) - r; a, b, c_, d = max(0, y0), min(o.shape[0], y0 + 2 * r + 1), max(0, x0), min(o.shape[1], x0 + 2 * r + 1)
        if a < b and c_ < d: o[a:b, c_:d] += g[a - y0:b - y0, c_ - x0:d - x0] * m

    def _dong(s, c, T, den, eq, nap):
        for i, (x, y, r) in enumerate(LOA):                  # màng loa phập phồng theo trống
            q = 1 + .10 * nap; _el(c, x, y, r + 7, r + 7); c.set_source_rgba(*rgb('#171028')); c.fill(); _el(c, x, y, r, r); c.set_source_rgba(*rgb('#6d5a86')); c.set_line_width(5); c.stroke()
            _el(c, x, y, r * .86 * q, r * .86 * q); g = cairo.RadialGradient(x, y, 3, x, y, r); g.add_color_stop_rgba(0, *rgb('#4a3a63')); g.add_color_stop_rgba(.7, *rgb('#2a1f40')); g.add_color_stop_rgba(1, *rgb('#5a4778')); c.set_source(g); c.fill()
            _el(c, x, y, r * .36 * q, r * .36 * q); g = cairo.RadialGradient(x - r * .1, y - r * .12, 1, x, y, r * .36); g.add_color_stop_rgba(0, 1, .8, .5, 1); g.add_color_stop_rgba(1, .75, .35, .3, 1); c.set_source(g); c.fill()
        b, g_, r_ = den['led']
        if eq is not None:                                    # cột nhạc trên bệ DJ
            for i, v in enumerate(eq):
                n = int(round(1 + 8 * v)); x = 384 + i * 26.6
                for j in range(9):
                    on = j < n; m = (r_, g_, b) if j < 6 else (1, .85, .3); rrect(c, x, 1352 - j * 30, 20, 22, 5); c.set_source_rgba(*(m if on else (.16, .08, .2)), 1 if on else .8); c.fill()

    def ban_dj(s, c, T, quay=1.0, nap=0.0):
        """Mặt bàn + hai mẹt tre làm đĩa xoay (vẽ trước DJ)."""
        rrect(c, 318, BAN_Y - 6, 444, 46, 14); g = cairo.LinearGradient(0, BAN_Y - 6, 0, BAN_Y + 40); g.add_color_stop_rgba(0, *rgb('#e8b467')); g.add_color_stop_rgba(1, *rgb('#94572f')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*rgb('#3b1f33')); c.set_line_width(4.5); c.stroke()
        for x, d in ((408, 1), (672, -1)):
            c.save(); c.translate(x, BAN_Y - 8); c.scale(1, .34); _el(c, 0, 8, 84, 84); c.set_source_rgba(.2, .1, .15, .6); c.fill(); _el(c, 0, 0, 82, 82); c.set_source_rgba(*rgb('#e9c679')); c.fill_preserve(); c.set_source_rgba(*rgb('#7a4d22')); c.set_line_width(7); c.stroke(); c.rotate(d * quay * 6.0)
            for q in range(5): _el(c, 0, 0, 16 + q * 13, 16 + q * 13); c.set_source_rgba(.55, .36, .14, .7); c.set_line_width(3); c.stroke()
            for q in range(8): a = q * math.pi / 4; c.move_to(12 * math.cos(a), 12 * math.sin(a)); c.line_to(76 * math.cos(a), 76 * math.sin(a)); c.set_source_rgba(.55, .36, .14, .55); c.set_line_width(4); c.stroke()
            c.move_to(20, 0); c.line_to(74, 0); c.set_source_rgba(.85, .2, .2, 1); c.set_line_width(9); c.stroke(); _el(c, 0, 0, 13, 13); c.set_source_rgba(.85, .2, .2, 1); c.fill(); c.restore()

    def _khan_gia(s, c, T, kg, den):
        """Khán giả tí hon: bóng tối viền đèn, giơ que sáng, nhún theo phách. kg: dict(nay=hàm(i)->độ nảy px, tay=0..1)."""
        r = random.Random(21); ms = ['#ff5fa8', '#5fe3ff', '#ffe15a', '#9cff7a', '#c79bff']; b, g_, r_ = den['vien'][1]
        for hang, (y0, s0, n) in enumerate(((1800, .74, 13), (1872, .95, 11))):
            for i in range(n):
                x = -170 + (i + .5 * (hang % 2) + r.uniform(-.15, .15)) * 1420 / n; k = s0 * r.uniform(.9, 1.1); loai = r.randrange(3); y = y0 - kg['nay'](i + hang * 3) * k; a = r.uniform(-.25, .25) + .22 * math.sin(T * math.pi + i); mm = rgb(ms[(i + hang) % 5]); co = r.random() < .62
                c.save(); c.translate(x, y); c.scale(k, k); c.set_source_rgba(*rgb('#150c33'))
                if co and kg['tay'] > .05:
                    c.save(); c.translate(34, 6); c.rotate(a); L = 78 * kg['tay']; c.move_to(0, 0); c.line_to(6, -L); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
                    for w, al in ((22, .22), (13, .45)): c.move_to(6, -L - 6); c.line_to(9, -L - 62); c.set_source_rgba(*mm[:3], al); c.set_line_width(w); c.stroke()
                    c.move_to(6, -L - 6); c.line_to(9, -L - 62); c.set_source_rgba(min(1, mm[0] + .4), min(1, mm[1] + .4), min(1, mm[2] + .4), 1); c.set_line_width(6.5); c.stroke(); c.restore()
                c.set_source_rgba(*rgb('#1a1040')); _than_gao(c); c.fill_preserve(); c.set_source_rgba(r_, g_, b, .75); c.set_line_width(3.2); c.stroke()
                if loai == 0:
                    c.move_to(0, -98); c.curve_to(-18, -74, -42, -50, -62, -40); c.curve_to(-30, -30, 30, -30, 62, -40); c.curve_to(42, -50, 18, -74, 0, -98); c.close_path(); c.set_source_rgba(*rgb('#23154c')); c.fill_preserve(); c.set_source_rgba(r_, g_, b, .85); c.stroke()
                elif loai == 1: c.move_to(-33, -26); c.line_to(33, -26); c.set_source_rgba(r_, g_, b, .5); c.set_line_width(11); c.stroke()
                c.restore()

    def _hau(s, khung, T, den):
        nho = cv2.resize(khung, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32); q = np.clip(nho - 165, 0, 90); q = cv2.GaussianBlur(q, (0, 0), 5) * .55 + cv2.GaussianBlur(q, (0, 0), 16) * .75      # toả sáng
        ch = den.get('chop', 0); f = cv2.scaleAdd(cv2.resize(q, (W, H)), .75 + .5 * ch, khung.astype(np.float32)); f = cv2.multiply(f, s.vig)
        if ch > 0: f = cv2.add(f, tuple(v * ch for v in den.get('mau_chop', (60, 40, 70))) + (0,))
        l = cv2.transform(f, np.full((1, 3), 1 / 3, np.float32)); l = cv2.merge([l, l, l]); f = cv2.addWeighted(f, 1.12, l, -.12, 0)
        o = int(T * 997) % 97; g = cv2.resize(np.roll(np.roll(s.gr, o, 0), o * 3, 1), (W, H)); f = cv2.scaleAdd(cv2.merge([g, g, g]), 2.0, f)
        du = np.maximum(f, np.float32(222)) - np.float32(222)      # KHÔNG dùng cv2.max(ảnh 3 kênh, số): số chỉ áp vào kênh đầu, ảnh ám xanh ô liu
        return np.clip(cv2.scaleAdd(du, -.6, f), 0, 255).astype(np.uint8)


def _spr(s, mau, r):
    k = (mau, max(3, r))
    if k not in s.sprites: m = rgb(mau); s.sprites[k] = _glow(k[1], (m[2], m[1], m[0]))
    return s.sprites[k]
