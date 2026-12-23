"""Đồ vẽ sẵn cho Tập 12 "Ngôi nhà bánh mì" (kịch bản 23/12). Tự viết bằng cairo, dùng chung màu mực với nang_cap.
    import do_ve_tap12 as V
    V.bot(c, x, y, w, h, 'non', 'lu', k, nuong, t)   # cục bột biến hình: k 0..1 đi từ hình đầu sang hình sau. (x, y) = giữa ĐÁY
                                                     # hình: 'cuc' | 'non' | 'lu' | 'nha'. nuong 0 trắng .. 1 vàng ruộm nứt vỏ
    V.nha(c, x, y, w, h, t, phong=0, lua=1, dun=0, nuong=0, do=0, mai=0)  # nhà lá động: phong 0..1 căng phồng, dun 0..1 bột đùn ra cửa,
                                                     # do 0..1 ba vách đổ ra, mai 0..1 mái bay lên khỏi khung
    V.hu_men(c, x, y, s, nghieng, nhan=True)         # hũ men, nhãn "1 MUỖNG THÔI!"; (x, y) = tâm
    V.san(); V.thau(c, x, y, w); V.vach_nam(c, x, y, w, h, bat); V.vun(c, x, y, w); V.khoi(c, x, y, t)   # sân không nhà xa, thau, vách dưới đất, khói
    V.lu(c, x, y, s, rung=0, nap=0)                  # lu nước, nap: nắp nhấc lên (px); (x, y) = giữa đáy
    V.banh(c, x, y, w, h, con=1.0)                   # ổ bánh mì hình nhà, con: phần còn lại 1 → 0 (ăn từ phải sang)
Mọi hàm không đọc file, mỗi lần gọi khoảng 2–30 mili giây (xem cuối file: python3 do_ve_tap12.py)."""
import math, random
import cairocffi as cairo
from core import rgb, rrect, FONT

INK = (0.27, 0.16, 0.12)
N = 96


def _deu(p):
    """Chia một đường gấp khúc kín thành N điểm cách đều, để hai hình bất kỳ trộn được với nhau."""
    p = p + [p[0]]; d = [0]
    for a, b in zip(p, p[1:]): d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    ra, j = [], 0
    for i in range(N):
        s = d[-1] * i / N
        while d[j + 1] < s: j += 1
        f = (s - d[j]) / max(1e-9, d[j + 1] - d[j]); ra.append((p[j][0] + f * (p[j + 1][0] - p[j][0]), p[j][1] + f * (p[j + 1][1] - p[j][1])))
    return ra


def _elip(cx, cy, rx, ry, a0, a1, n=24): return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


# khung chuẩn: x -0,5..0,5, y 0 (đáy) .. -1 (đỉnh); luôn bắt đầu ở giữa đáy, đi ngược về bên trái
_H = dict(
    cuc=_deu([(0, 0), (-.34, 0)] + _elip(0, -.46, .5, .46, math.radians(140), math.radians(400)) + [(.34, 0)]),
    non=_deu([(0, 0), (-.47, 0), (-.5, -.05), (-.44, -.14), (-.06, -.95), (0, -1), (.06, -.95), (.44, -.14), (.5, -.05), (.47, 0)]),
    lu=_deu([(0, 0), (-.28, 0), (-.42, -.2), (-.5, -.45), (-.44, -.7), (-.3, -.86), (-.36, -.92), (-.35, -1), (.35, -1), (.36, -.92), (.3, -.86), (.44, -.7), (.5, -.45), (.42, -.2), (.28, 0)]),
    nha=_deu([(0, 0), (-.4, 0), (-.41, -.5), (-.5, -.48), (-.49, -.54), (-.04, -.98), (0, -1), (.04, -.98), (.49, -.54), (.5, -.48), (.41, -.5), (.4, 0)]))


def _duong(c, q):
    c.move_to((q[-1][0] + q[0][0]) / 2, (q[-1][1] + q[0][1]) / 2)
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        c.curve_to(a[0], a[1], a[0], a[1], m[0], m[1])
    c.close_path()


