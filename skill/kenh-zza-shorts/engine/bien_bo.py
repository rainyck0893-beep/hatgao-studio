"""BÃI BIỂN CẮT LỚP (Tập 11, Duet 23/12): thấy cùng lúc trên bờ, mặt nước và đáy biển. Hai cảnh dùng chung trời: 'bo' (bãi cát dốc xuống biển) và 'khoi' (ngoài khơi).
    import bien_bo as BB
    BB.lay('bo'|'khoi')                      # AS.Canh; mặt nước tĩnh y = BB.WL; BB.san(x) = độ cao cát / đáy
    BB.nuoc_sau(c, T, canh, bien_do)         # khối nước sau nhân vật (gọi đầu ve_nhan_vat)
    BB.nuoc_truoc(c, T, canh, bien_do)       # màng nước trong + bọt mặt nước trước nhân vật (gọi trong ve_truoc)
    BB.phao_vit(c, x, y, r, phan, t)         # phao vịt vàng: phan 'sau' rồi nhân vật rồi 'truoc'
    BB.thung(c, R, phan)                     # nón lá lật ngược thành thuyền thúng (gốc 0,0 = tâm miệng nón)
    BB.song_lon(c, x, h, t)                  # sóng lớn cuộn sang trái, đỉnh cao h trên mặt nước"""
import math, random, cv2
import cairocffi as cairo
from core import rgb, ease, lerp, rrect, H
import anh_sang as AS, nen_chi_tiet as N
from nang_cap import INK, _el
from ruong_muoi import _g

CT, SUN, WL = 800, (300, 470), 1200
AS.BANG_MAU['bien_trua'] = dict(dinh='#1668c9', giua='#4fb4ef', chan='#ffe6b8', nang='#fffbe0', may_sang='#ffffff', may_toi='#8fb9e6')
_C = {}


def san(x):
    """Độ cao mặt cát (y) theo x: bãi cát bên trái, thoải xuống đáy biển bên phải."""
    if x < 420: return 1128 + 10 * math.sin(x * .011)
    k = ease((x - 420) / 420); return lerp(1128 + 10 * math.sin(4.62), 1560, k) + 6 * math.sin(x * .03) * k


def eta(x, T, bd=1.0, bu=None):
    """Độ cao mặt nước. bu(x): phần dâng thêm (dương = cao lên)."""
    y = WL + bd * (9 * math.sin(x / 92 - 2.4 * T) + 6 * math.sin(x / 47 + 3.3 * T))
    return y - (bu(x) if bu else 0)


# ------------------------------------------------------------------ lớp tĩnh
def _la_dua(c, x, y, L, a, mau, mau2):
    c.save(); c.translate(x, y); c.rotate(a); c.move_to(0, 0); c.curve_to(L * .35, -L * .22, L * .75, -L * .12, L, L * .16); c.curve_to(L * .7, L * .02, L * .35, -L * .04, 0, L * .06); c.close_path(); _g(c, 0, 0, L, 0, (0, mau), (1, mau2)); c.fill()
    for i in range(14):
        k = .1 + i / 17; px, py = L * k, L * (-.19 * math.sin(math.pi * k * .9) + .14 * k * k); d = L * .27 * math.sin(math.pi * min(1, k * .8 + .18))
        c.move_to(px, py); c.line_to(px + d * .55, py + d); c.line_to(px + L * .035, py + 2); c.close_path(); c.set_source_rgba(*rgb(mau if i % 2 else mau2)); c.fill()
    c.restore()
