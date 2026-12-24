"""TẬP 12 – NGÔI NHÀ BÁNH MÌ (kịch bản bản 8, 32 giây, 120 BPM, bài 3 'Xe Đẩy Leng Keng'). Ca sáng 24/12/2026.
Chạy (đứng trong engine/):  export PYTHONPATH=.:<thư mục này>
  python3 <thư mục này>/bai_banhmi.py nhac.wav ; python3 render_song_song.py ep12_banhmi kt.mp4 4
  ffmpeg -i kt.mp4 -i nhac.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k ra.mp4      # nhạc đã -14 LUFS"""
import math, random
import numpy as np, cv2
import cairocffi as cairo
from core import rgb, rrect, FONT
from fx import pop_text, zzz
from nang_cap import hau_ky, cham, ve_chu_len, phu_de, gao2, nep2, non_la, _chi, _el
import boi_canh as BC, nang_cap as NC, dieu_nhay as D, ruong_muoi as RM, do_ve_tap12 as V
HN, SUN = BC.THONG_TIN['san_vuon']['huong_nang'], BC.THONG_TIN['san_vuon']['mat_troi']
BC.chuan_moi(); NC.bat_hinh_moi(HN)
MOOD, BPM, PH = 'vui', 120, .5
Y, X, W, H, _SAN = 1490, 490, 740, 900, []            # mặt sân, tâm nhà, bề ngang, bề cao nhà
YC = 300                                              # tâm hộp chữ
INK = V.INK


def kep(x, a=0.0, b=1.0): return min(b, max(a, x))
def em(x): x = kep(x); return x * x * (3 - 2 * x)
def bat(x): x = kep(x); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2      # bật quá đà rồi về
def tr(a, b, k): return a + (b - a) * k
def nh(t, a=.05, ph=PH): return 1 + a * math.sin(t * 2 * math.pi / ph)
def san():
    if not _SAN: _SAN.append(V.san(hinh_moi=True))
    return _SAN[0]


def G(c, x, y, s, bc='vui', wx=1.0, bot_=0.0, **k):
    """Hạt Gạo, y = dưới bàn chân. wx: phình bề ngang (bụng no). bot_: lấm bột."""
    sq = k.get('squash', 1.0); c.save(); c.translate(x, y); c.scale(wx, 1); gao2(c, 0, -s * .72 * sq, s, bc, **k)
    if bot_:
        c.translate(0, -s * .72 * sq); c.rotate(k.get('rot', 0)); c.scale(s / 100, s / 100)
        for a, b, r in ((-24, -8, 6.5), (20, 28, 7), (-12, 34, 5), (26, -14, 4.5), (4, 8, 3)):
            _el(c, a, b, r, r * .72); c.set_source_rgba(.86, .76, .64, bot_); c.fill_preserve(); c.set_source_rgba(.62, .48, .36, .8 * bot_); c.set_line_width(1.1); c.stroke()
    c.restore()


def tay_truoc(c, x, y, s, ds, rot=0.0):
    """Tay vẽ TRƯỚC thân: ds = [(vai x, vai y, bàn tay x, bàn tay y, độ cong)] toạ độ cục bộ (thân cao 100)."""
    c.save(); c.translate(x, y - s * .72); c.rotate(rot); c.scale(s / 100, s / 100)
    for a in ds: _chi(c, *a, day=4.6)
    c.restore()


def N(c, x, y, s, t, rot=0.0, bong=True, sq=0.0, **k):
    """Hạt Nếp ngủ khò, bong bóng mũi phập phồng."""
    q = .5 + .5 * math.sin(t * 2 * math.pi / 1.5); kk = dict(squash=1 + .035 * (q - .5) - sq, rot=rot, t=t * .4); kk.update(k)
    nep2(c, x, y - s * .5, s, 'vui', (0, 0), 1.0, **kk)
    if bong:
        c.save(); c.translate(x, y - s * .5); c.rotate(rot); r = s * (.07 + .11 * q); bx, by = s * .12, s * .06; c.translate(bx, by); c.rotate(-rot); c.arc(r * .8, r * .2, r, 0, 7)
        c.set_source_rgba(.75, .92, 1, .62); c.fill_preserve(); c.set_source_rgba(.35, .55, .75, .95); c.set_line_width(max(2.5, s * .014)); c.stroke(); c.arc(r * .5, -r * .15, r * .2, 0, 7); c.set_source_rgba(1, 1, 1, .95); c.fill(); c.restore()


def M(c, x, y, s, bc='vui', t=0.0, look=(0, 0), chop=0.0, wx=1.0, **p): c.save(); c.translate(x, y); c.scale(wx, 1); RM.muoi(c, 0, 0, s, D.P(**p), bc, look, chop, t, 0.0); c.restore()
def non(c, x, yv, k, rot=0.0):      # nón lá rời: yv = mép vành
    c.save(); c.translate(x, yv - 20 * k); c.rotate(rot); c.scale(k, k); c.translate(0, 61); non_la(c, 0); c.restore()
def bui(c, x, y, r, n, dam, seed=1, mau=(1, .95, .86), rong=4.0, cao=1.6):
    r_ = np.random.RandomState(seed)
    for _ in range(n): c.arc(x + r_.uniform(-1, 1) * r * rong, y - r_.uniform(0, 1) * r * cao, r * r_.uniform(.45, 1), 0, 7); c.set_source_rgba(*mau, dam * r_.uniform(.5, 1)); c.fill()
def phut(c, x, y, t, t0, r=60, seed=1, dur=.4, mau=(1, .97, .92)):
    """Bụi bột bung ra rồi tan."""
    k = (t - t0) / dur
    if not 0 <= k <= 1: return
    r_ = np.random.RandomState(seed)
    for i in range(12):
        a = r_.uniform(-math.pi, 0); d = r * (1 + 3.0 * (1 - (1 - k) ** 2)) * r_.uniform(.5, 1); c.arc(x + d * math.cos(a) * 1.4, y + d * math.sin(a) * .7, r * r_.uniform(.4, .8) * (1 - .4 * k), 0, 7); c.set_source_rgba(*mau, .9 * (1 - k)); c.fill()
def vun_bay(c, x, y, t, t0, n=14, seed=1, luc=1.0, dur=.55, huong=0.0):
    k = t - t0
    if not 0 <= k <= dur: return
    r = random.Random(seed); c.new_path()
    for i in range(n):
        vx, vy = (r.uniform(-1, 1) + huong) * 420 * luc, -r.uniform(.4, 1) * 620 * luc; px, py = x + vx * k + r.uniform(-55, 55) * luc, y + vy * k + 1500 * k * k + r.uniform(-50, 50) * luc; q = r.uniform(6, 15)
        c.arc(px, py, q + 2.5, 0, 7); c.set_source_rgba(*INK, 1); c.fill(); c.arc(px, py, q, 0, 7); c.set_source_rgba(*rgb(r.choice(['#c98436', '#e0a552', '#fff0cc', '#a9672b'])), 1) if False else c.set_source_rgba(*rgb(r.choice(['#c98436', '#e0a552', '#fff0cc', '#a9672b']))); c.fill()