def _tron_mau(a, b, k): a, b = rgb(a), rgb(b); return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def bot(c, x, y, w, h, tu='cuc', den=None, k=0.0, nuong=0.0, t=0.0, vien=7, rung=1.0):
    A, B = _H[tu], _H[den or tu]; q = []
    for i, (a, b) in enumerate(zip(A, B)):
        g = rung * .008 * math.sin(i / N * 2 * math.pi * 5 + t * 5); px, py = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        q.append((x + w * px * (1 + g), y + h * py * (1 + g)))
    c.save(); _duong(c, q); g = cairo.RadialGradient(x - w * .16, y - h * .72, w * .05, x, y - h * .4, max(w, h) * .75)
    for s, m0, m1 in ((0, '#fffdf6', '#f2bd6b'), (.5, '#f7ead2', '#c98436'), (1, '#dcc3a0', '#8a4d1f')): g.add_color_stop_rgba(s, *_tron_mau(m0, m1, nuong), 1)
    c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    r = random.Random(5)
    for _ in range(26):                                  # bọt khí, sau khi nướng thành đốm bột áo
        bx, by, br = x + w * r.uniform(-.45, .45), y - h * r.uniform(.04, .95), w * r.uniform(.008, .024)
        c.arc(bx, by, br, 0, 7); c.set_source_rgba(*((1, 1, .95, .55) if nuong > .5 else (.72, .58, .42, .28))); c.fill()
    s_ = den if k > .5 else tu
    if s_ == 'non':                                      # vân lá của nón in lên bột
        for i in range(-6, 7): c.move_to(x, y - h); c.line_to(x + w * i / 13, y); c.set_source_rgba(.6, .42, .26, .42); c.set_line_width(4); c.stroke()
        for i in range(1, 6): e = i / 6; c.move_to(x - w * .47 * e, y - h * (1 - e)); c.curve_to(x - w * .2 * e, y - h * (1 - e) + 14 * e, x + w * .2 * e, y - h * (1 - e) + 14 * e, x + w * .47 * e, y - h * (1 - e)); c.stroke()
    elif s_ == 'lu':                                     # gờ ngang của lu
        for e in (.3, .62, .82): c.move_to(x - w * .5, y - h * e); c.curve_to(x - w * .2, y - h * e + 22, x + w * .2, y - h * e + 22, x + w * .5, y - h * e); c.set_source_rgba(.6, .42, .26, .45); c.set_line_width(6); c.stroke()
    elif s_ == 'nha': _net_nha(c, x, y, w, h, nuong)
    if nuong > .35:                                      # vết nứt vỏ giòn
        for px, py, L in ((-.2, .72, .2), (.02, .84, .16), (.2, .7, .2), (-.02, .62, .22), (-.27, .13, .16), (.27, .13, .16)):
            c.save(); c.translate(x + w * px, y - h * py); c.rotate(-.42); a_ = min(1, (nuong - .35) * 1.8); l, d_ = w * L / 2, w * .021
            for m, e in (((.42, .2, .08), 1.35), ((1, .94, .8), 1)): c.move_to(-l * e ** .3, 0); c.curve_to(-l * .4, -d_ * 1.7 * e, l * .4, -d_ * 1.7 * e, l * e ** .3, 0); c.curve_to(l * .4, d_ * 1.7 * e, -l * .4, d_ * 1.7 * e, -l * e ** .3, 0); c.set_source_rgba(*m, a_); c.fill()
            c.restore()
    c.restore(); _duong(c, q); c.set_source_rgba(*INK, 1); c.set_line_width(vien); c.set_line_join(1); c.stroke(); c.restore()


def _net_nha(c, x, y, w, h, nuong):
    m = _tron_mau('#cdb08a', '#8a4719', nuong)
    c.move_to(x - w * .52, y - h * .5); c.line_to(x + w * .52, y - h * .5); c.set_source_rgba(*m, .9); c.set_line_width(max(5, w * .016)); c.stroke()
    for i in range(1, 4): e = .5 + i * .115; hw = w * .5 * (1 - (e - .5) * 2); c.move_to(x - hw, y - h * e); c.curve_to(x - hw * .4, y - h * e + 16, x + hw * .4, y - h * e + 16, x + hw, y - h * e); c.set_source_rgba(*m, .55); c.set_line_width(5); c.stroke()
    rrect(c, x - w * .1, y - h * .36, w * .2, h * .4, w * .07); c.set_source_rgba(*_tron_mau('#e6d3b2', '#a85a22', nuong), 1); c.fill_preserve(); c.set_source_rgba(*m, 1); c.set_line_width(5); c.stroke()
    for s in (-1, 1): rrect(c, x + s * w * .27 - w * .07, y - h * .37, w * .14, h * .15, w * .03); c.set_source_rgba(*_tron_mau('#e6d3b2', '#a85a22', nuong), 1); c.fill_preserve(); c.set_source_rgba(*m, 1); c.stroke()