def dua(c, x, y, h, ngh, seed=1, day=26):
    r = random.Random(seed); p = lambda k: (x + ngh * k * k, y - h * k)
    for w, m in ((day + 7, '#5a3520'), (day, '#a8703f')):
        for i in range(14): k0, k1 = i / 14, (i + 1) / 14; c.move_to(*p(k0)); c.line_to(*p(k1)); c.set_source_rgba(*rgb(m)); c.set_line_width(w * (1 - .45 * k0)); c.set_line_cap(1); c.stroke()
    for i in range(1, 14): px, py = p(i / 14); w = day * (1 - .45 * i / 14) * .5; c.move_to(px - w, py + 3); c.curve_to(px - w * .3, py + 8, px + w * .3, py + 8, px + w, py + 1); c.set_source_rgba(.32, .18, .1, .7); c.set_line_width(2.5); c.stroke()
    tx, ty = p(1)
    for a in (2.75, 3.45, 3.95, -1.95, -1.1, -.55, .05, .55): _la_dua(c, tx, ty, h * .46 * r.uniform(.9, 1.1), a if abs(a) < 1.6 else a, '#2f9a4b' if r.random() < .5 else '#46b553', '#1d6f42')
    for dx, dy in ((-14, 12), (12, 16), (0, 24)): N.khoi_tron(c, tx + dx, ty + dy, 15, 16, '#7a4a28', vien=True)


def _xa(c):
    r = random.Random(4); c.save(); c.scale(.5, .5)
    for x, w, h in ((40, 760, 190), (1720, 900, 250)):
        for k in range(9): N.khoi_tron(c, x + (k - 4) * w / 10, CT * 2 - h * (1 - abs(k - 4) / 5.2) * .5, w / 7.5, h * (1 - abs(k - 4) / 6), r.choice(['#4f9d76', '#5bab7f', '#438a6a']), vien=False, sang=.4, toi=.3)
    c.restore()
    for x, h, q in ((760, 120, 34), (830, 90, -26), (905, 104, 30)): dua(c, x, CT - 46, h, q, x, 9)
def _thung_xa(c):
    """Thuyền thúng và thuyền buồm nhỏ ngoài xa."""
    for x, y, q in ((640, 868, 1.0), (90, 905, 1.25)):
        c.save(); c.translate(x, y); c.scale(q, q); _el(c, 0, 0, 40, 9); c.set_source_rgba(.42, .24, .12, 1); c.fill(); c.move_to(-40, 0); c.curve_to(-34, 30, 34, 30, 40, 0); c.curve_to(20, 12, -20, 12, -40, 0); _g(c, -40, 0, 40, 0, (0, '#d99a52'), (1, '#8a5128')); c.fill(); c.restore()
    c.save(); c.translate(420, 842); c.move_to(-34, 0); c.line_to(34, 0); c.line_to(24, 14); c.line_to(-24, 14); c.close_path(); c.set_source_rgba(*rgb('#b8452f')); c.fill(); c.move_to(2, -4); c.line_to(2, -70); c.line_to(40, -8); c.close_path(); c.set_source_rgba(1, .97, .9, 1); c.fill(); c.move_to(-3, -4); c.line_to(-3, -58); c.line_to(-30, -8); c.close_path(); c.set_source_rgba(1, .8, .45, 1); c.fill(); c.restore()
def _dua_sau(c): dua(c, -70, 1140, 560, 210, 3, 34); dua(c, -150, 1140, 420, 60, 8, 28)
def du_che(c, x, y, h, r):
    """Dù bãi biển sọc đỏ trắng."""
    c.save(); c.translate(x, y); c.rotate(-.10); c.rectangle(-5, -h, 10, h); c.set_source_rgba(*rgb('#8a5a33')); c.fill()
    for i in range(6):
        a0, a1 = -r + i * r / 3, -r + (i + 1) * r / 3; c.move_to(0, -h - r * .62); c.curve_to(a0 * .55, -h - r * .60, a0 * .95, -h - r * .35, a0, -h); c.curve_to(a0 + r / 9, -h - 20, a1 - r / 9, -h - 20, a1, -h); c.curve_to(a1 * .95, -h - r * .35, a1 * .55, -h - r * .60, 0, -h - r * .62)
        c.set_source_rgba(*rgb('#ff5d52' if i % 2 == 0 else '#fff6e6')); c.fill_preserve(); c.set_source_rgba(.45, .15, .15, .8); c.set_line_width(3); c.stroke()
    _el(c, 0, -h - r * .64, 9, 9); c.set_source_rgba(*rgb('#ffc53d')); c.fill(); c.restore()
