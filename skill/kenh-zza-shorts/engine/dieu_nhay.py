"""ĐIỆU NHẢY (Duet 22/12) – khung xương 2D + bộ động tác nhảy bám phách cho nhân vật Hạt Gạo.
Mỗi nhân vật có tạo hình gốc (gao2, nep2, trau, caphe, giot) nhưng tay chân tính theo ĐIỂM ĐẶT: bàn chân đứng yên trên sàn khi thân nhún, bàn tay trễ hơn thân.
    import dieu_nhay as DN
    p = DN.nhun(b)                                  # b: phách (số thực); số nguyên = đúng phách, thân thấp nhất / chạm hướng mới đúng lúc đó
    DN.ve(c, 'gao', x, y_san, s, p, bc='cuoi', pk=('non',), t=t)
Động tác: nhun (nhún đổi chân) · lac (lắc hông, hai tay vẫy) · dam (nhấc chân rồi dậm đúng phách b0) · bay (bị hất lên, đáp đúng phách) · xoay · deo (kéo dẻo) · rut_re · tao_dang.
Trâu ở đây là bản ĐỨNG HAI CHÂN nhìn thẳng: giữ đầu, sừng, dây mũi, chuông tre của dao_cu.trau. pk: 'non' | 'khan' | 'kinh' | 'chuong' – đổi được giữa các bạn."""
import math
import cairocffi as cairo
from core import rgb, ease, lerp, rrect
from nang_cap import INK, _el, _chi, _than_gao, mat2, non_la, khoi, HINH, kieu_tay, _lw, TAY_MAU, TAY_VIEN

# vai: chỗ vai, hông; cao: tâm thân → bàn chân; tay/chan: độ dài chi; day: nét; dinh: đỉnh đầu; tran: (y trán, nửa rộng); mat: (y mắt, ex); co: y cổ
import nang_cap; nang_cap.BIEU_CAM.setdefault('lo', (1.0, .78, 'lo', 'meo', 1.06))          # lo lắng: mắt mở to, mày chau, miệng méo
LOAI = {
    'gao': dict(vai=(31, 6), hong=(12, 44), cao=74, tay=31, chan=32, day=4.6, non=(0, 0, 1.0), tran=(-27, 31), mat=(0, 14, 1.0), co=44),
    'nep': dict(vai=(38, 6), hong=(14, 40), cao=72, tay=31, chan=33, day=4.6, non=(0, 3, 1.0), tran=(-30, 32), mat=(2, 13.5, .95), co=43),
    'giot': dict(vai=(37, 16), hong=(13, 50), cao=80, tay=31, chan=32, day=4.6, non=(0, 6, .86), tran=(-14, 27), mat=(12, 14, 1.0), co=54),
    'caphe': dict(vai=(34, 6), hong=(12, 42), cao=74, tay=31, chan=32, day=4.6, non=(0, 0, 1.0), tran=(-27, 30), mat=(-4, 14, 1.0), co=33),
    'trau': dict(vai=(47, -20), hong=(26, 44), cao=88, tay=45, chan=46, day=19, non=(0, -76, .92), tran=(-116, 36), mat=(-88, 21.5, 1.45), co=-32),
}


# ------------------------------------------------------------------ nhịp
def dap(b, mu=1.6):
    """1 đúng phách, 0 giữa hai phách (nhún xuống theo trống)."""
    return (0.5 + 0.5 * math.cos(2 * math.pi * b)) ** mu
def ben(b, tre=0.0, nhanh=0.42):
    """-1/+1 đổi bên mỗi phách, CHẠM đích đúng phách (chuyển trong `nhanh` phách cuối), có vọt quá nhẹ."""
    b -= tre; n = math.floor(b); f = b - n; d = -1 if n % 2 == 0 else 1
    q = ease((f - (1 - nhanh)) / nhanh); vot = 0.16 * math.exp(-f * 5) * math.cos(f * 14)
    return d * (1 - 2 * q) + d * vot


def P(**k):
    d = dict(dx=0.0, h=0.0, dy=0.0, rot=0.0, sq=1.0, sk=0.0, chan=((-17, 0), (17, 0)), tay=((-50, 22), (50, 22)), quay=0.0, ndy=0.0, nrot=0.0); d.update(k); return d
def theo_da(ham, t, manh=1.0):
    """Chuyển động theo sau cho nón và khăn, tính bằng lò xo từ chính đường đi của nhân vật (không phải hẹn giờ tay).
    ham(t) → (x, y, p): vị trí chân và tư thế ở giây t. Trả về tư thế p đã thêm độ trễ của nón (nrot, ndy) và đuôi khăn (khan):
        p = DN.theo_da(lambda q: (x_(q), y_(q), tu_the(q)), T)"""
    from nang_cap import lo_xo
    x, y, p = ham(t); p = dict(p); nho = {}
    def g(q):
        k = round(q * 6000)
        if k not in nho: a, b, z = ham(q); nho[k] = (a + 95 * z['rot'] + z['dx'] * 1.6, b - z['h'] * 1.8 + z['dy'] * 1.6)
        return nho[k]
    hx = lo_xo(lambda q: g(q)[0], t, 2.6, .20); hy = lo_xo(lambda q: g(q)[1], t, 3.0, .24); K = lambda v, m: m * math.tanh(v / m)
    p['nrot'] = p['nrot'] + K(hx * .0034 * manh, .30); p['ndy'] = p['ndy'] + K(min(0, hy) * .16 * manh, 26); p['khan'] = p.get('khan', 0) + K((-hy * .010 - hx * .006) * manh, .9); return p
