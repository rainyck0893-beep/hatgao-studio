"""RUỘNG MUỐI lúc nắng xế (Tập 10, Duet 23/12): bối cảnh 'ruong_muoi', nhân vật Hạt Muối, cục cơm biết đi, núi muối, vòi nước cong.
    import ruong_muoi as RM
    RM.lay()                                  # AS.Canh (dựng khoảng 6 giây); sàn y 1420..1920, chân nhân vật y ≈ 1590
    RM.muoi(c, x, y, s, p, bc, look, chop, t, no=0)     # Hạt Muối: khối tinh thể vuông, cài sao biển cam; p: tư thế dieu_nhay; no 0..1 căng nước
    RM.com_nv(c, x, y, p, ...)                # cục cơm Hạt Gạo (Tập 9) có chân
    RM.nui(c, x, y, w, h, t)                  # núi muối
    RM.voi(c, x0, y0, x1, y1, t, a, day)      # vòi nước cong từ điểm này sang điểm kia"""
import math, random
import cairocffi as cairo
from core import rgb, ease, lerp, H
import anh_sang as AS, nen_chi_tiet as N, dieu_nhay as D, boi_canh as BC
from nang_cap import INK, _el, _chi, mat2, non_la
from dao_cu import gao_com

CT, SUN, SAN = 830, (250, 700), 1590
AS.BANG_MAU['ruong_muoi'] = dict(dinh='#3a57b4', giua='#ee8f86', chan='#ffcf74', nang='#fff1bb', may_sang='#ffb79c', may_toi='#8d72b4')
_C = {}


def _g(c, x0, y0, x1, y1, *st):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for k, m in st: g.add_color_stop_rgba(k, *(rgb(m) if isinstance(m, str) else m))
    c.set_source(g)


def dong(c, x, y, w, h, r, sang='#fff6ea', giua='#f3dfe4', toi='#a58fc0', vien=0.0):
    """Một đống muối hình nón, sườn hơi lõm, nắng trái."""
    def d():
        c.move_to(x - w / 2, y); c.curve_to(x - w * .33, y - h * .22, x - w * .17, y - h * 1.0, x, y - h); c.curve_to(x + w * .17, y - h * 1.0, x + w * .33, y - h * .22, x + w / 2, y)
        c.curve_to(x + w * .3, y + h * .07, x - w * .3, y + h * .07, x - w / 2, y); c.close_path()
    d(); _g(c, x - w * .4, 0, x + w * .42, 0, (0, sang), (.45, giua), (1, toi)); c.fill_preserve(); c.save(); c.clip()
    for _ in range(int(20 + w * .22)):                               # vệt muối chảy
        a = r.uniform(-1, 1); y0 = y - h * r.uniform(.1, .85); xx = x + a * w * .42 * (1 - (y - y0) / h); L = h * r.uniform(.05, .16)
        c.move_to(xx, y0); c.line_to(xx + a * L * .55, y0 + L); c.set_source_rgba(*((1, 1, 1, .5) if a < .1 else (.45, .36, .62, .22))); c.set_line_width(max(1.2, w * .008)); c.stroke()
    c.restore()
    if vien: d(); c.set_source_rgba(*INK, .9); c.set_line_width(vien); c.stroke()


def quat(c, x, y, r, t):
    """Quạt gió bơm nước ruộng muối: 6 cánh vải."""
    for i in range(6):
        a = t * 1.5 + i * math.pi / 3; ca, sa = math.cos(a), math.sin(a); cb, sb = math.cos(a + .42), math.sin(a + .42)
        c.move_to(x + r * .16 * ca, y + r * .16 * sa); c.line_to(x + r * ca, y + r * sa); c.line_to(x + r * .93 * cb, y + r * .93 * sb); c.close_path(); c.set_source_rgba(*rgb('#ffe9d2' if i % 2 else '#f26a52')); c.fill_preserve(); c.set_source_rgba(.35, .2, .3, .8); c.set_line_width(2.5); c.stroke()
        c.move_to(x, y); c.line_to(x + r * ca, y + r * sa); c.set_source_rgba(.36, .22, .24, 1); c.set_line_width(4.5); c.stroke()
    _el(c, x, y, r * .1, r * .1); c.set_source_rgba(.36, .22, .24, 1); c.fill()