def _du(c): du_che(c, -28, 1142, 250, 165)
def _cat(c, seed=5):
    r = random.Random(seed)
    def d():
        c.move_to(-200, san(-200))
        for i in range(90): c.line_to(-200 + i * 17, san(-200 + i * 17))
        c.line_to(1320, H); c.line_to(-200, H); c.close_path()
    d(); _g(c, 0, 1110, 0, H, (0, '#ffe7b3'), (.16, '#f7cd8a'), (.5, '#d99a5e'), (1, '#8f5a4a')); c.fill_preserve(); c.save(); c.clip()
    for _ in range(520):
        x = r.uniform(-190, 1310); y = san(x) + 8 + 700 * r.random() ** 1.6; q = r.uniform(1.5, 4.5); _el(c, x, y, q * 1.5, q); c.set_source_rgba(*((1, .97, .82, .55) if r.random() < .5 else (.55, .32, .2, .35))); c.fill()
    for q in range(4):                                               # vân cát cắt lớp
        for i in range(90):
            x = -200 + i * 17; y = san(x) + 74 + 92 * q + 12 * math.sin(x * .009 + q * 2); c.line_to(x, y) if i else c.move_to(x, y)
        c.set_source_rgba(.52, .29, .2, .22); c.set_line_width(7); c.stroke()
    c.restore()
    for i in range(90): x = -200 + i * 17; c.line_to(x, san(x) + 3) if i else c.move_to(x, san(x) + 3)
    c.set_source_rgba(1, .98, .86, .9); c.set_line_width(7); c.stroke()
    for x, dy, q, m in ((640, 120, 26, '#ff9d8a'), (300, 90, 24, '#ffd2dd'), (930, 70, 28, '#f7b7d2'), (90, 150, 22, '#ffb07a'), (480, 200, 20, '#e7e3ff')):   # vỏ sò
        c.save(); c.translate(x, san(x) + dy); c.rotate(r.uniform(-.6, .6)); c.move_to(0, q); c.curve_to(-q * 1.5, q * .2, -q, -q, 0, -q); c.curve_to(q, -q, q * 1.5, q * .2, 0, q); c.set_source_rgba(*rgb(m)); c.fill_preserve(); c.set_source_rgba(.5, .25, .25, .8); c.set_line_width(3); c.stroke()
        for a in (-.6, -.2, .2, .6): c.move_to(0, q * .9); c.line_to(q * a * 1.2, -q * .7)
        c.set_source_rgba(.5, .25, .25, .5); c.set_line_width(2); c.stroke(); c.restore()
def san_ho(c, x, y, q, m, r):
    def nhanh(x, y, a, L, w, n):
        x1, y1 = x + L * math.cos(a), y + L * math.sin(a)
        for ww, mm in ((w + 6, (.35, .12, .25, .9)), (w, rgb(m))): c.move_to(x, y); c.line_to(x1, y1); c.set_source_rgba(*mm); c.set_line_width(ww); c.set_line_cap(1); c.stroke()
        if n:
            for d in (-.55, .1, .6): nhanh(x1, y1, a + d + r.uniform(-.15, .15), L * .72, w * .74, n - 1)
    nhanh(x, y, -math.pi / 2, 34 * q, 15 * q, 2)
def _gan(c):
    r = random.Random(2)
    for x, y, q, m in ((-90, 1930, 3.0, '#e24d7a'), (1150, 1940, 3.3, '#ff8a3c')): san_ho(c, x, y, q, m, r)
def _gan2(c):
    _la_dua(c, -190, 60, 560, .35, '#2a8f4a', '#176039'); _la_dua(c, -190, -10, 640, .05, '#39a652', '#1d6f42')
def bang(c, x, y):
    """Bảng gỗ LỚP BƠI THẦY MUỐI."""
    c.save(); c.translate(x, y); c.rotate(-.04)
    c.rectangle(-9, -190, 18, 260); c.set_source_rgba(*rgb('#7a4a2a')); c.fill()
    rrect(c, -150, -335, 300, 150, 16); _g(c, 0, -335, 0, -185, (0, '#e2a868'), (1, '#b9773f')); c.fill_preserve(); c.set_source_rgba(.36, .2, .12, 1); c.set_line_width(6); c.stroke()
    c.select_font_face('Montserrat', 0, 1)
    for s, q, yy, m in (('LỚP HỌC BƠI', 36, -278, '#fffaf0'), ('THẦY MUỐI', 44, -222, '#ffe27a')):
        c.set_font_size(q); w = c.text_extents(s)[4]; c.move_to(-w / 2, yy); c.text_path(s); c.set_source_rgba(.32, .16, .08, 1); c.set_line_width(8); c.set_line_join(1); c.stroke_preserve(); c.set_source_rgba(*rgb(m)); c.fill()
    c.restore()