def song(p, t, hat=0, manh=1.0, giat=None):
    """Giữ dáng mà vẫn SỐNG (Xưởng 24/12): thở, đảo trọng tâm, nón trễ theo, tay nhích, nghiêng đầu mỗi khoảng 1,3 giây. Dùng cho mọi đoạn đứng trên 0,6 giây, nhất là
    cận mặt: p = D.song(p, T, hat=0). hat khác nhau cho từng bạn để không thở đều như nhau. Chuyển động nhỏ, không thay cho động tác.
    giat: số giây kể từ lúc ĐỔI NÉT MẶT (T - t_doi): cả thân rướn lên, tay và nón giật theo rồi lắng. Một nét mặt đừng giữ quá 1,3 giây."""
    p = dict(p); w = 2 * math.pi; a = hat * 1.7; th = math.sin(w * .55 * t + a); n = (t + hat * .43) / 1.3; i = math.floor(n); u = ease(min(1, (n - i) / .22)); g = lambda j: math.sin((j + hat * 7) * 12.9898) * 1.0
    ngh = g(i - 1) + (g(i) - g(i - 1)) * u; p['sq'] = p['sq'] * (1 + .017 * th * manh); p['rot'] += .034 * ngh * manh; p['dx'] += 2.4 * ngh * manh; p['nrot'] += (-.030 * (g(i) - g(i - 1)) * math.sin(math.pi * min(1, (n - i) / .5)) + .010 * math.sin(w * .55 * (t - .11) + a)) * manh; p['ndy'] += -1.6 * math.sin(w * .55 * (t - .11) + a) * manh
    h = lambda q: g(i - 1 + q * 3) + (g(i + q * 3) - g(i - 1 + q * 3)) * ease(min(1, max(0, (n - i - .10 - .12 * q) / .3)))                   # hai tay đổi chỗ lệch nhau, trễ hơn đầu
    p['tay'] = tuple((x + (1.6 * math.sin(w * .55 * t + a + q) + 2.6 * h(q)) * manh, y + (2.3 * math.sin(w * .55 * (t - .08) + a + q * .6) + 5.5 * h(q)) * manh) for q, (x, y) in enumerate(p['tay']))
    if giat is not None and 0 <= giat < 1.2:
        k = math.exp(-giat * 5.5) * math.cos(giat * 15) * min(1, giat / .05); p['sq'] *= 1 + .13 * k * manh; p['dy'] -= 7 * k * manh; p['ndy'] -= 13 * math.exp(-giat * 4.5) * math.sin(min(math.pi, giat * 11)) * manh; p['tay'] = tuple((x * (1 + .10 * k), y - 13 * k * manh) for x, y in p['tay'])
    return p
def _xo(x, hz=4.2, tat_=7.0): return math.exp(-tat_ * x) * math.cos(2 * math.pi * hz * x) if x >= 0 else 0.0
def cu(p, t, t0, da=.24, manh=1.0, huong=(0.0, 1.0)):
    """CÚ DỨT KHOÁT (Lớp 25/12): lấy đà ngược hướng → 2 khung vươn dài theo hướng → CHẠM đúng t0 → bẹp quá mức → nảy lò xo rồi lắng. Bọc quanh tư thế sẵn có:
        p = D.cu(p, T, 48.0)                       # dậm xuống;  huong=(1, 0): vung sang phải, (0, -1): bật lên
    da: thời gian lấy đà (0,2–0,35 giây; ngắn quá thì người xem không kịp biết sắp có gì). manh: 0,6 nhẹ … 1,6 cú lớn nhất phim. Kèm CQ.khung_hinh để khựng đúng khung chạm."""
    x = t - t0 + 1e-6; F = 1 / 30                                                # 1e-6: mốc rơi đúng khung thì khung đó là khung chạm, không lệch vì số lẻ
    if x < -da - .02 or x > 1.1: return p
    p = dict(p); hx, hy = huong
    if x < -2.5 * F:                                                              # lấy đà: co lại, ngả ngược hướng, nón tụt
        k = ease(min(1, (x + da) / max(F, (da - 2.5 * F) * .75))) * manh; p['sq'] *= 1 - .20 * k * (1 if hy <= 0 else -.55); p['rot'] -= .20 * hx * k; p['dx'] -= 13 * hx * k; p['dy'] += (10 if hy <= 0 else -13) * abs(hy) * k; p['nrot'] += .16 * hx * k; p['ndy'] += (5 if hy <= 0 else -8) * abs(hy) * k; tx, ty = 8 * hx * k, 10 * hy * k; p['tay'] = tuple((a - tx, b - ty) for a, b in p['tay']); return p
    if x < 0: p['sq'] *= 1 + .22 * manh * (1 - .35 * abs(hx)); p['rot'] += .22 * hx * manh; p['dx'] += 9 * hx * manh; p['nrot'] -= .26 * hx * manh; p['ndy'] -= 12 * manh * (hy > 0); return p      # vươn dài 2 khung
    e = _xo(x) * manh; p['sq'] *= max(.45, 1 - .30 * e * (1 if hy >= 0 else -.7)); p['dy'] += 12 * max(0, e) * (hy > 0); p['rot'] += .15 * hx * e; p['dx'] += 10 * hx * e; b = _xo(x - .05, 3.4, 6.0) * manh; p['ndy'] += (13 * b if hy > 0 else -8 * b) - 24 * math.exp(-5 * x) * math.sin(min(math.pi, x * 9)) * manh * (hy > 0); p['nrot'] -= .20 * hx * b
    p['tay'] = tuple((a * (1 + .10 * e), c_ + 9 * e * hy) for a, c_ in p['tay']); return p