def _xa(c):
    r = random.Random(3); c.save(); c.scale(.5, .5); N.hang_cay(c, -380, 2500, CT * 2 - 6, r, cao=(90, 190)); c.restore()
    for x, h, rr in ((60, 170, 46), (430, 130, 36), (690, 150, 40)):
        c.move_to(x - 13, CT); c.line_to(x, CT - h); c.line_to(x + 13, CT); c.set_source_rgba(.36, .22, .24, 1); c.set_line_width(5); c.stroke()


def _hang(c, ds, seed, bo):
    r = random.Random(seed)
    for x, y, w, h in ds: dong(c, x, y, w, h, r)
def _bo(c, y, day, mau='#7a4c58', mau2='#4d3252'):
    c.rectangle(-200, y, 1500, day); _g(c, 0, y, 0, y + day, (0, mau), (1, mau2)); c.fill(); c.rectangle(-200, y, 1500, max(2, day * .16)); c.set_source_rgba(1, .82, .66, .75); c.fill()


def _x3(c): _bo(c, 872, 9); _hang(c, [(x, 874, 58, 46) for x in range(-130, 1240, 96)], 5, 0)
def _x2(c):
    _bo(c, 948, 15); _hang(c, [(x + 30, 954, 122, 96) for x in (-150, 30, 210, 390, 590, 1010, 1190)], 7, 0)
def _x1(c):
    _bo(c, 1092, 26); _hang(c, [(-60, 1102, 260, 210), (330, 1104, 220, 170), (1130, 1102, 300, 230)], 9, 0)
    c.move_to(905, 1100); c.line_to(940, 760); c.line_to(975, 1100); c.move_to(916, 1000); c.line_to(964, 1000); c.set_source_rgba(.33, .2, .24, 1); c.set_line_width(11); c.stroke()
def _san(c):
    """Sàn ruộng: đất ẩm tím nâu, váng muối trắng, vũng nước hắt nắng."""
    r = random.Random(12)
    c.move_to(-200, 1330)
    for i in range(16): c.line_to(-200 + i * 100, 1322 + 9 * math.sin(i * 1.7))
    c.line_to(1300, H); c.line_to(-200, H); c.close_path(); _g(c, 0, 1320, 0, H, (0, '#b56f63'), (.25, '#93565f'), (.62, '#6a3e5c'), (1, '#43284e')); c.fill()
    c.move_to(-200, 1330)
    for i in range(16): c.line_to(-200 + i * 100, 1322 + 9 * math.sin(i * 1.7))
    c.set_source_rgba(1, .86, .68, .9); c.set_line_width(7); c.stroke()
    for x, y, rx, ry in ((150, 1440, 230, 20), (900, 1400, 260, 17), (560, 1690, 330, 30), (30, 1800, 260, 34), (1080, 1810, 290, 36), (420, 1385, 120, 9)):
        _el(c, x, y + 4, rx + 8, ry + 6); c.set_source_rgba(1, .95, .95, .55); c.fill(); _el(c, x, y, rx, ry); _g(c, x - rx, 0, x + rx, 0, (0, '#ffc07a'), (.5, '#f59a92'), (1, '#8d7cc4')); c.fill()
        c.move_to(x - rx * .6, y - ry * .2); c.line_to(x + rx * .2, y - ry * .2); c.set_source_rgba(1, 1, .92, .75); c.set_line_width(4); c.stroke()
    for _ in range(300):
        y = 1335 + 580 * r.random() ** .8; x = r.uniform(-180, 1260); q = 1 + (y - 1330) / 300
        _el(c, x, y, r.uniform(2, 7) * q, r.uniform(.8, 2.0) * q); c.set_source_rgba(1, .92, .95, r.uniform(.15, .6)); c.fill()