def _bang(c): bang(c, 300, 1130)


def lay(ten):
    if ten not in _C:
        cu = AS.Lop.mau_suong; AS.Lop.mau_suong = AS._hex('#bfe6f5')
        if 'troi' not in _C: _C['troi'] = AS.troi(mat_troi=SUN, chan_troi=CT, bang_mau='bien_trua', seed=21)
        xa = [AS.Lop(_xa, z=6, mat_nuoc=CT, phan_chieu=.5, chat_lieu=.3, suong=.30), AS.Lop(_thung_xa, z=3.2, mat_nuoc=884, phan_chieu=.35, suong=.05, mo=.7)]
        gan = [AS.Lop(_dua_sau, z=1.35, mo=.8, suong=.02, chat_lieu=.3), AS.Lop(_du, z=1.12, mo=0, suong=0), AS.Lop(_bang, z=1.02, mo=0, suong=0), AS.Lop(_cat, z=1.0, mo=0, chat_lieu=.7)] if ten == 'bo' else []
        _C[ten] = AS.Canh(_C['troi'], lop=xa + gan, truoc=[AS.Lop(_gan if ten == 'bo' else _gan, z=.6, chat_lieu=.2)], chan_troi=CT, mat_troi=SUN, mau_nuoc_xa='#9df0e4', mau_nuoc_gan='#1fa9c4', hao_quang=.2, bao_hoa=1.16, toi_vien=.2, am=.8, mep_lien=True)
        n = _C[ten].nuoc_nen; _C[ten].nuoc_nen = cv2.GaussianBlur(n, (0, 0), 60)      # mặt biển mịn, không còn mảng bóng mây vuông
        AS.Lop.mau_suong = cu
    return _C[ten]


# ------------------------------------------------------------------ nước động
def _duong(c, T, canh, bd, bu, lech=0.0, buoc=16):
    """Đường viền khối nước (mặt trên theo sóng, mặt dưới theo cát)."""
    xs = [x for x in range(-190, 1290, buoc)]; q = [(x, eta(x + lech, T, bd, bu)) for x in xs]
    if canh == 'bo': q = [(x, y) for x, y in q if y < san(x) + 2]
    if len(q) < 2: return None
    c.move_to(*q[0])
    for p in q[1:]: c.line_to(*p)
    if canh == 'bo':
        for x, _ in reversed(q): c.line_to(x, san(x) + 3)
    else: c.line_to(q[-1][0], H + 40); c.line_to(q[0][0], H + 40)
    c.close_path(); return q
def ca(c, x, y, s, m, t):
    c.save(); c.translate(x, y); c.scale(s, abs(s)); v = 5 * math.sin(t * 14); c.move_to(-14, 0); c.line_to(-30, -11 + v); c.line_to(-30, 11 + v); c.close_path()
    c.set_source_rgba(.10, .14, .35, .75); c.set_line_width(2.6); c.set_line_join(1); c.stroke_preserve(); c.set_source_rgba(*rgb(m)); c.fill(); _el(c, 0, 0, 20, 11); c.set_source_rgba(.10, .14, .35, .75); c.stroke_preserve(); c.set_source_rgba(*rgb(m)); c.fill(); _el(c, 8, 0, 0.1, 0.1); c.new_path(); _el(c, 9, -3, 3.4, 3.4); c.set_source_rgba(1, 1, 1, 1); c.fill(); _el(c, 10, -3, 1.7, 1.7); c.set_source_rgba(.1, .1, .2, 1); c.fill(); c.restore()