def _vach(c, x, y, w, h, tuoi=1.0):
    g = cairo.LinearGradient(0, y - h, 0, y); g.add_color_stop_rgba(0, *rgb('#c79a63')); g.add_color_stop_rgba(1, *rgb('#94693f')); c.rectangle(x, y - h, w, h); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(6); c.stroke()
    for i in range(1, int(w / 26)): c.move_to(x + i * 26, y - h + 3); c.line_to(x + i * 26, y - 3); c.set_source_rgba(.35, .22, .12, .35); c.set_line_width(2.5); c.stroke()


def _mai(c, x, y, w, h):
    """Mái lá dừa nước, (x, y) = giữa mép dưới."""
    r = random.Random(9); c.move_to(x - w * .62, y); c.line_to(x, y - h); c.line_to(x + w * .62, y); c.curve_to(x + w * .3, y + 16, x - w * .3, y + 16, x - w * .62, y); c.close_path()
    g = cairo.LinearGradient(0, y - h, 0, y); g.add_color_stop_rgba(0, *rgb('#d8b56b')); g.add_color_stop_rgba(1, *rgb('#a07c3f')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.set_line_join(1); c.stroke()
    for _ in range(80):
        f = r.uniform(-1, 1); e = r.uniform(.04, .92); px = x + f * w * .56 * (1 - e); py = y - h * e; c.move_to(px, py); c.line_to(px + f * 14, py + r.uniform(20, 42)); c.set_source_rgba(.42, .29, .12, .5); c.set_line_width(3); c.stroke()


def _cuc_dun(c, x, y, r, nuong, t):
    """Một chùm bột trào ra khỏi ô cửa."""
    ds = [(-.75, .15, .55), (.7, .2, .55), (0, -.3, .75), (-.35, .45, .6), (.4, .5, .6), (0, .2, .8)]
    for lop in (0, 1):
        for i, (a, b, k) in enumerate(ds):
            rr = r * k * (1 + .05 * math.sin(t * 6 + i * 1.7)); c.arc(x + a * r, y + b * r, rr + (6 if not lop else 0), 0, 7)
            if not lop: c.set_source_rgba(*INK, 1)
            else:
                g = cairo.RadialGradient(x + a * r - rr * .3, y + b * r - rr * .4, 1, x + a * r, y + b * r, rr); g.add_color_stop_rgba(0, *_tron_mau('#fffdf6', '#f0bd70', nuong), 1); g.add_color_stop_rgba(1, *_tron_mau('#f0dfc2', '#b36f2b', nuong), 1); c.set_source(g)
            c.fill()
    if nuong > .4:
        for i in (-1, 0, 1): c.move_to(x + i * r * .5 - r * .16, y - r * .2 + abs(i) * r * .3); c.line_to(x + i * r * .5 + r * .16, y + r * .08 + abs(i) * r * .3); c.set_source_rgba(1, .93, .72, nuong); c.set_line_width(max(3, r * .07)); c.set_line_cap(1); c.stroke()


def _lo(c, x, y, w, h, t, lua):
    """Lò nướng gạch vòm: thân gạch đỏ, miệng lò có lửa."""
    c.save(); c.translate(x, y); c.move_to(-w / 2, 0); c.line_to(-w / 2, -h * .5); c.curve_to(-w / 2, -h * 1.12, w / 2, -h * 1.12, w / 2, -h * .5); c.line_to(w / 2, 0); c.close_path(); c.set_source_rgba(*rgb('#c4603c')); c.fill_preserve(); c.save(); c.clip()
    for j in range(9):
        yy = -h * j / 8; c.move_to(-w, yy); c.line_to(w, yy)
        for i in range(-3, 4): c.move_to((i + .5 * (j % 2)) * w * .26, yy); c.line_to((i + .5 * (j % 2)) * w * .26, yy - h / 8)
    c.set_source_rgba(1, .85, .7, .6); c.set_line_width(3); c.stroke(); c.restore()
    m = w * .36; c.move_to(-m, -h * .08); c.line_to(-m, -h * .4); c.curve_to(-m, -h * .82, m, -h * .82, m, -h * .4); c.line_to(m, -h * .08); c.close_path(); g = cairo.RadialGradient(0, -h * .2, 2, 0, -h * .25, w * .5); g.add_color_stop_rgba(0, 1, .55 * lua, .12, 1); g.add_color_stop_rgba(1, .2, .06, .04, 1); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(5); c.stroke()
    for i in (-1, 1, 0):
        fh = h * (.5 if i == 0 else .34) * lua * (1 + .2 * math.sin(t * 15 + i * 2)); fx = i * w * .16; q = w * .13; c.move_to(fx - q, -h * .1); c.curve_to(fx - q * 1.2, -h * .1 - fh * .6, fx, -h * .1 - fh * .55, fx + 4 * math.sin(t * 11 + i), -h * .1 - fh); c.curve_to(fx + q * .6, -h * .1 - fh * .5, fx + q * 1.3, -h * .1 - fh * .5, fx + q, -h * .1); c.close_path(); c.set_source_rgba(*rgb('#ffd84d' if i == 0 else '#ff8a24')); c.fill()
    c.restore()


def san():
    """Sân vườn của kênh, BỎ căn nhà lá phía xa (còn nhà đó thì câu 'tối nay NGỦ ĐÂU?!' hết ý nghĩa). Gọi một lần, giữ lại dùng."""
    import boi_canh as BC, dao_cu as DC
    cu, DC.nha_la = DC.nha_la, lambda *a, **k: None
    try: return BC._san_vuon('trua', co_gon=False)
    finally: DC.nha_la = cu


def khoi(c, x, y, t, n=5, r=26, cao=230):
    for i in range(n):
        e = (t * .5 + i / n) % 1; c.arc(x + 26 * math.sin(e * 5 + i), y - cao * e, r * (.5 + e), 0, 7); c.set_source_rgba(1, 1, 1, .6 * (1 - e)); c.fill()


def vun(c, x, y, w, seed=3):
    """Đống vụn bánh nâu, (x, y) = giữa đáy."""
    r = random.Random(seed)
    for i in range(70):
        f = r.uniform(-1, 1); yy = y - w * .3 * (1 - abs(f)) * r.random(); q = w * r.uniform(.018, .05); c.arc(x + f * w / 2, yy, q + 3, 0, 7); c.set_source_rgba(*INK, 1); c.fill(); c.arc(x + f * w / 2, yy, q, 0, 7); c.set_source_rgba(*rgb(r.choice(['#c98436', '#e0a552', '#fff0cc', '#a9672b']))); c.fill()


def thau(c, x, y, w):
    """Vành trước của cái thau nhôm: vẽ SAU cục bột, (x, y) = giữa miệng thau."""
    c.move_to(x - w / 2, y); c.curve_to(x - w * .42, y + w * .3, x - w * .25, y + w * .32, x, y + w * .32); c.curve_to(x + w * .25, y + w * .32, x + w * .42, y + w * .3, x + w / 2, y); c.curve_to(x + w * .25, y + w * .07, x - w * .25, y + w * .07, x - w / 2, y); c.close_path()
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0); g.add_color_stop_rgba(0, *rgb('#e8eef2')); g.add_color_stop_rgba(.5, *rgb('#aebbc6')); g.add_color_stop_rgba(1, *rgb('#75838f')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.set_line_join(1); c.stroke()


def vach_nam(c, x, y, w, h, bat=0.0):
    """Ba tấm vách nằm bẹp dưới đất sau khi đổ (từ giây 17,6), bat 0..1: bật dựng trở lại (giây 29). (x, y) như nha."""
    W = w * .8
    for s in (-1, 1):
        c.save(); c.translate(x + s * W / 2, y); e = 1 - bat; c.move_to(0, 0); c.line_to(s * W * .34 * e, 34 * e - h * .5 * bat); c.line_to(s * W * .42 * e, 70 * e - h * .5 * bat); c.line_to(0, 40); c.close_path(); c.set_source_rgba(*rgb('#a97c4c')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(6); c.set_line_join(1); c.stroke(); c.restore()
    if bat < .5:
        a, b = y + 34, y + 34 + 118 * (1 - bat * 2); c.move_to(x - W * .42, a); c.line_to(x + W * .42, a); c.line_to(x + W * .5, b); c.line_to(x - W * .5, b); c.close_path(); c.set_source_rgba(*rgb('#b98a56')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(6); c.stroke()
        for i in range(-9, 10): c.move_to(x + i * W * .043, a + 3); c.line_to(x + i * W * .052, b - 3); c.set_source_rgba(.35, .22, .12, .4); c.set_line_width(2.5); c.stroke()
        for i0, i1, e0, e1 in ((-.13, .13, 0, .8), (-.4, -.22, .36, .72), (.22, .4, .36, .72)):   # ô cửa cái, hai ô cửa sổ (nhìn thấy đất)
            ya, yb = a + (b - a) * e0, a + (b - a) * e1; ka, kb = .84 + .16 * e0, .84 + .16 * e1; c.move_to(x + i0 * W * ka, ya); c.line_to(x + i1 * W * ka, ya); c.line_to(x + i1 * W * kb, yb); c.line_to(x + i0 * W * kb, yb); c.close_path(); c.set_source_rgba(*rgb('#8f6b42')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(4); c.stroke()


def nha(c, x, y, w, h, t=0.0, phong=0.0, lua=1.0, dun=0.0, nuong=0.0, do=0.0, mai=0.0, trong=True):
    """(x, y) = giữa đáy. Thứ tự lớp: vách đổ, lòng nhà + bếp lửa, vách trước có cửa, bột đùn, mái."""
    th = phong * (.07 + .018 * math.sin(t * 9)); W, Hv = w * .8, h * .5
    c.save(); c.translate(x, y)
    if do > 0:                                           # ba vách ngả ra: hai bên xoay quanh chân, vách trước nằm rạp về phía máy
        e = do * do
        for s in (-1, 1): c.save(); c.translate(s * W / 2, 0); c.rotate(s * e * math.radians(86)); _vach(c, -14 if s > 0 else -14, 0, 28, Hv); c.restore()
        c.save(); c.scale(1 + .1 * e, 1 - 1.32 * e if abs(1 - 1.32 * e) > .04 else .04); _vach(c, -W / 2, 0, W, Hv); c.restore()
    else:
        c.save(); c.scale(1 + th * 1.3, 1 + th * .5); c.rectangle(-W / 2, -Hv, W, Hv); c.clip()
        _vach(c, -W / 2, 0, W, Hv); cao = .8 * Hv
        for (cx, cy, cw, ch) in ((-.13 * W, -cao, .26 * W, cao), (-.42 * W, -.74 * Hv, .2 * W, .34 * Hv), (.22 * W, -.74 * Hv, .2 * W, .34 * Hv)):
            c.rectangle(cx, cy, cw, ch); c.set_source_rgba(.24, .13, .09, 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.stroke()
        if dun < .4: _lo(c, 0, -5, .235 * W, .62 * Hv, t, lua)
        c.restore()
        if dun > .02:
            c.save(); c.scale(1 + th * 1.3, 1 + th * .5)
            _cuc_dun(c, -.32 * W, -.55 * Hv, W * .19 * dun, nuong, t); _cuc_dun(c, .32 * W, -.55 * Hv, W * .19 * dun, nuong, t + 1); _cuc_dun(c, 0, -.3 * Hv, W * .3 * dun, nuong, t + 2); c.restore()
    if dun > .5 and do == 0:                              # bột đội mái lên, lòi ra ở khe mái
        for i in range(-3, 4): _cuc_dun(c, i * W * .165, -Hv * (1 + th * .5) - 40 * dun, W * (.085, .13, .1, .15, .09, .125, .08)[i + 3] * dun, nuong, t + i)
    if mai < 1:
        c.save(); c.translate(w * .5 * mai, -Hv * (1 + th * .5) - th * 90 * abs(math.sin(t * 7)) - (95 * (dun - .5) * 2 if dun > .5 and do == 0 else 0) - 1500 * mai * mai); c.rotate(mai * 2.2); c.rectangle(w * .2, -h * .47, w * .085, h * .22); c.set_source_rgba(*rgb('#b85a38')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(6); c.stroke(); (khoi(c, w * .243, -h * .48, t) if lua > .05 and mai == 0 else None); _mai(c, 0, 0, w * (1 + th), h * .52); c.restore()
    c.restore()


def banh(c, x, y, w, h, con=1.0, t=0.0):
    """Ổ bánh mì hình nhà. con < 1: ăn dần từ phải sang, mép cắn hình răng tròn."""
    if con <= .02: return
    c.save()
    if con < 1:
        xc = x - w * .52 + w * 1.04 * con; r = h * .075; c.move_to(x - w, y + 40); c.line_to(x - w, y - h * 1.2); c.line_to(xc, y - h * 1.2); yy = y - h * 1.2
        while yy < y + 40: c.arc_negative(xc, yy + r, r, -math.pi / 2, math.pi / 2); yy += 2 * r
        c.close_path(); c.clip()
    bot(c, x, y, w, h, 'nha', nuong=1.0, t=0, rung=0); c.restore()
    if con < 1:                                          # ruột bánh trắng ở mép cắn
        xc = x - w * .52 + w * 1.04 * con; r = h * .075; e = abs(xc - x) / (w * .5); dinh = h * (1 - .48 * e) if e < 1 else 0; yy = y - h * 1.2
        while yy < y + 40:
            if y - dinh < yy + r < y: c.arc(xc, yy + r, r, math.pi / 2, math.pi * 1.5); c.set_source_rgba(*rgb('#fff3d3')); c.set_line_width(20); c.stroke()
            yy += 2 * r


def hu_men(c, x, y, s, nghieng=0.0, nhan=True, day=1.0, nap=True):
    """nap=False: đang dốc, mở nắp, men dồn về miệng hũ."""
    c.save(); c.translate(x, y); c.rotate(nghieng); c.scale(s / 100, s / 100)
    rrect(c, -40, -40, 80, 92, 18); c.set_source_rgba(.93, .97, .98, .95); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(4); c.stroke()
    rrect(c, -36, 48 - 78 * day if nap else -38, 72, 78 * day, 12); c.set_source_rgba(*rgb('#d9b27a')); c.fill()
    rrect(c, -34, -56, 68, 18, 6); c.set_source_rgba(*rgb('#c8463a' if nap else '#d9b27a')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.stroke()
    if nhan:
        rrect(c, -36, -24, 72, 58, 6); c.set_source_rgba(1, .99, .93, 1); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(2.5); c.stroke(); c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        for ch, cy, co, m in (('MEN', -11, 11, '#6b4a2f'), ('1 MUỖNG', 8, 13.5, '#c8262b'), ('THÔI!', 24, 18, '#c8262b'), ('Only 1 spoon!', 31.5, 6.5, '#6b4a2f')): c.set_font_size(co); e = c.text_extents(ch); c.move_to(-e[4] / 2, cy); c.set_source_rgba(*rgb(m)); c.show_text(ch)
    c.restore()


def lu(c, x, y, s, rung=0.0, nap=0.0):
    """Lu sành miền Tây; s = bề cao."""
    c.save(); c.translate(x + rung, y); w = s * .92; q = [(a * w, b * s) for a, b in _H['lu']]
    _duong(c, q); g = cairo.LinearGradient(-w / 2, 0, w / 2, 0); g.add_color_stop_rgba(0, *rgb('#c9784a')); g.add_color_stop_rgba(.35, *rgb('#a9592f')); g.add_color_stop_rgba(1, *rgb('#5f2d1a')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(7); c.stroke()
    for e in (.3, .62): c.move_to(-w * .46, -s * e); c.curve_to(-w * .2, -s * e + 18, w * .2, -s * e + 18, w * .46, -s * e); c.set_source_rgba(1, .8, .6, .3); c.set_line_width(5); c.stroke()
    c.translate(0, -s - nap); rrect(c, -w * .42, -20, w * .84, 26, 12); c.set_source_rgba(*rgb('#b08350')); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(6); c.stroke(); rrect(c, -20, -38, 40, 20, 8); c.fill()
    c.restore()


if __name__ == '__main__':
    import time
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920); c = cairo.Context(s)
    for ten, f in dict(bot=lambda: bot(c, 540, 1500, 500, 500, 'non', 'lu', .5, .5), nha=lambda: nha(c, 540, 1500, 700, 800, 1, 1, 1, 1), banh=lambda: banh(c, 540, 1500, 700, 800, .6), hu_men=lambda: hu_men(c, 540, 900, 300), lu=lambda: lu(c, 540, 1500, 400)).items():
        t0 = time.time(); [f() for _ in range(20)]; print(f'{ten}: {(time.time() - t0) / 20 * 1000:.1f} mili giây')