def giat_minh(p, t, t0, manh=1.0):
    """GIẬT MÌNH kiểu hoạt hình: thụt xuống 3 khung (nhắm tịt) → bắn thẳng lên, tay xoè, nón bay khỏi đầu → lơ lửng run run → rớt xuống. Mặt đi kèm: mat_giat(t, t0, trước, sau)."""
    x = t - t0 + 1e-6
    if x < 0 or x > 1.3: return p
    p = dict(p); q = dict(p)
    if x < .10: k = ease(x / .07); p['sq'] *= 1 - .30 * k * manh; p['dy'] += 8 * k; p['ndy'] += 9 * k; p['tay'] = tuple((a * (1 - .35 * k), b + 6 * k) for a, b in p['tay']); return p
    y = x - .10; k = min(1, y / .06); lo = 1 - ease((y - .55) / .35); h = 46 * manh * math.sin(math.pi * min(1, y / .62)) ** .7 if y < .62 else 0; run = math.sin(t * 95) * (y < .6)
    p['sq'] *= 1 + (.24 * k * lo + .10 * _xo(y, 5, 8)) * manh; p['h'] += h; p['rot'] += .018 * run; p['ndy'] -= 34 * manh * math.sin(math.pi * min(1, y / .58)) ** .8 if y < .58 else -9 * abs(_xo(y - .58, 5, 9)); g = k * lo
    p['tay'] = tuple((lerp(a, sd * 56, g), lerp(b, -34 + 3 * run * sd, g)) for sd, (a, b) in zip((-1, 1), q['tay'])); p['chan'] = tuple((lerp(a, sd * 25, g), lerp(b, 7, g)) for sd, (a, b) in zip((-1, 1), q['chan'])); return p
def mat_giat(t, t0, truoc='vui', sau='hoang'): x = t - t0 + 1e-6; return truoc if x < 0 else 'nham' if x < .10 else sau
def no_va(c, x, y, r, t, mau=('#ffffff', '#ffe14d', '#ff8a2a'), n=13, seed=2, dai=.20):
    """Ngôi sao va chạm kiểu truyện tranh, nở hết cỡ ngay khung đầu rồi co lại trong `dai` giây. Vẽ TRƯỚC nhân vật (ló ra sau lưng) để không che mặt."""
    if not -1e-6 <= t < dai: return
    import random
    c.save(); k = 1 - ease(max(0., t) / dai) ** 2; rd = random.Random(seed + int(t * 30)); G = [(i * math.pi / n + rd.uniform(-.06, .06), rd.uniform(.86, 1.16)) for i in range(2 * n)]
    for q, m in zip((1.0, .80, .52), (mau[2], mau[1], mau[0])):
        for i, (g, z) in enumerate(G): R = r * k * q * (z if i % 2 == 0 else .56 * z); (c.line_to if i else c.move_to)(x + R * math.cos(g), y + R * .92 * math.sin(g))
        c.close_path(); c.set_source_rgba(*rgb(m)); c.fill_preserve() if q == 1.0 else c.fill()
        if q == 1.0: c.set_source_rgba(*INK); c.set_line_width(9); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.restore()
def tron(p, q, k):
    """Hoà hai tư thế (k: 0 → p, 1 → q)."""
    f = lambda a, b: tuple(f(x, y) for x, y in zip(a, b)) if isinstance(a, tuple) else lerp(a, b, k)
    o = {n: f(p[n], q[n]) if n in q and n != 'bt' else p[n] for n in p}; o.pop('bt', None); bt = (p if k < .5 else q).get('bt')      # dáng bàn tay thì đổi hẳn ở giữa chừng
    return o if bt is None else dict(o, bt=bt)


# ------------------------------------------------------------------ động tác (b: phách)
def nhun(b, manh=1.0, lech=0.0):
    L = ben(b + lech); d = dap(b); L2 = ben(b + lech, .14)
    return P(dx=9 * L * manh, dy=11 * d * manh, sq=1 - .11 * d * manh + .05 * dap(b + .5), rot=.075 * L * manh, chan=((-18, -9 * max(0, L) * (1 - d) * manh), (18, -9 * max(0, -L) * (1 - d) * manh)),
             tay=((-50 - 4 * L2, 14 - 17 * L2 * manh), (50 - 4 * L2, 14 + 17 * L2 * manh)), nrot=-.06 * L2 * manh, ndy=-3 * (1 - d))