def nuoc_sau(c, T, canh='bo', bd=1.0, bu=None):
    if _duong(c, T, canh, bd, bu, 60) is None: return
    day = 1570 if canh == 'bo' else 1920
    _g(c, 0, WL - 30, 0, day, (0, (.42, .90, .88, .96)), (.12, (.20, .76, .84, .97)), (.55, (.07, .52, .78, .98)), (1, (.05, .27, .60, 1))); c.fill_preserve(); c.save(); c.clip()
    if canh == 'khoi':                                               # đồi san hô mờ xa dưới đáy
        for q, (y0, a, m) in enumerate(((1640, 46, (.05, .38, .68, .55)), (1740, 60, (.03, .25, .54, .75)))):
            c.move_to(-200, H)
            for i in range(60): x = -200 + i * 26; c.line_to(x, y0 + a * math.sin(x * .006 + q * 2.4) + 22 * math.sin(x * .021 + q))
            c.line_to(1360, H); c.close_path(); c.set_source_rgba(*m); c.fill()
        for i in range(11):
            x = -120 + i * 127; h = 130 + 50 * math.sin(i * 2.1); c.move_to(x - 9, 1800)
            c.curve_to(x - 20 + 18 * math.sin(T * 1.7 + i), 1800 - h * .4, x + 24 * math.sin(T * 1.7 + i + 1), 1800 - h * .7, x + 26 * math.sin(T * 1.7 + i + 1.6), 1790 - h); c.curve_to(x + 14 + 20 * math.sin(T * 1.7 + i + 1), 1800 - h * .6, x + 16, 1800 - h * .3, x + 9, 1800); c.close_path(); c.set_source_rgba(.04, .42, .50, .8); c.fill()
    if canh == 'bo':
        for x, q, m in ((925, 1.0, '#ff6f91'), (1120, 1.4, '#ff9a4d'), (1215, .9, '#c86bff')): san_ho(c, x, san(x) + 12, q, m, random.Random(int(x)))
    for i, (m, y, s, v) in enumerate((('#ffb03a', 1430, 1.15, 74), ('#ff6f7d', 1500, .95, -58), ('#ffe06a', 1465, .8, 92), ('#b58cff', 1610, 1.2, -66))):
        x = ((i * 377 + v * T) % 1500) - 200
        if canh == 'khoi' or (x > 760 and y < 1530): ca(c, x, y + 10 * math.sin(T * 2 + i), s if v > 0 else -s, m, T + i)
    c.restore(); c.new_path()
def nuoc_truoc(c, T, canh='bo', bd=1.0, bu=None, dam=1.0):
    q = _duong(c, T, canh, bd, bu)
    if q is None: return
    _g(c, 0, WL - 40, 0, 1650, (0, (.55, .97, .95, .28 * dam)), (.35, (.16, .70, .86, .22 * dam)), (1, (.03, .30, .64, .34 * dam))); c.fill_preserve(); c.save(); c.clip()
    for i in range(6):                                               # tia nắng xuyên nước
        x = -120 + i * 250 + 46 * math.sin(T * .6 + i * 1.7); w = 34 + 22 * math.sin(T * .9 + i); c.move_to(x, WL - 40); c.line_to(x + w, WL - 40); c.line_to(x + w + 210 + w, 1700); c.line_to(x + 190, 1700); c.close_path(); _g(c, 0, WL, 0, 1650, (0, (1, 1, .92, .24)), (1, (1, 1, .9, 0))); c.fill()
    for i in range(22):
        k = (T * (.10 + .03 * (i % 4)) + i * .173) % 1; x = (i * 137.7) % 1420 - 170 + 9 * math.sin(T * 2 + i); y = 1640 - 430 * k; _el(c, x, y, 3 + i % 4, 3 + i % 4); c.set_source_rgba(1, 1, 1, .45 * math.sin(math.pi * k)); c.fill()
    c.restore(); c.new_path()
    for w, m, dy in ((15, (.93, 1, .99, .95), 0), (5, (.10, .60, .74, .55), 13), (4, (1, 1, 1, .6), 26)):       # mép bọt mặt nước
        for i, (x, y) in enumerate(q): c.line_to(x, y + dy) if i else c.move_to(x, y + dy)
        c.set_source_rgba(*m); c.set_line_width(w); c.set_line_join(1); c.set_line_cap(1); c.stroke()
    for i in range(0, len(q), 3):                                    # cụm bọt lăn tăn
        x, y = q[i]; r = 9 + 5 * math.sin(i * 1.9 + T * 5); _el(c, x + 8 * math.sin(T * 3 + i), y - 1, r * 1.5, r * .75); c.set_source_rgba(1, 1, 1, .9); c.fill()
    if canh == 'bo': x, y = q[0]; [(_el(c, x - 10 + 17 * j, y + 5 + 3 * math.sin(T * 6 + j), 17, 9), c.set_source_rgba(1, 1, 1, .92), c.fill()) for j in range(4)]