def _gan(c):
    r = random.Random(2); dong(c, -60, 1990, 560, 330, r); dong(c, 1190, 2010, 520, 300, r)
    c.move_to(1010, 1960); c.line_to(1160, 1560); c.set_source_rgba(*rgb('#8a5a33')); c.set_line_width(22); c.stroke()


def lay():
    if 'r' not in _C:
        cu = AS.Lop.mau_suong; AS.Lop.mau_suong = AS._hex('#ffc9a0')
        _C['r'] = AS.Canh(AS.troi(mat_troi=SUN, chan_troi=CT, bang_mau='ruong_muoi', seed=6, mau_nuoc=.8),
                          lop=[AS.Lop(_xa, z=6, mat_nuoc=CT, phan_chieu=.6, chat_lieu=.4, suong=.35), AS.Lop(_x3, z=4, mat_nuoc=880, phan_chieu=.6, suong=.16, mo=.8), AS.Lop(_x2, z=2.6, mat_nuoc=962, phan_chieu=.6, suong=.07, mo=.9),
                               AS.Lop(_x1, z=1.7, mat_nuoc=1116, phan_chieu=.6, suong=.0, mo=.9, chat_lieu=.3), AS.Lop(_san, z=1.0, mo=0, chat_lieu=.9)],
                          truoc=[AS.Lop(_gan, z=.6, chat_lieu=.3)], chan_troi=CT, mat_troi=SUN, mau_nuoc_xa='#ffc79a', mau_nuoc_gan='#7d72c0', hao_quang=.24, bao_hoa=1.16, toi_vien=.25, mep_lien=True)
        AS.Lop.mau_suong = cu
    return _C['r']


# ------------------------------------------------------------------ núi muối, tinh thể, vòi nước
def hat_kl(c, x, y, r, rot, a=1.0):
    """Hạt muối: khối vuông nhỏ trong veo, có viền."""
    c.save(); c.translate(x, y); c.rotate(rot); c.rectangle(-r, -r, 2 * r, 2 * r); _g(c, -r, -r, r, r, (0, (1, 1, 1, a)), (1, (.72, .84, 1, a))); c.fill_preserve(); c.set_source_rgba(.42, .45, .72, .9 * a); c.set_line_width(max(1.5, r * .22)); c.stroke(); c.restore()
def lap_lanh(c, x, y, r, a=1.0):
    c.save(); c.translate(x, y); c.move_to(0, -r)
    for i in range(4):
        q = i * math.pi / 2; c.curve_to(.1 * r * math.sin(q), -.1 * r * math.cos(q), .1 * r * math.cos(q), .1 * r * math.sin(q), r * math.cos(q) if i % 2 == 0 else r * math.cos(q), r * math.sin(q))
    c.close_path(); c.set_source_rgba(1, 1, 1, a); c.fill(); c.restore()
def nui(c, x, y, w, h, t):
    dong(c, x, y, w, h, random.Random(41), '#ffffff', '#fbe9ea', '#b49fd2', 5)
    r = random.Random(8)
    for i in range(16):
        a = r.uniform(-.8, .8); v = r.uniform(.12, .9); xx = x + a * w * .42 * (1 - v) ; yy = y - h * v * .95; q = max(0, math.sin(t * 3 + i * 1.9)) ** 4
        if q > .05: lap_lanh(c, xx, yy, 20 * q, q)
    for i in range(12): hat_kl(c, x + r.uniform(-.54, .54) * w, y + r.uniform(-6, 26), r.uniform(6, 13), r.uniform(0, 1.5))