def lac(b, manh=1.0):
    """LẮC: hông đưa hẳn sang một bên đúng phách, hai tay giơ cao vẫy cùng hướng."""
    L = ben(b); L2 = ben(b, .16); d = dap(b)
    return P(dx=17 * L * manh, dy=9 * d, sq=1 - .10 * d + .06 * dap(b + .5), rot=.16 * L * manh, sk=-.10 * L, chan=((-22, -13 * max(0, L) * (1 - .5 * d)), (22, -13 * max(0, -L) * (1 - .5 * d))),
             tay=((-39 + 21 * L2, -42 - 5 * d), (39 + 21 * L2, -42 - 5 * d)), nrot=-.16 * L2 * manh, ndy=-4 * (1 - d))
def dam(b, b0, cao=1.0, len_=1.0, chan=-1):
    """DẬM: từ b0 - len_ nhấc chân (chan -1 trái màn hình), DẬM xuống đúng b0, thân bẹp rồi bật lại."""
    x = b - b0
    if x < 0:
        q = ease(min(1, (x + len_) / (len_ * .62))); r = ease((x + .13) / .13) if x > -.13 else 0; q *= 1 - r
        ch = ((-22, 0), (22, 0)); xa = 24 * q * max(0, cao - 1); ch = ((-30 - xa, -36 * q * cao), (18, 0)) if chan < 0 else ((-18, 0), (30 + xa, -36 * q * cao))
        return P(rot=.13 * q * -chan, dx=10 * q * -chan, dy=-5 * q, sq=1 + .05 * q, chan=ch, tay=((-49, -14 * q + 14), (49, -14 * q + 14)), ndy=-5 * q)
    e = math.exp(-x * 5.5); w = math.cos(x * 9)
    return P(dy=16 * e, sq=1 - .24 * e * w, chan=((-28, 0), (24, 0)), tay=((-53, 30 - 26 * (1 - e)), (53, 30 - 26 * (1 - e))), ndy=9 * e, nrot=.05 * e * w)
DANG = {'sao': (((-34, 6), (34, 6)), ((-54, -34), (54, -34))), 'dap': (((-30, -14), (20, 8)), ((-50, -40), (56, 0))), 'co': (((-22, -20), (22, -20)), ((-46, -44), (46, -44))),
        'sieu': (((-26, 8), (12, -12)), ((-36, 26), (46, -52)))}
def bay(b, b0, dai=2.0, cao=150, dang='sao', xoay_=0.0, t=0.0):
    """BAY: rời sàn ngay sau b0, đỉnh giữa chừng, đáp đúng b0 + dai."""
    u = (b - b0) / dai
    if u <= 0: return dam(b, b0) if u == 0 else P(dy=10 * ease(1 + (b - b0)), sq=1 - .10 * ease(1 + (b - b0)))
    if u >= 1:
        e = math.exp(-(b - b0 - dai) * 5.5); return P(dy=16 * e, sq=1 - .25 * e * math.cos((b - b0 - dai) * 9), chan=((-24, 0), (24, 0)), tay=((-54, 12 * e), (54, 12 * e)), ndy=-16 * e)
    h = cao * 4 * u * (1 - u); (c1, c2), (t1, t2) = DANG[dang]; k = ease(u / .16) * (1 - ease((u - .82) / .18)); v = 1 - 2 * u; w = 3.2 * math.sin(t * 21)
    f = lambda a, z: tuple(lerp(p, q, k) for p, q in zip(a, z))
    return P(h=h, rot=xoay_ * 2 * math.pi * ease(u) + .10 * math.sin(math.pi * u * 2) * (xoay_ == 0), sq=1 + .17 * abs(v) * k, chan=(f((-18, 0), (c1[0] + w, c1[1])), f((18, 0), (c2[0] - w, c2[1]))),
             tay=(f((-50, 20), (t1[0], t1[1] + w)), f((50, 20), (t2[0], t2[1] - w))), ndy=-22 * k * max(0, -v) - 4 * k)
def xoay(b, vong=.5):
    """Xoay người: `vong` vòng mỗi phách, hai tay dang."""
    L = ben(b); d = dap(b); return P(quay=2 * math.pi * vong * b, dy=6 * d, sq=1.06 - .10 * d, rot=.05 * L, chan=((-10, -5 * (1 - d)), (10, 0)), tay=((-58, -16 + 7 * L), (58, -16 - 7 * L)), ndy=-3)