def song_lon(c, x, h, t, y0=WL + 50):
    """Sóng lớn cuộn sang trái; x: chân trước, đỉnh cao h. Có lòng ống, vân nước, bọt ngón tay."""
    P_ = lambda a, b: (x + a * h, y0 - b * h)
    def than():
        c.move_to(*P_(-.10, -.12)); c.curve_to(*P_(.22, .05), *P_(.42, .30), *P_(.34, .62)); c.curve_to(*P_(.27, .82), *P_(.02, .86), *P_(-.12, .66))
        c.curve_to(*P_(-.10, .98), *P_(.28, 1.14), *P_(.62, .96)); c.curve_to(*P_(1.05, .72), *P_(1.35, .22), *P_(2.1, .02)); c.line_to(*P_(2.1, -.12)); c.close_path()
    c.push_group(); than(); _g(c, *P_(-.1, 1), *P_(.9, 0), (0, '#8ff3ea'), (.35, '#35c3d6'), (.75, '#0f83bd'), (1, '#0a5a9a')); c.fill_preserve(); c.save(); c.clip()
    for i in range(9):                                               # vân nước chạy theo lưng sóng
        q = i / 9; c.move_to(*P_(.12 + .16 * i, -.12)); c.curve_to(*P_(.42 + .15 * i, .25 + .06 * math.sin(t * 6 + i)), *P_(.50 + .10 * i, .65 - .05 * i), *P_(.18 + .10 * i, 1.0 - .05 * i)); c.set_source_rgba(*((1, 1, 1, .42) if i % 2 else (.03, .30, .60, .45))); c.set_line_width(h * (.030 if i % 2 else .045)); c.stroke()
    c.restore(); than(); c.set_source_rgba(.03, .26, .50, 1); c.set_line_width(6); c.stroke(); c.pop_group_to_source(); mk = cairo.LinearGradient(0, WL - 30, 0, WL + 85); mk.add_color_stop_rgba(0, 0, 0, 0, 1); mk.add_color_stop_rgba(1, 0, 0, 0, 0); c.mask(mk)      # chân sóng tan vào mặt nước
    r = random.Random(3); mep = []
    for i in range(26):                                              # bọt trắng dọc môi sóng
        k = i / 25
        if k < .5: u = k / .5; a, b = lerp(-.12, .28, u) - .05 * math.sin(math.pi * u), lerp(.66, 1.05, u ** .7)
        else: u = (k - .5) / .5; a, b = lerp(.28, 1.02, u), lerp(1.05, .70, u ** 1.6)
        mep.append((a, b, r.uniform(.045, .085) * (1.1 - .5 * k)))
    for mau, th in (((.03, .26, .50, 1), 6), ((1, 1, 1, 1), 0)):
        for i, (a, b, q) in enumerate(mep): px, py = P_(a, b); _el(c, px + 5 * math.sin(t * 9 + i), py + 5 * math.cos(t * 8 + i * 2), q * h + th, q * h + th); c.set_source_rgba(*mau); c.fill()
    for i in range(9):                                               # ngón bọt nhỏ giọt ở mũi sóng
        a = -.14 - .035 * (i % 3) + .012 * i; b = .62 - .035 * i - .05 * ((t * 1.6 + i * .31) % 1); px, py = P_(a, b); q = h * (.034 - .002 * i); _el(c, px, py, q + 4, q + 4); c.set_source_rgba(.03, .26, .50, 1); c.fill(); _el(c, px, py, q, q); c.set_source_rgba(1, 1, 1, 1); c.fill()