def voi(c, x0, y0, x1, y1, t, a=1.0, day=20, cao=130, k0=0.0, k1=1.0):
    """Vòi nước cong từ (x0, y0) sang (x1, y1); k0..k1: đoạn đang có nước."""
    if a <= 0 or k1 <= k0: return
    P = lambda k: (lerp(x0, x1, k), lerp(y0, y1, k) - cao * 4 * k * (1 - k) + 5 * math.sin(k * 16 - t * 26))
    ks = [k0 + (k1 - k0) * i / 18 for i in range(19)]
    for w, m in ((day + 9, (.16, .36, .66, .9 * a)), (day, (.38, .74, .98, a)), (day * .38, (.9, .98, 1, .95 * a))):
        c.move_to(*P(ks[0]))
        for k in ks[1:]: c.line_to(*P(k))
        c.set_source_rgba(*m); c.set_line_width(w); c.set_line_cap(1); c.set_line_join(1); c.stroke()
    for i in range(9):
        k = (i / 9 + t * 1.8) % 1
        if k0 < k < k1: px, py = P(k); s = -1 if i % 2 else 1; _el(c, px + s * day * .3, py - day * (.8 + .5 * math.sin(i * 2)), 7, 8); c.set_source_rgba(.5, .84, 1, a); c.fill_preserve(); c.set_source_rgba(.16, .36, .66, .8 * a); c.set_line_width(2); c.stroke()
def xit(c, x, y, ang, L, t, a=1.0, day=16, seed=0):
    """Tia nước xịt thẳng ra ngoài rồi rơi thành giọt."""
    f = lambda k: (x + L * k * math.cos(ang), y + L * k * math.sin(ang) + 170 * k * k)
    for w, m in ((day + 8, (.16, .36, .66, .85 * a)), (day, (.42, .78, 1, a)), (day * .35, (.93, .99, 1, a))):
        for i in range(7): c.move_to(*f(i / 9)); c.line_to(*f((i + 1) / 9)); c.set_source_rgba(*m); c.set_line_width(w * (1 - i / 9)); c.set_line_cap(1); c.stroke()
    r = random.Random(seed)
    for i in range(9):
        k = (r.random() + t * 1.6) % 1 * .9 + .45; px, py = f(k); q = r.uniform(5, 10) * (1.5 - k); _el(c, px + r.uniform(-22, 22), py + r.uniform(-22, 22), max(1, q), max(1, q * 1.15)); c.set_source_rgba(.55, .87, 1, .95 * a); c.fill_preserve(); c.set_source_rgba(.16, .36, .66, .8 * a); c.set_line_width(2); c.stroke()
def bung(c, x, y, T, t0, n=60, luc=1.0, seed=1, dur=1.3):
    """Muối bung tung toé: tinh thể xoay + bụi trắng."""
    u = T - t0
    if not 0 <= u < dur: return
    r = random.Random(seed)
    for i in range(10):
        a = math.pi * (1 + i / 9); d = 330 * luc * (1 - math.exp(-u * 5)); q = (70 + 150 * u) * luc ** .5; g = cairo.RadialGradient(x + d * math.cos(a), y + d * .62 * math.sin(a), 3, x + d * math.cos(a), y + d * .62 * math.sin(a), q)
        g.add_color_stop_rgba(0, 1, .97, .97, .85 * (1 - u / dur) ** 1.3); g.add_color_stop_rgba(1, 1, .95, 1, 0); _el(c, x + d * math.cos(a), y + d * .62 * math.sin(a), q, q); c.set_source(g); c.fill()
    for i in range(n):
        a = math.radians(r.uniform(-172, -8)); v = r.uniform(500, 1500) * luc; px, py = x + v * math.cos(a) * u, y + v * math.sin(a) * u + 1250 * u * u
        hat_kl(c, px, py, r.uniform(6, 15), r.uniform(0, 3) + u * r.uniform(-12, 12), min(1, (dur - u) * 3))