def vach_sau_thau(c, x, y, w):
    _el(c, x, y, w / 2 - 4, w * .075); c.set_source_rgba(.40, .46, .52, 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.stroke()
def cua(c, x, y, w, h, k):
    """Cánh cửa tre khép: k 0..1 (bản lề trái). (x, y, w, h) như nha."""
    if k <= .02: return
    Wv, Hv = w * .8, h * .5; cw, ch = .27 * Wv, .81 * Hv; c.save(); c.translate(x - cw / 2, y); c.scale(k, 1); c.rectangle(0, -ch, cw, ch); c.set_source_rgba(*rgb('#b5834c')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.stroke()
    for i in range(1, 6): c.move_to(cw * i / 6, -ch + 4); c.line_to(cw * i / 6, -4); c.set_source_rgba(.35, .22, .12, .5); c.set_line_width(4); c.stroke()
    for e in (.2, .78): rrect(c, 4, -ch * e - 12, cw - 8, 24, 5); c.set_source_rgba(*rgb('#8a5a30')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(4); c.stroke()
    c.arc(cw * .86, -ch * .48, 9, 0, 7); c.set_source_rgba(*INK, 1); c.fill(); c.restore()


def ra(ve, t, cam, chu=None, bong=(), hop=(), sau=None, co=.75):
    cam = BC.giu_khung(cam, list(hop)); img = san().ve(t, ve_nhan_vat=ve, bong=bong, huong_nang=HN, co_nv=co, **cam)
    img = cham(hau_ky(img, BC.proj(cam, *SUN), t, tia=0, hat=1.6, am=.12))
    if sau: img = sau(img)
    return ve_chu_len(img, chu) if chu else img
def may(t, *moc, rung=None, troi=.01):
    r = (0, 0)
    for a in rung or (): b = BC.rung(t, *a); r = (r[0] + b[0], r[1] + b[1])
    return BC.may(t, list(moc), rung=r, troi=troi)
def pd(vi, en, a, b, size=70, y=YC): return lambda c, t: phu_de(c, vi, en, t, a, b, y, size)
def bn(x, y, s): return (x, y + 2, s * .33, s * .055, .6)
def _cot(c): return (X, Y + 6, 320, 22, .45)
def mo_hang(c, x, y, r):
    g = cairo.RadialGradient(x, y, r * .25, x, y, r); g.add_color_stop_rgba(0, .3, .15, .05, .6); g.add_color_stop_rgba(1, .3, .15, .05, 0); c.set_source(g); c.arc(x, y, r, 0, 7); c.fill()


# ------------------------------------------------------------------ 0,0 nhà phồng (dùng chung cho đầu và cuối phim)
CAM0 = ((530, 1170), (540, 1080), 1.0)
def nha_phong(c, t, p, dx=0.0, dy=0.0, g=True, T=0.0, bc='hoang', chay=0.0):
    V.nha(c, X, Y, W, H, T, phong=1, lua=1, dun=p); N(c, X + 150, Y - 745 - 95 * p - 12 * abs(math.sin(T * 7)), 190, T, rot=-.75)
    if g:
        gx, gy = X - 80 + dx, Y + 140 + dy; mo_hang(c, gx + 6, gy - 220, 250)
        if not chay:
            for i in (-1, 1):                         # vệt chân cày đất
                c.move_to(gx + i * 48, gy - 6); c.line_to(gx + i * 44 + 16, gy - 46 - dy * .5); c.set_source_rgba(.36, .22, .12, .5); c.set_line_width(15); c.set_line_cap(1); c.stroke()
        G(c, gx, gy, 320, bc, tay_t=(1, 0), tay_p=(1, 0), rot=-.17 + .02 * math.sin(T * 40) + .5 * chay, mo_hoi=3, t=T, squash=1 - .03 * math.sin(T * 23))


def s_moc(c, t, dur):
    d = bat((t - .75) / .3) if t > .75 else 0.0; p = .88 + .03 * math.sin(t * 9) + .14 * d
    cam = may(t, (0, *CAM0), (.7, (520, 1200), (540, 1125), 1.03), (1.25, (510, 1230), (540, 1185), 1.05), rung=((.75, 18),))
    def ve(c): nha_phong(c, t, p, -26 * d, 46 * d, T=t); phut(c, X + 130, Y - 60, t, .75, 40, 3)
    return ra(ve, t, cam, lambda c: phu_de(c, 'BỘT ơi, ĐỪNG NỞ!', 'Stop rising, dough!', t + .22, .0, 1.4, 250, 72), [bn(X - 106, Y + 180, 320)])


def _tua(img, t):
    k = kep(t / .08) * (1 - kep((t - .62) / .12)); r = np.random.RandomState(int(t * 30)); o = img.copy()
    for _ in range(7): y = r.randint(0, 1800); h = r.randint(20, 90); o[y:y + h] = np.roll(o[y:y + h], int(r.randint(-60, 60) * k), 1)
    for i in range(3): y = int((t * 1500 + i * 640) % 1920); o[y:y + 14] = cv2.addWeighted(o[y:y + 14], .45, np.full_like(o[y:y + 14], 255), .55 * k + .001, 0) if k > .3 else o[y:y + 14]
    return o


def s_tua(c, t, dur):
    q = em(t / .55); p = 1.02 * (1 - q); cam = may(t, (0, (510, 1230), (540, 1185), 1.05), (.6, *CAM0)); tx, ty = 250, Y + 100
    def ve(c):
        V.nha(c, X, Y, W, H, t, phong=1 - q, lua=q, dun=p); N(c, tr(X + 150, 470, em(t / .5)), tr(Y - 840, Y + 170, em(t / .5) ** 2), 190, t, rot=-.75 - 6.28 * em(t / .5), bong=t > .5)
        vach_sau_thau(c, tx, ty, 350)
        for i in range(14):
            a = (t - .03 * i) / .3
            if 0 < a < 1: px, py = tr(X, tx, a), tr(Y - 130, ty, a) - 420 * a * (1 - a); c.arc(px, py, 46 - 26 * a, 0, 7); c.set_source_rgba(1, .99, .96, 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(5); c.stroke()
        V.bot(c, tx, ty + 70, 160, 118 + 40 * math.sin(q * 9) * (1 - q), 'cuc', t=t); V.thau(c, tx, ty, 350)
        G(c, X - 106 - 900 * em(t / .32), Y + 186, 320, 'hoang', tay_t=(1, 0), tay_p=(1, 0), rot=-.4, t=t)
    def chu(c):
        phu_de(c, 'TUA LẠI…', 'Rewind…', t, .0, dur, 250, 72)
        for i in (0, 1): c.move_to(700 + 92 * i + 70, 480); c.line_to(700 + 92 * i, 525); c.line_to(700 + 92 * i + 70, 570); c.close_path(); c.set_source_rgba(1, 1, 1, .92); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.set_line_join(1); c.stroke()
    return ra(ve, t, cam, chu, [(tx, ty + 112, 150, 20, .5)], sau=lambda i: _tua(i, t))


# ------------------------------------------------------------------ 2,0 đói bụng
def o_banh(c, x, y, s, rot=-.3):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); _el(c, 0, 0, 84, 32); g = cairo.LinearGradient(0, -32, 0, 32); g.add_color_stop_rgba(0, *rgb('#f3bb62')); g.add_color_stop_rgba(1, *rgb('#b0692a')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(5); c.stroke()
    for i in (-1, 0, 1): c.move_to(i * 38 - 12, 12); c.curve_to(i * 38 - 6, -2, i * 38 + 4, -12, i * 38 + 14, -15); c.set_source_rgba(1, .93, .75, 1); c.set_line_width(9); c.set_line_cap(1); c.stroke()
    c.restore()


def s_doi(c, t, dur):
    m = NC.dien_mat(t, [(-1, 'buon', (0, .5)), (.32, 'thich', (.55, -.7))]); r = math.exp(-3 * t) + .35 * (t < .75); gx, gy = 470, Y + 60; q = 9 * r * math.sin(t * 52)
    cam = may(t, BC.co_canh(0, 'can', gx, gy, 627, (480, 1110)), BC.co_canh(.95, 'can', gx, gy, 600, (480, 1110)), rung=((0, 6, .3),))
    def ve(c):
        V.nha_xa(c, 640, Y - 170, 560, 720, t); G(c, gx + q * .6, gy, 330, m['bieu_cam'], look=m['look'], chop=m['chop'], t=t, squash=1 + .035 * r * math.sin(t * 60), non_dy=-13 * abs(math.sin(t * 22)) * r, non_tilt=.05 * math.sin(t * 30) * r, tay_t=(-1.05, 0), tay_p=(-1.05, 0))
        tay_truoc(c, gx + q * .6, gy, 330, [(-32, 12, -11, 40, -9), (32, 12, 11, 40, 9)])
        for i in range(3):                                      # vạch réo bụng
            for sd in (-1, 1): x0 = gx + sd * (138 + 24 * i); a = .8 * kep(1 - abs((t * 3.2 - i * .35) % 1.2 - .5) * 1.8); c.move_to(x0, gy - 190); c.curve_to(x0 + sd * 18, gy - 165, x0 + sd * 18, gy - 125, x0, gy - 100); c.set_source_rgba(.55, .2, .1, a); c.set_line_width(8); c.set_line_cap(1); c.stroke()
    def chu(c):
        phu_de(c, 'Đói! BÁNH MÌ!', 'Starving! Bread!', t, -.06, dur, YC, 78); s = bat((t - .28) / .25) if t > .28 else 0
        if s > .02:
            for x_, y_, r_ in ((700, 760, 14), (738, 712, 22)): c.arc(x_, y_, r_ * s, 0, 7); c.set_source_rgba(1, 1, 1, .95); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(5); c.stroke()
            _el(c, 855, 600, 140 * s, 96 * s); c.set_source_rgba(1, 1, 1, .95); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(6); c.stroke(); o_banh(c, 855, 600, 1.15 * s, -.3 + .08 * math.sin(t * 9))
    return ra(ve, t, cam, chu, [bn(gx, gy, 330)])


# ------------------------------------------------------------------ 3,0 sân: thau bột bằng nắm tay, lò gạch đỏ lửa
def s_san(c, t, dur):
    cam = may(t, (0, (520, 1230), (540, 1010), 1.04), (1.0, (555, 1290), (540, 1050), 1.1)); m = NC.dien_mat(t, [(-1, 'vui', (0, 0)), (.3, 'tu_hao', (0, .4)), (.62, 'vui', (0, 0))])
    def ve(c):
        V.nha(c, 470, Y - 130, 620, 780, t, lua=1.1); V.lu(c, 865, Y - 90, 210); vach_sau_thau(c, 225, Y + 25, 340); V.bot(c, 225, Y + 92, 160, 122, 'cuc', t=t); V.thau(c, 225, Y + 25, 340); N(c, 452, Y + 100, 205, t, rot=-1.12)
        M(c, 720, Y + 70, 235, m['bieu_cam'], t, m['look'], m['chop'], dy=6 * abs(math.sin(t * math.pi / PH)), tay=((-24, 28), (24, 28))); V.hu_men(c, 720, Y + 38 + 6 * abs(math.sin(t * math.pi / PH)), 130); zzz(c, 520, Y - 60, t, .85)
    return ra(ve, t, cam, None, [(225, Y + 136, 150, 18, .5), bn(450, Y + 100, 260), bn(720, Y + 72, 270), (865, Y - 88, 80, 12, .5), (470, Y - 126, 260, 18, .5)])


# ------------------------------------------------------------------ 4,0 cận nhãn hũ men
def s_hu(c, t, dur):
    q = bat(t / .22); gq = bat((t - .72) / .26) if t > .72 else 0; m = NC.dien_mat(t, [(-1, 'to_mo', (-1, -.5)), (1.0, 'ranh', (-.7, -.3))]); cam = may(t, (0, (540, 960), (540, 960), 1.0), (dur, (500, 930), (510, 930), 1.05), troi=0)
    def ve(c):
        g = cairo.RadialGradient(480, 860, 80, 480, 860, 1200); g.add_color_stop_rgba(0, 1, .94, .72, 1); g.add_color_stop_rgba(1, .93, .60, .27, 1); c.set_source(g); c.rectangle(-400, -400, 1900, 2800); c.fill()
        for i in range(18):
            a = i * math.pi / 9 + .06 * t; c.move_to(480, 860); c.line_to(480 + 1700 * math.cos(a), 860 + 1700 * math.sin(a)); c.line_to(480 + 1700 * math.cos(a + .17), 860 + 1700 * math.sin(a + .17)); c.close_path(); c.set_source_rgba(1, 1, .9, .20); c.fill()
        c.save(); c.translate(470, 1300); c.scale(.9 + .1 * q, .9 + .1 * q); c.translate(-470, -1300)
        V.hu_men(c, 470, 850, 780); s = 780 / 100
        c.save(); c.set_line_cap(1)                                          # hai tay Muối ôm hũ
        for sd in (-1, 1): c.move_to(470 + sd * 560, 1560); c.curve_to(470 + sd * 470, 1390, 470 + sd * 400, 1260, 470 + sd * 318, 1195); c.set_source_rgba(*NC.INK); c.set_line_width(32); c.stroke(); _el(c, 470 + sd * 308, 1185, 44, 40); c.fill()
        c.restore()
        c.save(); c.translate(905, 640); c.rotate(.22 + .05 * math.sin(t * 6)); _el(c, 0, -90, 46, 62); c.set_source_rgba(*rgb('#d8a05c')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.stroke(); _el(c, 0, -94, 28, 40); c.set_source_rgba(*rgb('#e9d3a8')); c.fill(); rrect(c, -13, -34, 26, 230, 12); c.set_source_rgba(*rgb('#d8a05c')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.stroke(); c.restore()
        c.restore()
        if gq > 0: G(c, 1250 - 330 * gq, Y + 170, 430, m['bieu_cam'], look=m['look'], chop=m['chop'], tay_t=(.6, 0), t=t, rot=-.14)
    return ra(ve, t, cam, None, co=.35)


# ------------------------------------------------------------------ 5,25 dốc cả hũ
def men(c, x, y0, y1, t, n=60):
    r = np.random.RandomState(4)
    for _ in range(n): e = (t * 2.6 + r.uniform(0, 1)) % 1; px = x + r.normal(0, 26) * (.4 + e); py = y0 + (y1 - y0) * e ** 1.5; q = r.uniform(5, 11); c.arc(px, py, q + 2, 0, 7); c.set_source_rgba(.42, .26, .1, 1); c.fill(); c.arc(px, py, q, 0, 7); c.set_source_rgba(.88, .64, .3, 1); c.fill()


def s_do(c, t, dur):
    j = 9 * math.sin(t * 34); hx, hy = 585 + j, Y - 400 + 6 * math.cos(t * 34); gx, gy, s = 290, Y + 110, 400; cam = may(t, (0, (540, 1240), (540, 1070), 1.0), (dur, (540, 1270), (540, 1085), 1.04))
    def ve(c):
        V.nha_xa(c, 600, Y - 130, 600, 760, t); vach_sau_thau(c, 600, Y + 25, 420); V.bot(c, 600, Y + 95, 165 + 30 * t, 122 + 30 * t, 'cuc', t=t); men(c, 585, hy + 130, Y + 0, t); V.thau(c, 600, Y + 25, 420)
        cy = gy - s * .72; G(c, gx, gy, s, 'ranh', look=(.9, .1), t=t, tay_p=(-1.05, 0), tay_t=(.9, 0), rot=.03 * math.sin(t * 20), non_tilt=-.05)
        V.hu_men(c, hx, hy, 250, 2.8 + .05 * math.sin(t * 34), nhan=False, day=.55 - .5 * t, nap=False); tay_truoc(c, gx, gy, s, [(30, 6, (hx - 52 - gx) / s * 100, (hy + 22 - cy) / s * 100, 9)]); N(c, 868, Y + 120, 200, t, rot=-1.1)
        M(c, 125, Y + 195, 165, 'hoang', t, (1, -.4), tay=((-30, -44), (30, -44)), dy=4 * math.sin(t * 40))
    return ra(ve, t, cam, lambda c: phu_de(c, 'Để tui!', 'I got this!', t, .0, dur, YC, 84), [bn(gx, gy, s), (600, Y + 156, 180, 20, .5), bn(868, Y + 120, 250), bn(115, Y + 197, 190)])


# ------------------------------------------------------------------ 6,0 úp nón đè xuống
def s_de(c, t, dur):
    tx, ty = 450, Y + 40; ph = bat(t / .26); roi = kep((t - .28) / .24); dap = t - .52; nen = math.exp(-7 * dap) if dap > 0 else 0; cang = em((t - .85) / .6); rg = (4 + 10 * cang) * math.sin(t * 55) * (dap > .12)
    bh = 125 + 165 * ph - 95 * (em(roi) if dap < 0 else 1) + 60 * cang; yv = tr(640, ty + 8, roi ** 2) - (46 * cang + 12 * abs(math.sin(t * 13)) * (dap > .1)) + 14 * nen; k = 4.7
    cam = may(t, (0, (500, 1250), (540, 1070), 1.12), (.5, (490, 1230), (540, 1070), 1.12), (dur, (470, 1240), (540, 1060), 1.24), rung=((0, 9), (.52, 20)))
    def ve(c):
        V.nha_xa(c, 640, Y - 150, 600, 760, t); vach_sau_thau(c, tx, ty, 620); V.bot(c, tx, ty + 80, 165 + (400 * ph if dap < 0 else 400 + 60 * nen), max(120, bh + 40), 'cuc', t=t * 2)
        V.thau(c, tx, ty, 620)
        if dap > 0:
            for sd in (-1, 1): V.bot(c, tx + sd * (262 + 10 * cang), ty + 40 + 10 * cang, 76 + 40 * cang, 62 + 40 * cang, 'cuc', t=t * 3)           # bột lòi ra hai bên vành
        gx = (tx + rg * 1.3) if dap > 0 else tr(215, tx, em((t - .2) / .32)); gy = yv - 180 if dap > 0 else tr(Y + 100, ty - 172, roi) - 330 * math.sin(kep((t - .2) / .32) * math.pi) ** .8
        if t > .2: q = kep((t - .38) / .14) ** 1.4; non(c, tx + rg if dap > 0 else gx, yv if dap > 0 else tr(gy - 300, ty + 8, q), k if dap > 0 else tr(2.7, k, q), .02 * math.sin(t * 40) * (dap > 0)); G(c, gx, gy, 270, 'nham' if dap < .5 else 'lo' if dap > .72 else 'ranh', chan='ngoi' if dap > -.1 else 'bay', non_dy=-9000, squash=1 - .30 * nen, t=t, tay_t=(-.3 if dap > 0 else 1, 0), tay_p=(-.3 if dap > 0 else 1, 0), look=(0, .8), mo_hoi=2 * (dap > .7))
        else: G(c, 180, Y + 130, 300, 'hoang', t=t, look=(1, 0), rot=-.2, squash=1 + .1 * math.sin(t * 30))
        phut(c, tx, ty + 20, t, .52, 70, 5); phut(c, tx, ty - 60, t, .02, 46, 6, .3)
    return ra(ve, t, cam, lambda c: phu_de(c, 'ĐÈ nó xuống!', 'Hold it down!', t, .28, dur, 280, 74), [(tx, ty + 200, 250, 24, .6)])


# ------------------------------------------------------------------ 7,5 bột ra hình NÓN
def s_non(c, t, dur):
    m = NC.dien_mat(t, [(-1, 'hoang', (0, -.8)), (.38, 'to_mo', (.1, -1)), (.66, 'to_mo', (-1, .15))]); k = kep(bat(t / .28), 0, 1.12); a = kep(t / 1.02); yn = Y - 330 - 640 * math.sin(a * math.pi * .72); gx = tr(560, 770, em(t / .22)); gy = Y + 100 - 200 * math.sin(kep(t / .26) * math.pi)
    cam = may(t, (0, (510, 1230), (540, 1080), 1.08), (.3, (510, 1220), (540, 1080), 1.05), (dur, (500, 1250), (540, 1080), 1.16), rung=((0, 18),))
    def ve(c):
        V.nha_xa(c, 640, Y - 150, 600, 760, t); vach_sau_thau(c, 370, Y + 30, 600); jg = .06 * math.sin(t * 38) * math.exp(-3.5 * t); V.bot(c, 370, Y + 95, (400 + 110 * k) * (1 - jg), (230 + 130 * k) * (1 + jg), 'cuc', 'non', min(k, 1), t=t); V.thau(c, 370, Y + 30, 600)
        c.save(); c.translate(800, yn); c.rotate(.5 + 6.6 * t); c.scale(3.1, 3.1); c.translate(0, 70); non_la(c, 0); c.restore()
        G(c, gx, gy, 290, m['bieu_cam'], look=m['look'], chop=m['chop'], t=t, squash=nh(t, .03) + .12 * (t < .2), non_dy=-9000, rot=.5 * (1 - em(t / .3)), tay_t=(.5, 0) if t > .3 else (1, 0), tay_p=(-.2, 0) if t > .3 else (1, 0)); phut(c, 370, Y - 40, t, 0, 60, 8)
    return ra(ve, t, cam, lambda c: phu_de(c, 'Ủa?', 'Huh?', t, .30, dur, YC, 90), [(370, Y + 212, 240, 24, .6), bn(gx, Y + 100, 290)])


# ------------------------------------------------------------------ 8,5 nhét vô lu, 9,5 bột ra hình LU
def s_nhet(c, t, dur):
    lx, ly, ls = 600, Y + 110, 440; q = em(t / .42); nap = t > .5; d = t - .5; rg = 13 * math.sin(t * 62) * kep(d / .1) * nap; yl = ly - ls - 26 - (18 * abs(math.sin(t * 24)) * kep((d - .15) / .2) if nap else 0)
    cam = may(t, (0, (530, 1220), (540, 1080), 1.08), (.5, (550, 1210), (540, 1080), 1.1), (dur, (580, 1200), (540, 1080), 1.22), rung=((.5, 16),))
    def ve(c):
        V.nha_xa(c, 760, Y - 150, 560, 720, t)
        if not nap: w = tr(330, 250, q); V.bot(c, lx, ly - ls + 60 + 160 * q, w * (1 + .06 * math.sin(t * 40)), 330 - 60 * q, 'non', 'cuc', q, t=t * 2)
        if nap: 
            for sd in (-1, 1): V.bot(c, lx + rg + sd * 150, ly - ls + 34, 74 + 26 * d, 50 + 30 * d, 'cuc', t=t * 3)
        V.lu(c, lx, ly, ls, rung=rg, nap=(-ls * 0 + (ly - ls - 26 - yl)) if nap else 3000)
        if not nap: G(c, 385, Y + 118 - 90 * abs(math.sin(t * 15)), 300, 'nham', rot=.28, t=t, non_dy=-9000, tay_t=(.3, 0), tay_p_toi=(62, -34 + 8 * math.sin(t * 30)))
        else: G(c, lx + rg * 1.2, yl + 8 - 260 * (1 - kep(d / .1)) * (d < .1), 290, 'tu_hao' if d < .27 else 'lo', chan='ngoi', non_dy=-9000, t=t, squash=1 - .28 * math.exp(-9 * d) * math.cos(d * 25), tay_t=(-.6, 0), tay_p=(-.6, 0), look=(0, .9))
        N(c, 262, Y + 262, 195, t, rot=-1.1); phut(c, lx, ly - ls, t, .5, 50, 9)
    return ra(ve, t, cam, None, [(lx, ly + 2, 160, 24, .6), bn(385, Y + 120, 300 if not nap else 1), bn(262, Y + 262, 250)])


def s_lu(c, t, dur):
    k = kep(bat(t / .3), 0, 1.1); jg = .05 * math.sin(t * 34) * math.exp(-3 * t); hh = 760 * k; yt = Y + 90 - hh * (1 + jg)
    cam = may(t, (0, (520, 1150), (540, 1060), 1.05), (.3, (520, 1130), (540, 1060), 1.0), rung=((0, 26, .5),)); gy = 700 - 1500 * t
    def ve(c):
        V.nha_xa(c, 700, Y - 130, 600, 760, t); V.lu(c, 815, Y + 90, 320, nap=3000)
        c.save(); c.translate(860, 760 - 900 * t); c.rotate(7 * t); rrect(c, -150, -14, 300, 28, 12); c.set_source_rgba(*rgb('#b08350')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(6); c.stroke(); c.restore()
        G(c, 700 + 60 * t, gy, 250, 'hoang', rot=1.6 + 9 * t, chan='bay', non_dy=-9000, tay_t=(1, 0), tay_p=(1, 0), t=t) if gy > -300 else None
        V.bot(c, 410, Y + 90, (260 + 430 * k) * (1 - jg), hh * (1 + jg), 'lu', t=t); q = kep(t / .24); N(c, tr(262, 410, q), tr(Y + 262, yt + 38, q) - 130 * math.sin(kep(t / .5) * math.pi), 215, t, rot=-1.25 + .5 * math.sin(kep(t / .5) * math.pi)); phut(c, 640, Y - 100, t, 0, 80, 11)
        if t > .5: zzz(c, 500, yt - 110, t, .9)
    return ra(ve, t, cam, None, [(410, Y + 94, 300, 30, .6), (815, Y + 92, 120, 18, .5)])


# ------------------------------------------------------------------ 10,5 rơi bịch, liếc sang nhà có lò
def s_phan(c, t, dur):
    d = t - .1; e = math.exp(-7 * d) * math.cos(d * 26) if d > 0 else 0; gx, gy, s = 275, Y + 110, 380; m = NC.dien_mat(t, [(-1, 'nham', (0, 0)), (.32, 'to_mo', (0, -.7)), (.55, 'ranh', (1, -.1)), (.98, 'tu_hao', (0, 0)), (1.24, 'ranh', (1, -.1))])
    nk = kep((t - .28) / .20); nd = 0 if t >= .48 else -9000; cam = may(t, (0, (480, 1250), (540, 1080), 1.05), (.5, (480, 1250), (540, 1080), 1.05), (dur, (530, 1240), (540, 1070), 1.16), rung=((.1, 24), (.48, 7, .2)))
    def ve(c):
        V.bot(c, -205, Y + 60, 690, 760, 'lu', t=t); V.nha(c, 715, Y - 70, 700, 860, t, lua=1.05 + .18 * math.sin(t * 14)); g = cairo.RadialGradient(715, Y - 180, 10, 715, Y - 180, 210); a = .34 * em((t - .5) / .3) * (1 + .25 * math.sin(t * 12)); g.add_color_stop_rgba(0, 1, .6, .15, a); g.add_color_stop_rgba(1, 1, .5, .1, 0); c.set_source(g); c.arc(715, Y - 180, 210, 0, 7); c.fill()
        G(c, gx, gy - (0 if d > 0 else 700 * (1 - t / .1)), s, m['bieu_cam'], look=m['look'], chop=m['chop'], squash=1 - .42 * e * (d > 0), rot=0 if d > 0 else 2.6 * (1 - t / .1), chan='dung', non_dy=nd if t < .48 else 10 * math.exp(-9 * (t - .48)) * math.cos((t - .48) * 30), bot_=1.0, t=t, tay_t=(-.9, 0) if t > .55 else (.2, 0), tay_p=(.75, 0) if .28 < t < .62 else (-.1, 0))
        if nk < 1 and t > .2: non(c, gx, tr(620, gy - s * .72 - s * .41, nk ** 1.5), s / 100, .5 * (1 - nk))
        phut(c, gx, gy - 10, t, .1, 75, 13)
    return ra(ve, t, cam, lambda c: phu_de(c, 'Lần này chắc ăn nè!', 'This time for sure!', t, .22, dur, YC, 68), [bn(gx, gy, s), (715, Y - 66, 290, 20, .5)])


# ------------------------------------------------------------------ 12,0 kẹt giữa cửa, PÓC, cửa sập
def s_ket(c, t, dur):
    hx, hy, hw, hh = 535, Y - 40, 960, 1130; lot = kep((t - .98) / .1) + .10 * math.sin(kep(t / .95) * math.pi * 5) * (t < .98); day = em(t / .95); q = kep(lot); cq = kep((t - 1.14) / .1)
    cam = may(t, (0, (500, 1200), (540, 1060), 1.06), (.95, (490, 1230), (540, 1070), 1.2), (1.12, (500, 1220), (540, 1070), 1.14), rung=((.98, 16), (1.24, 14)))
    gx = 185 + 34 * day + 95 * q + 7 * math.sin(t * 36) * (t < .98); th = .012 * kep((t - 1.05) / .1) * math.sin(t * 40)
    def ve(c):
        V.nha(c, hx, hy, hw * (1 + th), hh, t, lua=.6)
        if q < 1: V.ket_cua(c, hx, hy, hw, hh, t, lot=max(0, lot)); N(c, tr(715, hx, q), tr(hy - 250, hy - 170, q), 205, t, rot=-.9 + .1 * math.sin(t * 30) * (t < .98))
        elif cq < 1: V.bot(c, hx, hy, 190, 430, 'cuc', t=t); N(c, hx, hy - 210, 190, t, rot=-.9, bong=False)
        cua(c, hx, hy, hw, hh, cq)
        G(c, gx, Y + 125, 330, 'nham' if q < .9 else 'to_mo' if t < 1.24 else 'tu_hao', tay_t=(.4, 0), tay_p=(.9, 0), rot=(.42 - .34 * kep((t - 1.08) / .18)), t=t, squash=1 - .07 * day * (q < .9) + .05 * math.sin(t * 36) * (q < .5), mo_hoi=3 * (.3 < t < 1.0)); phut(c, hx, hy - 60, t, .99, 60, 14, .35)
    return ra(ve, t, cam, lambda c: pop_text(c, 'PÓC!', 770, 560, t, .98, .36, 110, stroke='#6b3410', bg='#ffb52e'), [bn(gx, Y + 127, 330)])


# ------------------------------------------------------------------ 13,5 đắc ý, sau lưng mái nhà nhô lên
def s_lang(c, t, dur):
    n = 88 * em((t - .22) / .75); hx, hy, hw, hh = 560, Y - 20, 860, 1000; gx, gy, s = 330, Y + 130, 370; m = NC.dien_mat(t, [(-1, 'tu_hao', (0, 0)), (.86, 'nghi', (.5, -1))]); cam = may(t, (0, (500, 1190), (540, 1070), 1.12), (dur, (500, 1170), (540, 1070), 1.06), troi=.004)
    rn = 2.5 * math.sin(t * 50) * em((t - .4) / .5)
    def ve(c):
        V.nha(c, hx + rn, hy, hw, hh, 0, phong=.35 * em(t), lua=0, nang=n, dun=0); cua(c, hx + rn, hy, hw * (1 + .03 * em(t)), hh, 1)
        yl = hy - hh * .5 - hh * .30 - n; k = em((t - .3) / .6); hxn = hx + 165           # Nếp trồi qua mái lá
        c.save(); c.rectangle(hxn - 260, yl - 460, 520, 460); c.clip(); N(c, hxn + 6, yl + 230 - 205 * k, 200, t, rot=-.35); c.restore()
        r = random.Random(4)
        if k > 0:
            for i in range(26): a = -1 + 2 * i / 25; c.move_to(hxn + a * 104, yl + 14 * (1 - a * a)); c.line_to(hxn + a * 132 + r.uniform(-12, 12), yl - 34 * k * r.uniform(.5, 1.2)); c.set_source_rgba(*rgb(r.choice(['#d8b56b', '#a07c3f', '#8a6a34']))); c.set_line_width(8); c.set_line_cap(1); c.stroke()
        G(c, gx, gy, s, m['bieu_cam'], look=m['look'], chop=m['chop'], t=t, rot=-.05, tay_t=(-1, 0), tay_p=(-1, 0), squash=nh(t, .015, 1.0))
        q = kep(t / .5); w = 9 * math.sin(t * 40) * (q < 1); tay_truoc(c, gx, gy, s, [(-32, 14, -5, 39 + w, -8), (32, 14, 5, 39 - w, 8)] if q < 1 else [(-32, 14, 13, 38, -7), (32, 14, -13, 43, 7)], rot=-.05)
        if q < 1: phut(c, gx, gy - 150, t, .05, 22, 15, .35)
    return ra(ve, t, cam, None, [bn(gx, gy, s), (hx, hy + 4, 330, 20, .5)])


# ------------------------------------------------------------------ 14,5 nhà phồng, 15,5 bột chín vàng
CHIN = lambda t: em((t - 1.0) / .6)
def nha_chin(c, t, T=None):
    p = bat(t / .32) if t < .32 else 1.0; nu = CHIN(t); f = 1 - .6 * em((t - 1) / .3); T = t if T is None else T
    V.nha(c, X, Y, W, H, T, phong=f * p, lua=1, dun=.25 + .75 * p, nuong=nu); N(c, X + 150, Y - 745 - 95 * p, 190, T, rot=-.75)
    return p, nu


def s_phong2(c, t, dur):
    d = kep(t / .2); e = math.exp(-5 * (t - .2)) * math.cos((t - .2) * 24) if t > .2 else 0; sq = .60 - .14 * e if t > .2 else tr(1, .6, d); cam = may(t, (0, (500, 1130), (540, 1050), 1.0), (.9, (500, 1130), (540, 1050), 1.0), (1.0, (490, 1230), (540, 1080), 1.14), (dur, (490, 1280), (540, 1090), 1.32), rung=((0, 30, .5), (.25, 14)))
    def ve(c):
        p, nu = nha_chin(c, t); G(c, X, Y + 150, 285, 'nham' if t < .75 else 'hoang', squash=sq, tay_t=(1, 0), tay_p=(1, 0), t=t if t < 1.0 else 1.0); [phut(c, X + q, Y - 330, t, .02, 60, 16 + i, .3) for i, q in enumerate((-250, 260))]
        for i, sx in enumerate((-250, 10, 260)):
            for q in range(4):
                u = (t * .9 + q / 4 + i * .13) % 1; a = .75 * nu * (1 - u) * min(1, u * 5)
                if a > .02: c.arc(X + sx + 24 * math.sin(u * 6 + i), Y - 250 - 330 * u, 24 + 34 * u, 0, 7); c.set_source_rgba(1, 1, 1, a * .55); c.fill()
    return ra(ve, t, cam, None, [bn(X, Y + 152, 360), (X, Y + 6, 320, 22, .45)])


# ------------------------------------------------------------------ 16,25 đứng hình, cọng lá rơi xuống mũi
def s_la(c, t, dur):
    lk = kep(t / .34); gx, gy, s = X, Y + 150, 285; my = gy - s * .72 * .6 + 6; lx = gx + 30 + 60 * math.sin(lk * 7) * (1 - lk); ly = tr(my - 520, my + 20, lk); chop = 1 if t < .42 else 1 - em((t - .42) / .08)
    cam = may(t, (0, (gx, my - 20), (520, 1010), 2.0), (dur, (gx, my - 20), (520, 1010), 2.12), troi=0)
    def ve(c):
        nha_chin(c, 1.75, 1.75); G(c, gx, gy, s, 'lo', look=(.1, -1 if t > .5 else 0), chop=chop, squash=.60, tay_t=(1, 0), tay_p=(1, 0), t=1.0)
        c.save(); c.translate(lx, ly - 14); c.rotate(.9 * math.sin(lk * 9) * (1 - lk) + .15); c.move_to(-46, 0); c.curve_to(-18, -15, 18, -15, 48, -4); c.curve_to(18, 7, -18, 9, -46, 0); c.close_path(); c.set_source_rgba(*rgb('#c9a052')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(3); c.stroke(); c.move_to(-40, 0); c.curve_to(-10, -5, 15, -6, 44, -4); c.set_line_width(1.6); c.stroke(); c.restore()
    return ra(ve, t, cam, None, [bn(gx, gy + 2, 360)])


# ------------------------------------------------------------------ 17,0 vách đổ ba phía, 17,75 lộ ổ bánh hình nhà
def s_am(c, t, dur):
    do = (kep((t + .14) / .30), kep((t + .02) / .32), kep((t - .16) / .36)); mb = kep((t + .06) / .62); b = kep((t - .52) / .12); cam = may(t, (0, (510, 1150), (540, 1070), 1.03), (dur, (510, 1150), (540, 1070), 1.0), rung=((0, 34, .5), (.25, 20), (.5, 30)))
    def ve(c):
        for q in range(9): bui(c, X - 330 + 82 * q, Y - 40 - 200 * abs(math.sin(q * 1.9)), 85, 18, .75, q, (.95, .85, .68))
        V.nha(c, X, Y + 60, W, H, t, do=do, mai=mb); N(c, 265, 960 - 200 * math.sin(kep(t / .75) * math.pi), 190, t, rot=.9 + 5 * t, bong=False); mk = kep((t - .1) / .3)
        for a, tt, sd in ((X - 330, .0, -1), (X + 330, .25, 1)): phut(c, a + sd * 120, Y + 60, t, tt, 60, 20 + sd, .4, (.96, .88, .74))
        phut(c, X, Y + 190, t, .5, 90, 23, .4, (.96, .88, .74))
        if b > 0:
            for q in range(7): bui(c, X - 420 + 140 * q, Y + 200 - 260 * (q % 3), 100 + 150 * b, 12, .62 * b, 20 + q, (.96, .86, .68))
        G(c, X, Y + 75, 225, 'hoang', t=t, squash=1 + .05 * math.sin(t * 40), non_dy=-14 * mk, tay_t=(-.1, 0), tay_p=(-.1, 0))
    return ra(ve, t, cam, lambda c: pop_text(c, 'ẦM!!!', 540, 430, t + .1, 0, .72, 165, stroke='#6b3410', bg='#ffb52e'), [bn(X, Y + 77, 230)])


BH = 905
def banh_nha(c, con=1.0, q=1.0, yv=0): V.vach_nam(c, X, Y + yv, W, H); V.banh(c, X, Y + yv, W * (.86 + .14 * q), BH * (.8 + .2 * q), con)
def lo_banh(c, so=True):
    """Lỗ cửa cái (và cửa sổ phải) đã bị bẻ ăn: lộ ruột bánh trắng."""
    cw, ch = W * .2, BH * .36; c.new_path(); rrect(c, X - cw / 2 - 4, Y - ch, cw + 8, ch + 6, W * .07); c.set_source_rgba(*rgb('#fff1cf')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(6); c.stroke(); r = random.Random(3)
    for _ in range(22): c.arc(X + r.uniform(-.4, .4) * cw, Y - r.uniform(.06, .9) * ch, r.uniform(4, 10), 0, 7); c.set_source_rgba(.86, .70, .45, .6); c.fill()
    if so: rrect(c, X + .27 * W - W * .075, Y - BH * .37, W * .15, BH * .155, 22); c.set_source_rgba(*rgb('#fff1cf')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.stroke()
def lap(c, x, y, r, a):
    if a <= .02: return
    c.save(); c.translate(x, y); c.move_to(0, -r); [c.curve_to(0, 0, 0, 0, r * math.cos(a_), r * math.sin(a_)) for a_ in (0, math.pi / 2, math.pi, -math.pi / 2)]; c.set_source_rgba(1, 1, .85, a); c.fill(); c.restore()


def s_banh(c, t, dur):
    b = 1 - kep(t / .22); q = kep(bat(t / .34), 0, 1.06); cam = may(t, (0, (520, 1090), (540, 1040), 1.0), (dur, (510, 1140), (540, 1060), 1.07), rung=((.42, 9, .3),)); d = t - .42; m = NC.dien_mat(t, [(-1, 'hoang', (.5, -.5)), (.4, 'to_mo', (.8, -.9))]); mx = tr(1200, 800, em((t - .3) / .45))
    def ve(c):
        banh_nha(c, 1, q); V.khoi(c, X - 170, 830, t); V.khoi(c, X + 220, 960, t + 1); yn = Y - 715 - (640 * (1 - kep(t / .42) ** 2) if d < 0 else -16 * math.exp(-8 * d) * math.cos(d * 26)); N(c, X - 150, yn, 200, t, rot=-1.0 - 3 * (1 - kep(t / .42)), sq=.2 * math.exp(-8 * d) if d > 0 else 0, bong=d > .2)
        G(c, 195, Y + 185, 275, m['bieu_cam'], t=t, look=m['look'], chop=m['chop'], tay_t=(.9, 0), tay_p=(.9, 0), squash=nh(t, .035)); M(c, mx, Y + 165, 205, 'to_mo', t, (-.8, -.9), dy=12 * abs(math.sin(t * 16)) * (t < .75), tay=((-46, -30), (46, -30)))
        for i, (x_, y_) in enumerate(((X - 260, 900), (X + 90, 700), (X + 250, 1120), (X - 60, 1250), (X + 20, 560))): lap(c, x_, y_, 52, max(0, math.sin((t - .25) * 7 - i * 1.25)) * (t > .25))
        if b > 0:
            for k in range(7): bui(c, X - 420 + 140 * k, Y + 200 - 260 * (k % 3), 250, 12, .62 * b, 20 + k, (.96, .86, .68))
    return ra(ve, t, cam, None, [bn(195, Y + 187, 275), bn(mx, Y + 167, 220), (X, Y + 6, 320, 22, .5)])


def s_can(c, t, dur):
    m = NC.dien_mat(t, [(-1, 'to_mo', (.6, -.6)), (.32, 'thich', (.45, -.6))]); ho = 1 - bat((t - .28) / .2) if t > .28 else 1.0; gx, gy = 330, Y + 60
    cam = may(t, BC.co_canh(0, 'can', gx, gy, 640, (480, 1110)), BC.co_canh(.4, 'can', gx, gy, 600, (480, 1110)), BC.co_canh(dur, 'can', gx, gy, 565, (480, 1110)))
    def ve(c):
        V.vach_nam(c, X + 170, Y - 60, W, H); V.banh(c, X + 190, Y - 60, W, BH); V.khoi(c, X + 90, 830, t)
        G(c, gx, gy, 330, m['bieu_cam'], look=m['look'], chop=m['chop'], t=t, tay_t=(1, 0), tay_p=(1, 0), squash=nh(t, .03), non_dy=22 * ho, non_tilt=.10 * ho)
        for i in range(3): lap(c, gx + (-190, 175, 205)[i], gy - (330, 420, 210)[i], 34, max(0, math.sin((t - .3) * 9 - i * 1.4)) * (t > .3))
    return ra(ve, t, cam, lambda c: phu_de(c, 'Nhà… ĂN ĐƯỢC?!', 'The house is… FOOD?!', t, -.05, dur, YC, 72), [bn(gx, gy, 330)])


# ------------------------------------------------------------------ 20,0 ăn nhà theo phách
def manh(c, x, y, w, h, rot, an=0.0, cs=False):
    """Mảnh bánh (cánh cửa / khung cửa sổ), an: phần đã cắn từ mép trái trên."""
    c.save(); c.translate(x, y); c.rotate(rot); c.push_group(); rrect(c, -w / 2, -h / 2, w, h, w * .3); g = cairo.LinearGradient(-w / 2, -h / 2, w / 2, h / 2); g.add_color_stop_rgba(0, *rgb('#eaa652')); g.add_color_stop_rgba(1, *rgb('#9c5522')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.stroke()
    for e in (-.18, .16): c.move_to(-w * .22, h * (e + .06)); c.line_to(w * .22, h * (e - .06)); c.set_source_rgba(1, .93, .76, 1); c.set_line_width(9); c.set_line_cap(1); c.stroke()
    if cs: rrect(c, -w * .24, -h * .24, w * .48, h * .48, 8); c.set_operator(cairo.OPERATOR_CLEAR); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    for i in range(int(an * 6 + .01)): c.set_operator(cairo.OPERATOR_CLEAR); c.arc(-w * .42 + (i % 3) * w * .3, -h / 2 + (i // 3) * h * .22, w * .22, 0, 7); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint(); c.restore()


def s_an(c, t, dur):
    b = t / PH; f = b % 1; ngoam = math.exp(-f * 5); n = int(b); cam = may(t, (0, (510, 1160), (540, 1080), 1.04), (.2, (510, 1160), (540, 1080), 1.04), (1.2, (500, 1230), (540, 1155), 1.13), (dur, (505, 1220), (540, 1140), 1.08), rung=((.02, 10, .25),)); gx, gy, s = 300, Y + 170, 330; mx, my, ms = 770, Y + 150, 235
    def ve(c):
        banh_nha(c); V.khoi(c, X + 220, 960, t + 1)
        lo_banh(c)
        N(c, X - 150, Y - 715, 200, t, rot=-1.0); zzz(c, X - 70, Y - 860, t, .8)
        G(c, gx, gy, s, 'cuoi' if f > .45 else 'thich', look=(.4, .3), t=t, squash=1 - .075 * ngoam, rot=.05 * math.sin(b * math.pi), tay_t=(-1.05, 0), tay_p=(-1.05, 0), wx=1 + .035 * n, non_dy=-10 * ngoam)
        kx = 92 - 22 * ngoam; manh(c, gx + kx, gy - s * .40, 104, 200, -.45 - .12 * ngoam, min(1, n * .17)); tay_truoc(c, gx, gy, s, [(-32, 8, 4, 36, -10), (32, 8, 40, 40, 8)])
        M(c, mx, my, ms, 'cuoi' if f < .5 else 'thich', t, (-.4, .2), dy=9 * ngoam, sq=1 - .08 * ngoam, tay=((-24, -6), (20, -2)), wx=1 + .03 * n); manh(c, mx - 30, my - ms * .22, 104, 104, .2 - .15 * ngoam, 0, True)
        V.hu_men(c, 560, Y + 215, 125, 1.5, day=.0, nap=False)
        for i in range(5): vun_bay(c, gx + 50, gy - s * .72, t, i * PH, 10, 30 + i, .8); vun_bay(c, mx - 30, my - ms * .5, t, i * PH + .02, 7, 50 + i, .6)
    return ra(ve, t, cam, lambda c: phu_de(c, 'Bạn ăn CỬA hay MÁI trước?', 'Door or roof first?', t, .2, dur, YC, 54), [bn(gx, gy, s), bn(mx, my, 240), (X, Y + 6, 320, 22, .5)])


# ------------------------------------------------------------------ 22,25 Nếp ăn luôn cái giường
def s_nep(c, t, dur):
    be = kep((t - .22) / .14); dua = em((t - .45) / .25); nhai = .7 < t < 1.42; ngu = em((t - 1.4) / .16); chop = 1 - .42 * em((t - .02) / .14) + .42 * ngu; w = math.sin((t - .7) * 2 * math.pi / .25); cam = may(t, (0, (520, 1010), (540, 1000), 1.0), (dur, (530, 1010), (540, 1000), 1.08))
    def ve(c):
        V.bot(c, 540, 2450, 1900, 1660, 'nha', nuong=1, rung=0)
        c.save(); c.translate(845, 1235); c.rotate(.75); _el(c, 0, 0, 92, 64); c.set_source_rgba(*rgb('#fff1cf')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.stroke(); c.restore() if True else None
        c.new_path(); nep2(c, 500, 1050, 560, 'vui' if not nhai else ('cuoi' if w > 0 else 'vui'), (.5 * (1 - dua), .2), chop if not nhai else .55, rot=-.42, tay_p=(.05 if t < .2 or t > 1.3 else -1.05, 0), tay_t=(-.2, 0), squash=1 + .03 * math.sin(t * 4) - .035 * (w > 0) * nhai, t=t * .5)
        px, py = 850, tr(1230, 1150, be); px, py = tr(px, 655, dua), tr(py, 1118, dua); cn = 0 if t < .7 else 1 if t < .95 else 2 if t < 1.2 else 3
        if cn < 3:
            s_ = (1, .72, .42)[cn]; c.save(); c.translate(px, py); c.rotate(.5); V.bot(c, 0, 90 * s_, 215 * s_, 165 * s_, 'cuc', nuong=1); c.restore()
        if .2 <= t <= 1.3: qx, qy = (px + 26 - 500) / 5.6, (py + 40 - 1050) / 5.6; c.save(); c.translate(500, 1050); c.scale(5.6, 5.6); _chi(c, 36, -8, qx, qy, 6, day=4.4); c.restore()
        for i in range(3): vun_bay(c, 640, 1110, t, .7 + .25 * i, 12, 70 + i, .75)
        if ngu > .5: q = .5 + .5 * math.sin((t - 1.5) * 7); r = 40 + 34 * q; c.arc(585 + r * .8, 1085, r, 0, 7); c.set_source_rgba(.75, .92, 1, .6); c.fill_preserve(); c.set_source_rgba(.35, .55, .75, .95); c.set_line_width(6); c.stroke()
    return ra(ve, t, cam, lambda c: phu_de(c, 'Ủa… giường ăn được hả?', 'Wait… my bed is edible?', t, .06, dur, YC, 64), co=.6)


# ------------------------------------------------------------------ 24,0 ba cú ăn sạch, 25,25 Nếp rơi bịch
def s_sach(c, t, dur):
    n = 0 if t < .02 else 1 if t < .5 else 2 if t < 1.0 else 3; con = (1, .66, .33, 0)[n]; mep = X - .52 * W + 1.04 * W * con; moc = (0, .02, .5, 1.0)[n]; e = math.exp(-6 * (t - moc)); d = t - 1.25; cam = may(t, (0, (510, 1120), (540, 1060), 1.02), (1.1, (510, 1120), (540, 1060), 1.02), (dur, (510, 1200), (540, 1080), 1.1), rung=((.02, 13, .25), (.5, 15, .25), (1.0, 18, .3), (1.25, 22)), troi=0)
    gx = tr((1000, mep + 170, mep + 170, X - 60)[n], (mep + 60, mep + 60, mep + 60, 250)[n], em((t - moc) / .2)) if n < 3 else tr(330, 235, em((t - 1.0) / .3)); wx = (1.0, 1.1, 1.22, 1.35)[n]
    def ve(c):
        V.vach_nam(c, X, Y, W, H)
        if n: V.vun(c, X + 90 + 30 * (n == 3), Y + 60, (200, 200, 290, 420)[n])
        if con > .02: V.banh(c, X, Y, W, BH, con)
        if con > .6: lo_banh(c, con > .95)
        M(c, tr(860, 830, em(t)), Y + 170, 205, 'cuoi' if (t * 4) % 1 < .5 else 'thich', t, (-.6, 0), dy=10 * e, sq=1 - .1 * e, wx=(1.1, 1.14, 1.18, 1.22)[n], tay=((-30, -10), (26, -6)))
        G(c, gx, Y + 185, 290, 'nham' if e > .45 and n < 3 else 'cuoi', look=(-.8, 0), t=t, squash=1 - .10 * e, wx=wx, tay_t=(.8, 0), tay_p=(.3, 0), rot=-.10 * e)
        V.hu_men(c, 700, Y + 215, 125, 1.5, day=.0, nap=False); rk = kep((t - 1.05) / .20); N(c, X - 150 + 130 * rk, Y - 715 + 895 * rk ** 2, 195, t, rot=-1.0 - .25 * (d > 0), sq=.35 * math.exp(-8 * d) if d > 0 else 0, bong=d > .15 or n < 3)
        for i, a in enumerate((.02, .5, 1.0)): vun_bay(c, (X + 300, X + 60, X - 150)[i], Y - 330, t, a, 34, 80 + i, 1.25, .6)
        phut(c, X - 20, Y + 175, t, 1.25, 60, 90, .35, (.93, .82, .64))
    return ra(ve, t, cam, None, [bn(gx, Y + 187, 300), bn(X - 20, Y + 180, 250 * (t > 1.2) + 1), bn(840, Y + 172, 220), (X, Y + 8, 320 * max(.3, con), 20, .4)])


# ------------------------------------------------------------------ 25,75 tối nay ngủ đâu
def s_ngu(c, t, dur):
    m = NC.dien_mat(t, [(-1, 'cuoi', (0, 0)), (.28, 'to_mo', (-1, -.1)), (.68, 'to_mo', (1, -.1)), (1.05, 'hoang', (0, 0)), (1.5, 'to_mo', (.9, .7)), (1.68, 'thich', (.7, .4))]); g_ = em((t - 1.66) / .2); gx = tr(315, 395, g_); gy, s = Y + 95, 345; hy = tr(Y + 120, Y - 300, em((t - 1.88) / .22)); lan = tr(1.5, .1, em((t - 1.88) / .22)); hx = tr(725, 620, em((t - 1.88) / .22))
    cam = may(t, (0, (530, 1240), (540, 1070), 1.0), (1.2, (520, 1250), (540, 1085), 1.06), (1.5, (520, 1260), (540, 1090), 1.07), (dur, (510, 1230), (540, 1090), 1.16), rung=((1.05, 9, .3),))
    def ve(c):
        V.vach_nam(c, X, Y - 210, W, H); V.vun(c, 600, Y + 5, 400)
        M(c, 840, Y + 70, 215, 'cuoi' if t < .5 else 'to_mo' if t < 1.05 else 'hoang', t, (-.6 if t < .7 else .5, -.1), wx=1.24, dy=3 * math.sin(t * 5), tay=((-24, 14), (24, 14)))
        if t < 1.88: V.hu_men(c, hx, hy, 135, lan, day=.0, nap=False)
        cy = gy - s * .72 * .9; G(c, gx, gy - 60 * math.sin(g_ * math.pi), s, m['bieu_cam'], look=m['look'], chop=m['chop'], wx=1.32, squash=.92 + .02 * math.sin(t * 6), t=t, tay_t=(-1.05, 0) if t < 1.0 else (.8, 0), tay_p=(-1.05, 0) if t < 1.0 or t >= 1.88 else (.8, 0) if t < 1.6 else (.1, 0), rot=.10 * g_)
        if t < 1.0: q = 5 * math.sin(t * 9); tay_truoc(c, gx, gy, s, [(-41, 16, -15, 41 + q, -9), (41, 16, 15, 41 + q, 9)])
        if t >= 1.88: V.hu_men(c, hx, hy, 150, lan, day=.0, nap=False); tay_truoc(c, gx, gy, s, [(45, 10, (hx - 50 - gx) / s * 100, (hy + 10 - gy + s * .72) / s * 100, 6)])
        N(c, 520, Y + 225, 190, t, rot=-1.25)
        if .28 < t < 1.6:
            for i in range(3): c.move_to(690 + 44 * i, Y - 330 - 10 * math.sin(t * 5 + i)); c.arc(690 + 44 * i, Y - 330 - 10 * math.sin(t * 5 + i), 9, 0, 7); c.set_source_rgba(1, 1, 1, .85 * kep((t - .3 - .15 * i) * 6)); c.fill()
    return ra(ve, t, cam, lambda c: phu_de(c, 'Ăn hết nhà…\ntối nay NGỦ ĐÂU?!', 'We ate the house… now where do we sleep?!', t, .12, dur, 310, 62), [bn(gx, gy, s * 1.3), bn(840, Y + 72, 290), bn(520, Y + 225, 260)])


# ------------------------------------------------------------------ 28,0 một hạt men cuối cùng
def s_hat(c, t, dur):
    l = math.sin(kep(t / .5) * math.pi * 4) * (t < .5); hx, hy = 575, 790 + 26 * l; th = -2.45 + .10 * l; mx, my = hx + 347 * math.sin(th) * 1.0, hy - 347 * math.cos(th); k = kep((t - .5) / .42); gy = tr(my + 10, Y + 20, k ** 2); m = NC.dien_mat(t, [(-1, 'thich', (-.8, 0)), (.55, 'to_mo', (-1, .9))]); cam = may(t, (0, (540, 1000), (540, 960), 1.0), (.5, (530, 1010), (540, 960), 1.02), (dur, (470, 1110), (530, 960), 1.12))
    def ve(c):
        V.vach_nam(c, X, Y - 190, W, H); V.vun(c, 440, Y + 110, 600); G(c, 925, 1290, 600, m['bieu_cam'], look=m['look'], chop=m['chop'], tay_t=(.7, 0), t=t, wx=1.12); V.hu_men(c, hx, hy, 600, th, day=.0, nap=False); _chi(c, 800, 900, hx + 205, hy + 60, 20, day=26)
        if t > .46:
            r = 1 + .15 * math.sin(t * 30); g = cairo.RadialGradient(mx, gy, 6, mx, gy, 140 * r); g.add_color_stop_rgba(0, 1, 1, .75, 1); g.add_color_stop_rgba(.3, 1, .9, .4, .75); g.add_color_stop_rgba(1, 1, .9, .4, 0); c.set_source(g); c.arc(mx, gy, 140 * r, 0, 7); c.fill()
            c.save(); c.translate(mx, gy); c.rotate(t * 5); _el(c, 0, 0, 34, 26); c.set_source_rgba(.86, .58, .24, 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(6); c.stroke(); _el(c, -10, -8, 9, 6); c.set_source_rgba(1, .95, .8, .9); c.fill(); c.restore(); lap(c, mx, gy, 78 * r, .8)
    return ra(ve, t, cam, None, [(440, Y + 112, 250, 20, .5)], co=.6)


# ------------------------------------------------------------------ 29,0 vụn phồng thành nhà, vách bật dựng; 30,0 chặn cửa, nối về khung đầu
def s_dung(c, t, dur):
    k = bat(t / .3); jg = .05 * math.sin(t * 40) * math.exp(-4 * t); b = tr(0, .74, em((t - .22) / .1)) if t < .5 else tr(.74, 1.0, em((t - .48) / .1)); rm = kep((t - .5) / .25); du = bat((t - .75) / .25) if t > .75 else 0
    cam = may(t, (0, (520, 1130), (540, 1060), 1.05), (.3, (520, 1110), (540, 1050), 1.0), (dur, *CAM0), rung=((0, 22), (.25, 12, .2), (.5, 14, .2), (.75, 24, .4)))
    def ve(c):
        if t < .75:
            if t < .25: V.vun(c, X, Y + 40, 420 * (1 - .5 * t / .25))
            V.bot(c, X, Y, (260 + (W * .84 - 260) * k) * (1 - jg), (130 + (H * .88 - 130) * k) * (1 + jg), 'cuc', 'nha', kep(k), t=t); V.vach_nam(c, X, Y, W, H, b); N(c, X + 90, Y - (130 + (H * .88 - 130) * k) + 20 - 60 * math.sin(kep(t / .5) * math.pi), 190, t, rot=-.9)
            if rm > 0: c.save(); c.translate(X, tr(80, Y - 440, rm ** 1.6)); c.rotate(-.25 * (1 - rm)); V._mai(c, 0, 0, W, 440); c.restore()
        else: V.nha(c, X, Y, W, H, t + 30 - 1, phong=1, lua=1, dun=.52 + .06 * du); N(c, X + 150, Y - 790 + 60 * (1 - kep(du)), 190, t, rot=-.75)
        G(c, 185, Y + 160, 270, 'hoang', tay_t=(1, 0), tay_p=(1, 0), t=t, wx=1.12, squash=1 - .12 * math.sin(t * 26) * (t < .4)); M(c, 880, Y + 150, 190, 'hoang', t, (-.8, -.6), tay=((-30, -44), (30, -44)), wx=1.1, dy=5 * math.sin(t * 38))
        phut(c, X, Y - 30, t, 0, 100, 40); phut(c, X, Y + 40, t, .5, 60, 41, .3); phut(c, X, Y - 420, t, .75, 70, 42, .35, (.93, .84, .62))
    return ra(ve, t, cam, None, [bn(185, Y + 162, 300), bn(880, Y + 152, 210), (X, Y + 6, 320, 22, .45)])


def s_vong(c, t, dur):
    k = em(t / .32); q = bat((t - 1.0) / .28) if t > 1.0 else 0; p = .56 + .10 * em(t) + .22 * q; p = p + (.03 * math.sin((t - 2.0) * 9)) * em((t - 1.3) / .4); mq = kep((t - .1) / .8)
    cam = may(t, (0, *CAM0), (.45, (510, 1220), (540, 1150), 1.05), (1.0, (510, 1220), (540, 1150), 1.05), (1.4, *CAM0), rung=((.3, 10, .2), (1.0, 20, .4)), troi=0)
    def ve(c):
        T = t - 2.0 if t > 1.3 else t + 30; nha_phong(c, T, p, dx=-300 * (1 - k), dy=22 * (1 - k), T=T, chay=(1 - k)); phut(c, X + 130, Y - 60, t, 1.0, 40, 44)
        if mq < 1: M(c, 880 + 480 * em(mq), Y + 170, 190, 'hoang', t, (.4, 0), tay=((-30, -44), (30, -44)), wx=1.1, dy=26 * abs(math.sin(t * 14)) - 13, rot=.16)
    return ra(ve, t, cam, lambda c: phu_de(c, 'Theo dõi nha!', 'Follow for more!', t, .05, 1.35, 270, 72), [bn(X - 80 - 300 * (1 - k), Y + 142, 320), (X, Y + 6, 320, 22, .45)])


SCENES = [(s_moc, 1.25), (s_tua, .75), (s_doi, 1.0), (s_san, 1.0), (s_hu, 1.25), (s_do, .75), (s_de, 1.5), (s_non, 1.0), (s_nhet, 1.0), (s_lu, 1.0), (s_phan, 1.5), (s_ket, 1.5), (s_lang, 1.0), (s_phong2, 1.75), (s_la, .75),
          (s_am, .75), (s_banh, 1.25), (s_can, 1.0), (s_an, 2.25), (s_nep, 1.75), (s_sach, 1.75), (s_ngu, 2.25), (s_hat, 1.0), (s_dung, 1.0), (s_vong, 2.0)]
MOC, _t = {}, 0.0
for _f, _d in SCENES: MOC[_f.__name__] = _t; _t += _d
assert abs(_t - 32) < 1e-6