def dinh_song(x, h, y0=WL + 30): return x + .45 * h, y0 - 1.03 * h


# ------------------------------------------------------------------ đạo cụ
def phao_vit(c, x, y, r, phan, t=0.0, rot=0.0):
    """Phao vịt vàng: vòng phao nhìn chếch; phan 'sau' (nửa vòng sau), 'truoc' (nửa trước + đầu vịt)."""
    c.save(); c.translate(x, y); c.rotate(rot); ry, th = r * .34, r * .33
    if phan == 'sau':
        _el(c, 0, -ry * .55, r * .92, ry); c.set_source_rgba(.45, .27, .05, 1); c.set_line_width(th + 7); c.stroke(); _el(c, 0, -ry * .55, r * .92, ry); c.set_source_rgba(*rgb('#eda514')); c.set_line_width(th); c.stroke()
        c.save(); c.translate(r * 1.02, -ry * .3); c.rotate(-.5 + .1 * math.sin(t * 9)); c.move_to(0, 10); c.curve_to(r * .3, 0, r * .42, -r * .22, r * .34, -r * .34); c.curve_to(r * .15, -r * .3, 0, -r * .2, -r * .1, 0); c.close_path(); c.set_source_rgba(*rgb('#ffc62e')); c.fill_preserve(); c.set_source_rgba(.45, .27, .05, 1); c.set_line_width(4); c.stroke(); c.restore()
    else:
        def cung(): c.save(); c.scale(1, ry / r); c.new_sub_path(); c.arc(0, 0, r * .96, -.12, math.pi + .12); c.restore()
        cung(); c.set_line_cap(1); c.set_source_rgba(.45, .27, .05, 1); c.set_line_width(th * 1.18 + 7); c.stroke(); cung(); _g(c, 0, -th * .4, 0, ry + th * .7, (0, '#ffe066'), (.5, '#ffc62e'), (1, '#e8960f')); c.set_line_width(th * 1.18); c.stroke()
        c.save(); c.scale(1, ry / r); c.new_sub_path(); c.arc(0, -r * .16, r * .9, .5, 1.5); c.restore(); c.set_source_rgba(1, 1, 1, .6); c.set_line_width(th * .16); c.stroke()
        hx, hy = -r * .93, -r * .52; c.move_to(hx + r * .26, -2); c.curve_to(hx + r * .30, -r * .2, hx + r * .2, -r * .3, hx + r * .2, hy); c.line_to(hx - r * .2, hy); c.curve_to(hx - r * .3, -r * .2, hx - r * .34, 0, hx - r * .22, 8); c.close_path(); c.set_source_rgba(*rgb('#ffc62e')); c.fill_preserve(); c.set_source_rgba(.45, .27, .05, 1); c.set_line_width(4); c.stroke()
        c.move_to(hx - r * .20, hy - 4); c.curve_to(hx - r * .5, hy - r * .06, hx - r * .56, hy + r * .06, hx - r * .54, hy + r * .10); c.curve_to(hx - r * .4, hy + r * .14, hx - r * .25, hy + r * .12, hx - r * .15, hy + r * .10); c.close_path(); c.set_source_rgba(*rgb('#ff7a2f')); c.fill_preserve(); c.set_source_rgba(.45, .2, .05, 1); c.set_line_width(4); c.stroke()
        _el(c, hx, hy - r * .06, r * .29, r * .28); _g(c, 0, hy - r * .3, 0, hy + r * .25, (0, '#ffe46e'), (1, '#ffbe22')); c.fill_preserve(); c.set_source_rgba(.45, .27, .05, 1); c.set_line_width(4); c.stroke()
        _el(c, hx - r * .09, hy - r * .10, r * .06, r * .08); c.set_source_rgba(.12, .08, .06, 1); c.fill(); _el(c, hx - r * .11, hy - r * .13, r * .022, r * .026); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.restore()