# ------------------------------------------------------------------ Hạt Muối
D.LOAI['muoi'] = dict(vai=(34, 10), hong=(15, 38), cao=68, tay=30, chan=31, day=4.8, non=(0, -4, .7), tran=(-30, 30), mat=(1, 14, 1.06), co=44)
_NO = [0.0]; _than_cu = D._than


def _than_moi(c, loai, t):
    if loai != 'muoi': return _than_cu(c, loai, t)
    no = _NO[0]; k = 1 + .55 * no; w, h, r = 34 * k, 36 * (1 + .22 * no), 11 + 24 * no; d = 13 * (1 - .75 * no); oy = -10 * no
    def hop(dx=0, dy=0):
        c.new_sub_path()
        for ax, ay, a0 in ((w - r, -h + r, -90), (w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180)): c.arc(ax + dx, ay + 2 + oy + dy, r, math.radians(a0), math.radians(a0 + 90))
        c.close_path()
    def sao_bien():                                                  # sao biển cam cài góc đầu (dấu nhận diện)
        c.save(); c.translate(-w * .62, -h - d * .35 + oy + 1); c.rotate(-.35 + .07 * math.sin(t * 6)); q = []
        for i in range(10): a = -math.pi / 2 + i * math.pi / 5; rr = 19 if i % 2 == 0 else 9.5; q.append((rr * math.cos(a), rr * math.sin(a)))
        m = [((q[i][0] + q[(i + 1) % 10][0]) / 2, (q[i][1] + q[(i + 1) % 10][1]) / 2) for i in range(10)]; c.move_to(*m[-1])
        for i in range(10): x0, y0 = c.get_current_point(); c.curve_to(x0 + (q[i][0] - x0) * .8, y0 + (q[i][1] - y0) * .8, m[i][0] + (q[i][0] - m[i][0]) * .8, m[i][1] + (q[i][1] - m[i][1]) * .8, *m[i])
        c.close_path(); _g(c, 0, -19, 0, 19, (0, '#ffb04a'), (1, '#f2603c')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(2.3); c.stroke()
        for i in range(5): a = -math.pi / 2 + i * 2 * math.pi / 5; _el(c, 8 * math.cos(a), 8 * math.sin(a), 1.8, 1.8); c.set_source_rgba(1, .93, .75, 1); c.fill()
        c.restore()
    if d > 4:                                                        # mặt trên + mặt bên của khối tinh thể
        y0 = -h + 2 + oy; c.move_to(-w + 5, y0 + 3); c.line_to(-w + 5 + d, y0 - d); c.line_to(w + d - 3, y0 - d); c.line_to(w + d, y0 - d + 3); c.line_to(w + d, h + oy - d + 0); c.line_to(w - 3, h + oy - 1); c.close_path()
        _g(c, 0, y0 - d, 0, h, (0, '#ffffff'), (.25, '#d5e6ff'), (1, '#8f9fe0')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(2.4); c.stroke(); c.move_to(w - 3, y0 + 3); c.line_to(w + d - 1, y0 - d + 1); c.stroke()
    hop(); g = cairo.LinearGradient(-w, -h, w, h)
    for q, m in ((0, '#ffffff'), (.45, '#e6f1ff'), (1, '#a9c4f6')): g.add_color_stop_rgba(q, *rgb(m))
    c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    if no > 0:                                                       # nước óc ách trong bụng
        yy = h + oy - 2 * h * (.18 + .55 * no); c.move_to(-w - 2, h + 9)
        for i in range(13): x = -w - 2 + i * (2 * w + 4) / 12; c.line_to(x, yy + 3.2 * math.sin(i * .9 + t * 9))
        c.line_to(w + 2, h + 9); c.close_path(); _g(c, 0, yy, 0, h, (0, (.45, .82, 1, .75)), (1, (.2, .5, .95, .8))); c.fill()
        for i in range(5): q = (t * .8 + i * .21) % 1; _el(c, -w * .7 + i * w * .35, h - 6 - (h - yy) * q, 2.6, 2.6); c.set_source_rgba(1, 1, 1, .8 * (1 - q)); c.fill()
    c.move_to(-w + 7, -h + 14 + oy); c.line_to(-w + 7, -h + 34 + oy); c.move_to(-w + 13, -h + 9 + oy); c.line_to(-w + 24, -h + 9 + oy); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(4.5); c.set_line_cap(1); c.stroke()
    c.move_to(w * .35, h + 4 + oy); c.line_to(w + 2, h * .1 + oy); c.set_source_rgba(1, 1, 1, .5); c.set_line_width(5); c.stroke(); c.restore(); hop(); c.set_source_rgba(*INK); c.set_line_width(2.6); c.stroke(); sao_bien(); c.new_path()
D._than = _than_moi


def muoi(c, x, y, s, p, bc='vui', look=(0, 0), chop=0.0, t=0.0, no=0.0):
    _NO[0] = no; D.LOAI['muoi']['vai'] = (34 * (1 + .55 * no), 10 - 8 * no); D.LOAI['muoi']['mat'] = (1 - 12 * no, 14 * (1 + .15 * no), 1.06 + .12 * no)
    D.ve(c, 'muoi', x, y, s, p, bc, look, chop, (), t)
    for i in range(3):
        q = max(0, math.sin(t * 3.2 + i * 2.1)) ** 6
        if q > .05: lap_lanh(c, x + (-46, 44, 20)[i] * s / 100 * (1 + .4 * no), y - (96, 70, 128)[i] * s / 100 - p['h'] * s / 100, 17 * q * s / 130, q)
    _NO[0] = 0.0


# ------------------------------------------------------------------ cục cơm biết đi (Hạt Gạo sau khi nở, Tập 9)
def tam_com(y, p, sq=1.0, h=0.0, chan=1.0): return y - h - 66 * chan * min(1, p * 1.2) - 200 * p * sq
def com_nv(c, x, y, p, bc='vui', look=(0, 0), chop=0.0, t=0.0, tay=(0, 0), rot=0.0, sq=1.0, h=0.0, chan=(0, 0), non=0.0, muoi_=0.0, co_chan=1.0, lac=0.0, rung=0.0):
    """x, y: điểm sàn; chan: độ nhấc từng bàn chân; rot: xoay quanh tâm (lăn); non < -900: không nón; muoi_ 0..1 dính muối."""
    cy = tam_com(y, p, sq, h, co_chan); xx = x + rung * math.sin(t * 60)
    c.save(); c.translate(xx, cy); c.rotate(rot)
    if co_chan > 0:
        for i, sd in enumerate((-1, 1)):
            fx, fy = sd * 74 * p + sd * 6, (y - h - cy) - chan[i]
            _chi(c, sd * 62 * p, 150 * p * sq, fx, fy - 8, sd * 5, day=13 * max(.5, p), tay='tron'); _el(c, fx + sd * 8, fy - 6, 24 * max(.5, p), 13 * max(.5, p)); c.set_source_rgba(*INK); c.fill()
    if lac: c.transform(cairo.Matrix(1, 0, lac, 1, 0, 0))
    gao_com(c, 0, 0, p, bc, look, chop, t, tay, non, sq)
    if muoi_ > 0:
        r = random.Random(17)
        for i in range(46):
            a = r.uniform(0, 6.28); d = math.sqrt(r.uniform(.25, 1.0)); px, py = 215 * p * d * math.cos(a), 195 * p * sq * d * math.sin(a)
            if abs(px) < 108 * p and -78 * p < py < 62 * p: continue
            if r.random() < muoi_: hat_kl(c, px, py, r.uniform(7, 13) * (.4 + .6 * p), r.uniform(0, 1.6))
    c.restore()