def deo(b):
    """DẺO: phách lẻ kéo dài thòng, phách chẵn bẹp dí; thân ưỡn như sợi nếp."""
    n = math.floor(b); f = b - n; q = ease(min(1, f / .30)); w = math.exp(-f * 3.2) * math.cos(f * 13); a = 1.52 if n % 2 == 0 else .70; tr = .70 if n % 2 == 0 else 1.52
    sq = lerp(tr, a, q) * (1 + .10 * w); L = (-1 if (n // 2) % 2 == 0 else 1) * (1 if n % 2 == 0 else .3); L = L * q
    up = (sq - .7) / .82
    return P(sq=sq, dy=-(sq - 1) * 46, sk=-.34 * L * up, rot=.10 * L * up, dx=8 * L, chan=((-22, 0), (22, 0)), tay=((lerp(-62, -26, up), lerp(12, -52, up)), (lerp(62, 26, up), lerp(12, -52, up))))
def vo_tay(b):
    """Nhún và vỗ tay đúng phách."""
    p = nhun(b, .7); m = 1 - dap(b, .8); p['tay'] = ((-7 - 30 * m, -22 - 8 * m), (7 + 30 * m, -22 - 8 * m)); return p
def rut_re(b):
    """Đứng rụt rè: chụm chân, hai tay xoắn trước bụng, đưa mắt."""
    L = math.sin(b * 1.1); return P(dx=3 * L, dy=5 + 1.5 * math.sin(b * 2.2), sq=.965 + .012 * math.sin(b * 2.2), rot=.03 * L, chan=((-13, 0), (13, 0)), tay=((-22, 26 + 2 * L), (22, 26 - 2 * L)))
def tao_dang(k, b=0.0, kieu=0):
    """Tạo dáng kết (k: 0..1 bật vào)."""
    w = 1.6 * math.sin(b * 3.1); T = [((-50, -48), (55, -30)), ((-56, 0), (40, -56)), ((-40, -56), (56, 4)), ((-55, -40), (55, -40))][kieu % 4]; R = (.10, -.12, .12, 0)[kieu % 4]
    return tron(P(), P(dy=5 + w * .5, sq=.98 + .01 * w, rot=R, dx=0, chan=((-27, 0), (25, 0)), tay=T, nrot=-R * .6), k)


# ------------------------------------------------------------------ phụ kiện (vẽ quanh gốc 0,0; đơn vị thân cao 100)
def ve_non(c, rot=0.0, dy=0.0): non_la(c, rot, dy)
def ve_khan(c, w=33, t=0.0, lech=0.0):
    """Khăn rằn: dải ca rô ôm trán rộng 2w, nút + đuôi bên phải. lech: đuôi khăn văng thêm (radian) theo đà – xem theo_da."""
    c.save(); c.move_to(-w, -7); c.curve_to(-w * .5, -12, w * .5, -12, w, -7); c.line_to(w + 1, 9); c.curve_to(w * .5, 5, -w * .5, 5, -w - 1, 9); c.close_path()
    c.set_source_rgba(.97, .96, .93, 1); c.fill_preserve(); c.save(); c.clip()
    n = int(w / 5.4) + 2
    for i in range(-n, n):
        for j in range(4):
            if (i + j) % 2 == 0: c.rectangle(i * 5.4, -12 + j * 5.7, 5.4, 5.7); c.set_source_rgba(.15, .14, .15, 1); c.fill()
    c.restore(); c.move_to(-w, -7); c.curve_to(-w * .5, -12, w * .5, -12, w, -7); c.line_to(w + 1, 9); c.curve_to(w * .5, 5, -w * .5, 5, -w - 1, 9); c.close_path(); c.set_source_rgba(*INK); c.set_line_width(1.8); c.stroke()
    bay_ = .22 * math.sin(t * 9) * (.45 if HINH['bat'] else 1) + lech
    for dy, a in ((6, .55 + bay_), (-1, .1 + bay_ * .6)):
        c.save(); c.translate(w, 0); c.rotate(a); c.move_to(0, -5); c.curve_to(12, -7, 20, -3, 29, -6); c.line_to(29, 5); c.curve_to(20, 8, 12, 4, 0, 5); c.close_path(); c.set_source_rgba(.15, .14, .15, 1); c.fill()
        for q in range(3): c.rectangle(5 + q * 8, -5, 3, 10); c.set_source_rgba(.97, .96, .93, 1); c.fill()
        c.restore()
    _el(c, w, 0, 7, 7); c.set_source_rgba(.15, .14, .15, 1); c.fill(); c.restore()
def ve_kinh(c, ex=14, mau=('#ff3d9a', '#5b2bd9')):
    """Kính râm DJ: hai tròng to, bóng loáng."""
    c.move_to(-ex, -5); c.line_to(ex, -5); c.set_source_rgba(.1, .09, .13, 1); c.set_line_width(3.4); c.stroke()
    for sd in (-1, 1):
        rrect(c, sd * ex - 12, -10, 24, 19, 8); g = cairo.LinearGradient(0, -10, 0, 10); g.add_color_stop_rgba(0, .07, .06, .12, 1); g.add_color_stop_rgba(.55, *rgb(mau[1])); g.add_color_stop_rgba(1, *rgb(mau[0]))
        c.set_source(g); c.fill_preserve(); c.set_source_rgba(.09, .08, .12, 1); c.set_line_width(3); c.stroke()
        c.move_to(sd * ex - 7, -5); c.line_to(sd * ex + 1, -5); c.set_source_rgba(1, 1, 1, .85); c.set_line_width(2.4); c.stroke()
def ve_chuong(c, w=20, lac_=0.0):
    """Chuông tre + dây đỏ đeo cổ, rộng 2w."""
    c.move_to(-w, -10); c.curve_to(-w * .6, 6, w * .6, 6, w, -10); c.set_source_rgba(*rgb('#b23a28')); c.set_line_width(4.2); c.stroke()
    c.save(); c.translate(0, 2); c.rotate(lac_); rrect(c, -8.5, 0, 17, 22, 4); g = cairo.LinearGradient(-8, 0, 8, 0); g.add_color_stop_rgba(0, *rgb('#f3d58a')); g.add_color_stop_rgba(1, *rgb('#c8923f'))
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(.25, .18, .12, 1); c.set_line_width(2); c.stroke(); c.rectangle(-8, 13, 16, 2); c.set_source_rgba(.45, .28, .1, .7); c.fill(); _el(c, 0, 24, 3.4, 3.4); c.set_source_rgba(.4, .22, .1, 1); c.fill(); c.restore()
def ve_pk_roi(c, ten, x, y, k, rot, t=0.0):
    """Phụ kiện bay tự do: tâm (x, y), tỉ lệ k (px / đơn vị)."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k)
    if ten == 'non': c.translate(0, 65); ve_non(c)
    elif ten == 'khan': ve_khan(c, 33, t)
    elif ten == 'kinh': ve_kinh(c)
    else: ve_chuong(c, 20, .4 * math.sin(t * 20))
    c.restore()


# ------------------------------------------------------------------ thân từng loại (gốc = tâm thân)
def _to(c, stops, x=-12, y=-18, r=62):
    g = cairo.RadialGradient(x, y, 3, 0, 0, r)
    for k, m in stops: g.add_color_stop_rgba(k, *(rgb(m) if isinstance(m, str) else m))
    c.set_source(g)
def _bong_than(c, a=.24):
    g = cairo.LinearGradient(-36, 0, 38, 0); g.add_color_stop_rgba(.35, .35, .15, .45, 0); g.add_color_stop_rgba(1, .35, .15, .45, a); c.set_source(g); c.paint()
def _than_giot(c):
    c.move_to(0, -62); c.curve_to(14, -38, 41, -14, 41, 14); c.arc(0, 14, 41, 0, math.pi); c.curve_to(-41, -14, -14, -38, 0, -62); c.close_path()


def _than(c, loai, t):
    if loai == 'gao':
        _than_gao(c); _to(c, ((0, '#ffffff'), (.55, '#fefbf5'), (.85, '#f5ebd9'), (1, '#e6d6bf'))); c.fill_preserve(); c.save(); c.clip(); _bong_than(c, .2); _el(c, -17, -20, 5.5, 11); c.set_source_rgba(1, 1, 1, .8); c.fill(); khoi(c, 36, 51); c.restore()
        _than_gao(c)
    elif loai == 'nep':
        _el(c, 0, 0, 41, 46); _to(c, ((0, '#fffdf7'), (.6, '#faf2e0'), (1, '#dbccb0')), -14, -16, 60); c.fill_preserve(); c.save(); c.clip(); _bong_than(c, .2); _el(c, -20, -6, 5, 9); c.set_source_rgba(1, 1, 1, .7); c.fill(); khoi(c, 41, 46, non=False); c.restore(); _el(c, 0, 0, 41, 46)
    elif loai == 'giot':
        c.move_to(0, -58); c.curve_to(2, -74, 20, -80, 22, -68); c.curve_to(23, -60, 12, -60, 13, -66); c.set_source_rgba(*INK); c.set_line_width(8.5); c.stroke_preserve(); c.set_source_rgba(*rgb('#bfe6fb')); c.set_line_width(4.5); c.stroke()
        _than_giot(c); _to(c, ((0, '#ffffff'), (.3, '#cdeeff'), (1, '#4aa6e4')), -12, -4, 62); c.fill_preserve(); c.save(); c.clip(); _bong_than(c, .2); _el(c, -22, -4, 5.5, 12); c.set_source_rgba(1, 1, 1, .9); c.fill(); _el(c, -16, -23, 3, 3.5); c.fill()
        c.move_to(-28, 32); c.curve_to(-20, 46, 0, 52, 14, 48); c.set_source_rgba(1, 1, 1, .5); c.set_line_width(3); c.stroke(); khoi(c, 41, 58, .8, False); c.restore(); _than_giot(c)
    elif loai == 'caphe':
        c.move_to(0, -44); c.curve_to(-2, -54, 2, -58, 0, -62); c.set_source_rgba(*rgb('#3f7a2a')); c.set_line_width(3.5); c.stroke(); lx = 3 * math.sin(t * 5)
        for sd in (1, -1):
            c.move_to(0, -60); c.curve_to(sd * 10, -78 + lx, sd * 32, -76, sd * 35, -66 + lx); c.curve_to(sd * 24, -57, sd * 10, -55, 0, -60); c.set_source_rgba(*rgb('#6fc24a')); c.fill_preserve(); c.set_source_rgba(*rgb('#2f5a1e')); c.set_line_width(2); c.stroke()
        _el(c, 0, 0, 37, 47); _to(c, ((0, '#d99a63'), (.5, '#a4622f'), (1, '#6a3817')), -12, -16, 62); c.fill_preserve(); c.save(); c.clip(); _bong_than(c, .3); _el(c, -18, -20, 5, 10); c.set_source_rgba(1, 1, 1, .55); c.fill()
        c.move_to(25, -42); c.curve_to(34, -18, 21, 16, 29, 40); c.set_source_rgba(.22, .11, .05, .6); c.set_line_width(3.5); c.stroke(); khoi(c, 37, 47, .7, False); c.restore(); _el(c, 0, 0, 37, 47)
    elif loai == 'trau':
        a = .5 * math.sin(t * 6); c.move_to(48, 28); c.curve_to(78, 34, 74 + 10 * a, 0, 86 + 10 * a, -8); c.set_source_rgba(*rgb('#4a5058')); c.set_line_width(6); c.stroke(); _el(c, 87 + 10 * a, -13, 6, 11); c.set_source_rgba(*rgb('#33363b')); c.fill()
        _el(c, 0, 4, 62, 56); _to(c, ((0, '#8b94a1'), (.55, '#6c7480'), (1, '#474d57')), -20, -26, 82); c.fill_preserve(); c.save(); c.clip(); _bong_than(c, .3); _el(c, 0, 22, 39, 40); c.set_source_rgba(*rgb('#a9b0ba', .9)); c.fill()
        c.move_to(-4, 34); c.line_to(4, 34); c.set_source_rgba(*rgb('#5a616c')); c.set_line_width(2.5); c.stroke(); khoi(c, 62, 58, .7, False); c.restore(); _el(c, 0, 4, 62, 56)


def _dau_trau(c, bc, look, chop, t, nghieng, mat=True):
    v = (.25, .22, .22); c.save(); c.translate(0, -88); c.rotate(nghieng)
    for sd in (-1, 1):
        c.save(); c.translate(sd * 18, -34); c.move_to(0, 0); c.curve_to(sd * 30, -6, sd * 52, -26, sd * 44, -58); c.curve_to(sd * 40, -36, sd * 22, -18, sd * 2, -14); c.close_path(); c.set_source_rgba(*rgb('#f6ead0')); c.fill_preserve(); c.set_source_rgba(*v, 1); c.set_line_width(3); c.stroke(); c.restore()
        ta = sd * (.12 + .10 * math.sin(t * 7)); c.save(); c.translate(sd * 38, -18); c.rotate(ta); _el(c, sd * 9, 0, 18, 9.5); c.set_source_rgba(*rgb('#646b76')); c.fill_preserve(); c.set_source_rgba(*v, 1); c.set_line_width(2.5); c.stroke(); _el(c, sd * 9, 0, 9.5, 4.4); c.set_source_rgba(*rgb('#e2a3a3')); c.fill(); c.restore()
    _el(c, 0, 0, 45, 46); _to(c, ((0, '#8d96a3'), (.6, '#6f7783'), (1, '#525963')), -14, -18, 62); c.fill_preserve(); c.set_source_rgba(*v, 1); c.set_line_width(3.2); c.stroke()
    _el(c, 0, 33, 35, 22); c.set_source_rgba(*rgb('#cdb8b2')); c.fill_preserve(); c.set_source_rgba(*v, 1); c.set_line_width(2.8); c.stroke()
    for sd in (-1, 1): _el(c, sd * 13, 23, 4.2, 5); c.set_source_rgba(.3, .2, .2, 1); c.fill()
    if not mat: c.restore(); return
    c.save(); c.translate(0, -4); c.scale(1.45, 1.45); mat2(c, bc, look, chop, ex=15, ey=-4, my=28.5, t=t, quay=.45); c.restore()
    c.new_sub_path(); c.arc(0, 19, 7, .25, math.pi - .25); c.set_source_rgba(*rgb('#b23a28')); c.set_line_width(3.2); c.stroke(); c.restore()


# ------------------------------------------------------------------ vẽ nhân vật theo tư thế
def _bd(p, cao):
    """Ma trận thân → toạ độ quanh điểm sàn (đơn vị)."""
    cr, sr = math.cos(p['rot']), math.sin(p['rot']); sx, sy = 1 / math.sqrt(p['sq']), p['sq']; ox, oy = p['dx'], -p['h'] - cao + p['dy'] + (1 - p['sq']) * 40
    def f(x, y):
        x = (x + p['sk'] * y) * sx; y *= sy; return ox + x * cr - y * sr, oy + x * sr + y * cr
    return f, (ox, oy, cr, sr, sx, sy)
def diem(loai, x, y, s, p, q):
    """Toạ độ cảnh của điểm q (đơn vị thân) trên nhân vật – để gắn chữ, phụ kiện bay, máy quay."""
    f, _ = _bd(p, LOAI[loai]['cao']); a, b = f(*q); return x + a * s / 100, y + b * s / 100
def cho_pk(loai, ten):
    """Điểm gắn phụ kiện (đơn vị thân) và tỉ lệ."""
    L = LOAI[loai]
    if ten == 'non': return (0, L['non'][1] - 65 * L['non'][2]), L['non'][2]
    if ten == 'khan': return (0, L['tran'][0]), L['tran'][1] / 33
    if ten == 'kinh': return (0, L['mat'][0]), L['mat'][2]
    if ten == 'kinh_tran': return (0, L['tran'][0] - 2), L['mat'][2]
    return (0, L['co'] - 6), (1.9 if loai == 'trau' else 1.0)


def _chi_gap(c, a, b, dai, sd, day, mau, mong=False, tay=True, kieu=None):
    d = math.hypot(b[0] - a[0], b[1] - a[1]); gap = math.sqrt(max(0, dai * dai - d * d)) * .72
    if not mong: _chi(c, a[0], a[1], b[0], b[1], sd * gap, day, tay=tay, mau=mau, kieu=kieu); return
    nx, ny = -(b[1] - a[1]) / (d or 1), (b[0] - a[0]) / (d or 1); mx, my = (a[0] + b[0]) / 2 + nx * sd * gap, (a[1] + b[1]) / 2 + ny * sd * gap
    for w, m in ((day + 5, (.25, .22, .22)), (day, mau)):
        c.move_to(*a); c.curve_to(mx, my, mx, my, *b); c.set_source_rgba(*m); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()


def ve(c, loai, x, y, s, p, bc='vui', look=(0.0, 0.0), chop=0.0, pk=(), t=0.0, nghieng=0.0, mat=True, mo=1.0):
    L = LOAI[loai]; f, (ox, oy, cr, sr, sx, sy) = _bd(p, L['cao']); k = s / 100
    c.save(); c.translate(x, y); c.scale(k, k); trau_ = loai == 'trau'; mau = INK if not trau_ else rgb('#5d646f')[:3]
    # chân (điểm đặt trên sàn, nhấc theo h)
    for i, sd in enumerate((-1, 1)):
        hx, hy = f(sd * L['hong'][0], L['hong'][1]); fx, fy = p['chan'][i][0] + p['dx'] * (p['h'] > 1), p['chan'][i][1] - p['h'] + (2 if not trau_ else -7)
        if trau_:
            fx = fx * 1.5; _chi_gap(c, (hx, hy), (fx, fy), L['chan'], -sd, 27, mau, True); rrect(c, fx - 19, fy - 6, 38, 17, 6); c.set_source_rgba(*rgb('#31343a')); c.fill_preserve(); c.set_source_rgba(.16, .14, .15, 1); c.set_line_width(2.5); c.stroke(); c.move_to(fx, fy + 1); c.line_to(fx, fy + 11); c.stroke()
        else:
            _chi_gap(c, (hx, hy), (fx, fy - 3), L['chan'], -sd, L['day'], mau, tay='tron')
            if HINH['tay']:                                            # bàn chân có khối, cùng chất với bàn tay
                for w, m in ((1.0, TAY_VIEN), (.76, TAY_MAU)): _el(c, fx + sd * 3.9, fy - 1.8, 8.9 * w, 5.3 * w); c.set_source_rgba(*m, 1); c.fill()
                _el(c, fx + sd * 6.2, fy - 3.8, 2.9, 1.3); c.set_source_rgba(1, .86, .66, .28); c.fill()
            else: _el(c, fx + sd * 3.5, fy - 1.5, 8.4, 5); c.set_source_rgba(*INK); c.fill()
    # tay
    qa = p['quay']; cq = math.cos(qa)
    for i, sd in enumerate((-1, 1)):
        vx, vy = f(sd * L['vai'][0] * (cq if qa else 1), L['vai'][1]); tx, ty = p['tay'][i]; tx *= (cq if qa else 1)
        if trau_: tx, ty = tx * 1.62, ty * 1.4 - 26
        hx, hy = f(tx, ty)
        if trau_: _chi_gap(c, (vx, vy), (hx, hy), L['tay'], sd, 20, mau, True); _el(c, hx, hy, 14.5, 13.5); c.set_source_rgba(*rgb('#31343a')); c.fill_preserve(); c.set_source_rgba(.16, .14, .15, 1); c.set_line_width(2.5); c.stroke()
        else: _chi_gap(c, (vx, vy), (hx, hy), L['tay'], sd, L['day'], mau, kieu=kieu_tay(bc, i, vx, vy, hx, hy, p.get('bt')) if HINH['tay'] else None)
    # thân + mặt + phụ kiện
    c.translate(ox, oy); c.rotate(p['rot']); c.scale(sx, sy); c.transform(cairo.Matrix(1, 0, p['sk'], 1, 0, 0)) if p['sk'] else None
    _than(c, loai, t); c.set_source_rgba(*INK); c.set_line_width(_lw(c, 2.6 if not trau_ else 3.2)); c.stroke()
    if trau_ and 'chuong' in pk: c.save(); c.translate(0, -44); c.scale(1.9, 1.9); ve_chuong(c, 19, .35 * math.sin(t * 15) * (abs(p['rot']) + abs(p['dy']) * .03 > .05)); c.restore()
    if trau_: _dau_trau(c, bc, look, chop, t, nghieng - p['rot'] * .35, mat)
    elif mat and (cq > 0 or not qa):
        c.save()
        if qa: _than_giot(c) if loai == 'giot' else _el(c, 0, 0, 36, 48); c.clip(); c.translate(30 * math.sin(qa), 0); c.scale(max(.2, cq), 1)
        my, ex, ks = L['mat']; c.translate(0, my); c.scale(ks, ks); mat2(c, bc, look, chop, ex=ex / ks, ey=0, my=18, t=t, quay=.5 if loai == 'muoi' else 1.0, tran=((L['non'][1] - 16.5 - my) / ks if 'non' in pk else (L['tran'][0] + 7 - my) / ks if 'khan' in pk else None)); c.restore()
    if trau_: c.translate(0, -88); c.rotate(nghieng - p['rot'] * .35); c.translate(0, 88)
    for ten in ('chuong', 'khan', 'kinh', 'kinh_tran', 'non'):
        if ten not in pk or (ten == 'chuong' and trau_): continue
        (ax, ay), kk = cho_pk(loai, ten); c.save()
        if ten == 'non': c.translate(0, L['non'][1]); c.scale(kk, kk); ve_non(c, p['nrot'], p['ndy'])
        else:
            c.translate(ax, ay); c.scale(kk, kk)
            if ten == 'khan': ve_khan(c, 33, t, p.get('khan', 0.0))
            elif ten in ('kinh', 'kinh_tran'): ve_kinh(c, L['mat'][1] / L['mat'][2] if not trau_ else 15)
            else: ve_chuong(c, 20, .3 * math.sin(t * 13))
        c.restore()
    c.restore()