def thung(c, R, phan, sau=.92):
    """Nón lá lật ngược: 'trong' (lòng nón) rồi nhân vật rồi 'ngoai' (sườn nón trước). Đáy nhọn ở (0, sau·R)."""
    e = .20; D = sau * R
    if phan == 'trong':
        _el(c, 0, 0, R, R * e); _g(c, -R, 0, R, 0, (0, '#9a6b2f'), (.5, '#c4924a'), (1, '#7d5222')); c.fill_preserve(); c.save(); c.clip()
        for i in range(-10, 11): c.move_to(0, R * .5); c.line_to(i * R / 9, -R * e); c.set_source_rgba(.36, .22, .08, .5); c.set_line_width(3); c.stroke()
        c.restore(); _el(c, 0, 0, R, R * e); c.set_source_rgba(*rgb('#7f5424')); c.set_line_width(6); c.stroke(); return
    def d():
        c.move_to(-R, 0); c.curve_to(-R * .66, R * e * 1.34, R * .66, R * e * 1.34, R, 0); c.curve_to(R * .72, D * .42, R * .26, D * .86, 0, D); c.curve_to(-R * .26, D * .86, -R * .72, D * .42, -R, 0); c.close_path()
    d(); g = cairo.LinearGradient(-R, 0, R, D * .5)
    for k, m in ((0, '#fdeaa8'), (.5, '#ecc56e'), (1, '#b98540')): g.add_color_stop_rgba(k, *rgb(m))
    c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    for f in (.84, .68, .52, .36, .2): c.move_to(-R * f, D * (1 - f) * .86); c.curve_to(-R * f * .6, D * (1 - f) * .86 + R * f * e * 1.3, R * f * .6, D * (1 - f) * .86 + R * f * e * 1.3, R * f, D * (1 - f) * .86); c.set_source_rgba(.55, .36, .14, .6); c.set_line_width(4); c.stroke()
    for i in range(-9, 10): c.move_to(0, D); c.line_to(i * R / 8.5, -6); c.set_source_rgba(.55, .36, .14, .28); c.set_line_width(2.5); c.stroke()
    c.restore(); d(); c.set_source_rgba(*rgb('#7f5424')); c.set_line_width(6); c.stroke()
    c.move_to(-R, 0); c.curve_to(-R * .66, R * e * 1.34, R * .66, R * e * 1.34, R, 0); c.set_source_rgba(*rgb('#fff1bd')); c.set_line_width(11); c.set_line_cap(1); c.stroke()


def mai(c, x, y, L, a):
    """Mái chèo gỗ sọc đỏ; (x, y) chỗ tay nắm, a: góc hướng xuống nước."""
    c.save(); c.translate(x, y); c.rotate(a)
    c.move_to(-L * .3, 0); c.line_to(L * .7, 0); c.set_source_rgba(.32, .18, .1, 1); c.set_line_width(17); c.set_line_cap(1); c.stroke_preserve(); c.set_source_rgba(*rgb('#c88a4a')); c.set_line_width(10); c.stroke()
    c.move_to(L * .62, -8); c.curve_to(L * .74, -30, L * .98, -28, L * 1.04, 0); c.curve_to(L * .98, 28, L * .74, 30, L * .62, 8); c.close_path(); c.set_source_rgba(*rgb('#ff6a4d')); c.fill_preserve(); c.set_source_rgba(.32, .18, .1, 1); c.set_line_width(4); c.stroke(); c.restore()


def coi(c, x, y, s, keu=0.0, t=0.0):
    """Còi đỏ của thầy; keu > 0: có vạch âm thanh."""
    c.save(); c.translate(x, y); c.scale(s, s); rrect(c, -4, -7, 20, 9, 3); c.set_source_rgba(*rgb('#ff4038')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(2.2); c.stroke(); _el(c, 0, 1, 9.5, 9.5); c.set_source_rgba(*rgb('#ff4038')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.stroke(); _el(c, 0, 1, 3.6, 3.6); c.set_source_rgba(1, .9, .6, 1); c.fill()
    if keu > 0:
        for i, a in enumerate((-.9, -.35, .2)): q = 24 + 5 * math.sin(t * 40 + i); c.move_to(q * math.cos(a), q * math.sin(a) - 3); c.line_to((q + 16 * keu) * math.cos(a), (q + 16 * keu) * math.sin(a) - 3); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(4.5); c.set_line_cap(1); c.stroke()
    c.restore()
