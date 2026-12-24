"""ĐỒ VẼ TẬP 13 (vào kho 25/12, SKILL.md 3q): gà trống giám khảo có cổ dài thắt nơ được, vịt trong bóng tối, mắt to nửa khung, sân khấu hội thi có biển đổi chữ,
bảng điểm 10 và 0, ba kiểu mặt xấu, bóp méo mặt, chén đũa, bàn, ghế, bục, vương miện, sợi nếp dính.
Toạ độ cảnh; s = cỡ (px cho 100 đơn vị). Dùng: import do_ve_tap13 as V. Ba kiểu mặt xấu cần NC.bat_hinh_moi(HN) trước, như file tập."""
import math, random
import numpy as np, cv2
import cairocffi as cairo
from core import rgb, rrect, ghi_hop_chu
from nang_cap import _el, INK, non_la
import dieu_nhay as D, ruong_muoi          # nạp ruong_muoi để D.LOAI có 'muoi' (xau, meo_nv dùng cho Muối)
FONT = 'Montserrat'; PI = math.pi
kep = lambda x, a=0.0, b=1.0: min(b, max(a, x))
def tr(a, b, k): return a + (b - a) * k
def em(x): x = kep(x); return x * x * (3 - 2 * x)
def bat(x, s=1.9): x = kep(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def to(c, m, a=1.0): c.set_source_rgba(*(rgb(m)[:3] if isinstance(m, str) else m[:3]), a)
def tv(c, m, w=3.0, vien=INK): to(c, m); c.fill_preserve(); to(c, vien); c.set_line_width(w); c.set_line_join(1); c.stroke()
def lg(c, x0, y0, x1, y1, *st):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for k, m, *a in st: g.add_color_stop_rgba(k, *rgb(m)[:3], a[0] if a else 1)
    c.set_source(g)
def rg(c, x, y, r0, r1, *st):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for k, m, *a in st: g.add_color_stop_rgba(k, *rgb(m)[:3], a[0] if a else 1)
    c.set_source(g)
def chu(c, t, x, y, co, mau='#5a2410', vien=None, day=.18):
    c.select_font_face(FONT, 0, 1); c.set_font_size(co); w = c.text_extents(t)[4]; c.move_to(x - w / 2, y); c.text_path(t)
    if vien: to(c, vien); c.set_line_width(co * day); c.set_line_join(1); c.stroke_preserve()
    to(c, mau); c.fill(); c.new_path(); return w
def lap(c, x, y, r, a=1.0, mau='#ffffff'):
    if r < .5: return
    c.save(); c.translate(x, y); c.move_to(0, -r)
    for i in range(4):
        q = i * PI / 2; c.curve_to(.12 * r * math.sin(q), -.12 * r * math.cos(q), .12 * r * math.cos(q), .12 * r * math.sin(q), r * math.cos(q), r * math.sin(q))
    c.close_path(); to(c, mau, a); c.fill(); c.restore()


# ------------------------------------------------------------------ đồ nghề của gà
LONG, LONG2, THAN, THAN2, MAO = '#ffc24a', '#e98a1f', '#c9562b', '#8f3218', '#e02a2f'


def _ong(c, P, w0, w1):
    """Đường viền ống theo cong bezier P (4 điểm), rộng w0 → w1. Trả về các điểm giữa để vẽ lông."""
    N = 18; q = []
    for i in range(N + 1):
        u = i / N; a, b, d, e = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
        x = a * P[0][0] + b * P[1][0] + d * P[2][0] + e * P[3][0]; y = a * P[0][1] + b * P[1][1] + d * P[2][1] + e * P[3][1]
        dx = 3 * ((1 - u) ** 2 * (P[1][0] - P[0][0]) + 2 * u * (1 - u) * (P[2][0] - P[1][0]) + u * u * (P[3][0] - P[2][0])); dy = 3 * ((1 - u) ** 2 * (P[1][1] - P[0][1]) + 2 * u * (1 - u) * (P[2][1] - P[1][1]) + u * u * (P[3][1] - P[2][1]))
        L = math.hypot(dx, dy) or 1; q.append((x, y, -dy / L, dx / L, tr(w0, w1, u) / 2, dx / L, dy / L))
    c.new_path(); [c.line_to(x + nx * w, y + ny * w) for x, y, nx, ny, w, *_ in q]; [c.line_to(x - nx * w, y - ny * w) for x, y, nx, ny, w, *_ in reversed(q)]; c.close_path(); return q


def _canh(c, sd, k, t):
    """Cánh: k 0 xếp sát mình, 1 xoè rộng. Gốc = vai."""
    c.save(); c.scale(sd, 1); n = 8
    if k < .06:
        c.move_to(-4, -34); c.curve_to(44, -30, 52, 30, 20, 78); c.curve_to(6, 66, -22, 40, -20, 0); c.close_path(); lg(c, 0, -34, 0, 78, (0, '#a9431f'), (1, '#6d2412')); c.fill_preserve(); to(c, INK); c.set_line_width(3.4); c.stroke()
        for i in range(3): c.move_to(-8 + 8 * i, 8 + 16 * i); c.curve_to(4 + 8 * i, 24 + 16 * i, 18 + 6 * i, 22 + 16 * i, 26 + 2 * i, 6 + 16 * i); to(c, '#5a1d0e', .8); c.set_line_width(2.6); c.stroke()
    else:
        for i in range(n):                                           # lông cánh toả quạt
            a = tr(1.35, tr(-1.18, .92, i / (n - 1)), k) + .035 * math.sin(t * 26 + i) * k; L = tr(70, 205 - 9 * abs(i - 2), k); w = tr(12, 27, k)
            c.save(); c.rotate(a); c.move_to(0, -w * .5); c.curve_to(L * .5, -w * 1.25, L * .92, -w * .95, L, 0); c.curve_to(L * .92, w * .95, L * .5, w * 1.05, 0, w * .5); c.close_path(); lg(c, 0, 0, L, 0, (0, '#b84a22'), (.62, '#d9792c'), (1, '#1f6f6a')); c.fill_preserve(); to(c, INK); c.set_line_width(3.2); c.stroke()
            c.move_to(L * .2, 0); c.line_to(L * .86, 0); to(c, '#5a1d0e', .5); c.set_line_width(2); c.stroke(); c.restore()
        _el(c, 4, 0, 34, 38); lg(c, 0, -38, 0, 38, (0, '#c9562b'), (1, '#8f3218')); c.fill()
    c.restore()


def _dau_ga(c, huong, bc, mo, look, mao, kinh, t):
    """Đầu gà quanh (0, 0), bán kính khoảng 52. huong -1 nhìn trái (3/4), 0 nhìn thẳng, 1 nhìn phải. mo 0..1 há mỏ. mao 0 xìu .. 1 dựng. kinh: None không kính, số = kính tụt bao nhiêu."""
    h = huong
    # mào: bốn thuỳ
    c.save(); c.translate(-6 * h, -44); rung = .05 * math.sin(t * 24) * (mao > .8)
    for i, (x, r) in enumerate(((-27, 17), (-9, 23), (11, 22), (28, 15))):
        H_ = tr(20, 74, mao) * (r / 21); ng = tr(.75, .06, mao) * (1 if x > 0 else .8) + (x / 30) * .28 * mao + rung
        c.save(); c.translate(x, 6); c.rotate(ng); c.move_to(-r * .8, 8); c.curve_to(-r * 1.1, -H_ * .55, -r * .5, -H_, 0, -H_); c.curve_to(r * .7, -H_, r * 1.1, -H_ * .5, r * .8, 8); c.close_path(); lg(c, 0, -H_, 0, 8, (0, '#ff5a4a'), (1, '#c4151f')); c.fill_preserve(); to(c, INK); c.set_line_width(3.2); c.stroke(); c.restore()
    c.restore()
    # tích dưới cằm
    for x in (-12, 10):
        c.save(); c.translate(x + 26 * h, 40 + 10 * mo); c.rotate(.1 * math.sin(t * 7 + x)); c.move_to(-9, -8); c.curve_to(-17, 26, 17, 26, 9, -8); c.close_path(); tv(c, MAO, 3); c.restore()
    # đầu
    _el(c, 0, 0, 52, 54); rg(c, -14 + 10 * h, -20, 4, 74, (0, '#ffe08a'), (.6, LONG), (1, '#e59a2c')); c.fill_preserve(); to(c, INK); c.set_line_width(3.6); c.stroke()
    for i in range(5): a = 2.5 - i * .45; c.move_to(-46 * h * .4 + 44 * math.cos(a) * (.7), 44 * math.sin(a)); c.rel_line_to(3, 12); to(c, '#c9771c', .7); c.set_line_width(3); c.set_line_cap(1); c.stroke()
    # mắt
    ex = 21; o = 15 * h; lx, ly = look
    M = {'thuong': (1, 1, 0), 'them': (.74, 1.12, .0), 'hoang': (1.2, .5, 0), 'do': (.42, .9, 0), 'gian': (.9, .62, .5), 'chong': (1.12, .4, 0), 'ngo': (1.06, .8, 0)}[bc]
    for sd in (-1, 1):
        rx = 17.5 * (1 - .20 * max(0, sd * h)); ry = 20 * M[0]; x = sd * ex * (1 - .10 * abs(h)) + o; y = -14
        _el(c, x, y, rx, ry if bc not in ('them', 'do') else 20); c.set_source_rgba(1, 1, .97, 1); c.fill_preserve(); c.save(); c.clip()
        r = 10.5 * M[1]; dx, dy = lx * (rx - r * .75), ly * (15 - r * .5)
        if bc == 'chong': dx, dy = 7 * math.cos(t * 15 + sd), 7 * math.sin(t * 15 + sd)
        _el(c, x + dx, y + dy, r, r * 1.08); to(c, '#2a1408'); c.fill(); _el(c, x + dx - r * .32, y + dy - r * .4, r * .36, r * .36); to(c, '#ffffff'); c.fill()
        if bc in ('them', 'do'): yl = y - 20 + 40 * (1 - M[0]) * .9; c.rectangle(x - 30, y - 40, 60, yl - y + 40); to(c, '#e9a43a'); c.fill(); c.move_to(x - 30, yl); c.line_to(x + 30, yl); to(c, INK); c.set_line_width(4.6); c.stroke()
        c.restore(); _el(c, x, y, rx, ry if bc not in ('them', 'do') else 20); to(c, INK); c.set_line_width(3); c.stroke()
        if M[2] or bc == 'do':
            c.move_to(x - sd * 17, y - 20); c.line_to(x + sd * 19, y - 32) if M[2] else c.line_to(x + sd * 19, y - 26 + 3 * sd); to(c, '#7a2f10'); c.set_line_width(7); c.set_line_cap(1); c.stroke()
    if kinh is not None:                                             # kính tròn gọng vàng đen
        c.save(); c.translate(o, kinh); c.rotate(.012 * kinh * .3)
        for sd in (-1, 1): _el(c, sd * ex, -13, 24, 25); c.set_source_rgba(.75, .92, 1, .16); c.fill_preserve(); to(c, '#33202e'); c.set_line_width(5.4); c.stroke(); c.arc(sd * ex, -13, 18, 3.6, 4.4); c.set_source_rgba(1, 1, 1, .8); c.set_line_width(3); c.stroke()
        c.move_to(-3, -15); c.line_to(3, -15); to(c, '#33202e'); c.set_line_width(5); c.stroke(); c.restore()
    # mỏ
    bx, by = 30 * h, 12; L = 42 * abs(h); m = mo * tr(26, 30, abs(h)); sg = -1 if h < 0 else 1
    if abs(h) < .35:                                                 # nhìn thẳng: mỏ hình thoi, há thì thấy miệng đỏ
        if m > 1:
            c.move_to(-21, by); c.curve_to(-20, by + m * 1.5 + 14, 20, by + m * 1.5 + 14, 21, by); c.close_path(); tv(c, '#7d1420', 3.2); _el(c, 0, by + m * 1.05 + 4, 11, 6 + m * .22); to(c, '#ff7d86'); c.fill()
            c.move_to(-19, by + m * .9 + 3); c.curve_to(-14, by + m * 1.9 + 12, 14, by + m * 1.9 + 12, 19, by + m * .9 + 3); c.curve_to(10, by + m * 1.45 + 9, -10, by + m * 1.45 + 9, -19, by + m * .9 + 3); c.close_path(); tv(c, '#f2a21b', 3)
        c.move_to(-23, by); c.curve_to(-14, by - 21, 14, by - 21, 23, by); c.curve_to(14, by + 8, 7, by + 19, 0, by + 25); c.curve_to(-7, by + 19, -14, by + 8, -23, by); c.close_path(); lg(c, 0, by - 16, 0, by + 25, (0, '#ffd45a'), (1, '#f0930f')); c.fill_preserve(); to(c, INK); c.set_line_width(3.2); c.stroke()
        for x in (-6, 6): _el(c, x, by - 6, 2.2, 3); to(c, '#a85a08'); c.fill()
    else:
        c.save(); c.translate(bx, by); c.scale(sg, 1); c.rotate(-.10 * mo)
        if m > 1: c.save(); c.rotate(.55 * mo); c.move_to(-14, 2); c.curve_to(10, 22, 34, 20, L + 8, 8); c.curve_to(26, 6, 6, 0, -10, -4); c.close_path(); tv(c, '#e98d12', 3.2); c.restore(); c.move_to(-10, 0); c.line_to(L + 2, 4); c.line_to(tr(L, L * .7, mo), 6 + m * .7); c.line_to(-8, 10 + m * .4); c.close_path(); to(c, '#7d1420'); c.fill(); c.move_to(4, 8 + m * .25); c.curve_to(14, 2 + m * .3, 26, 4 + m * .3, 30, 8 + m * .42); to(c, '#ff7d86'); c.set_line_width(8); c.set_line_cap(1); c.stroke()
        c.move_to(-15, -13); c.curve_to(8, -24, L * .8, -16, L + 16, 9); c.curve_to(L * .7, 6, 14, 14, -13, 12); c.close_path(); lg(c, 0, -18, 0, 14, (0, '#ffd45a'), (1, '#f0930f')); c.fill_preserve(); to(c, INK); c.set_line_width(3.2); c.stroke(); _el(c, 12, -7, 3.4, 2.4); to(c, '#a85a08'); c.fill()
        c.restore()


def ga(c, x, y, s, t=0.0, dau=(0, 0), huong=-1.0, bc='thuong', mo=0.0, look=(-.4, 0), mao=.25, kinh=0.0, no=0.0, canh=0.0, nghieng=0.0, phinh=0.0, sq=1.0, duoi=True, rong_co=1.0, duong=None, yem=0.0):
    """Gà trống. (x, y): đáy thân (bàn che). dau: dời đầu so với chỗ thường (đơn vị), dời xa thì cổ dài ra. no: nơ bung 0..1 (1 = không nơ). phinh: hít hơi phồng ngực.
    duong: cổ đi theo đường này, danh sách điểm (đơn vị, gốc ở đáy thân) từ vai tới đầu, thắt nút được. yem: khăn ăn bung ra 0..1. kinh=None: không đeo kính."""
    c.save(); c.translate(x, y); c.scale(s / 100 / math.sqrt(sq), s / 100 * sq); hx, hy = duong[-1] if duong else (-8 * -huong + dau[0], -238 + dau[1])
    cui = 0 if duong else em((dau[1] - 8) / 46) * kep(abs(dau[0]) / 40); nga = .30 * cui * (1 if dau[0] > 0 else -1); c.save(); c.rotate(nga)      # cúi đầu thì cả thân chồm theo
    if duoi:
        for i, (a, L, m) in enumerate(((-2.35, 175, '#17524f'), (-2.05, 200, '#1f7a70'), (-1.75, 190, '#2f9a7c'), (-2.62, 150, '#b8452a'))):      # đuôi cong sau lưng, phía ngược hướng nhìn
            c.save(); c.scale(-1 if huong <= 0 else 1, 1); c.translate(-46, -78); c.rotate(.05 * math.sin(t * 3 + i)); ex_, ey_ = L * math.cos(a), L * math.sin(a); c.move_to(10, 10); c.curve_to(ex_ * .4, ey_ * .9, ex_ * .9, ey_ * 1.12, ex_ * 1.12, ey_ * .72); c.curve_to(ex_ * .8, ey_ * .75, ex_ * .45, ey_ * .5, -14, 34); c.close_path(); tv(c, m, 3.4); c.restore()
    if canh > .06: [(c.save(), c.translate(sd * 62, -128), _canh(c, sd, canh, t), c.restore()) for sd in (-1, 1)]
    f = 1 + .09 * phinh; _el(c, 0, -86, 86 * f, 98 * f); rg(c, -24, -130, 8, 190, (0, '#e87b41'), (.55, THAN), (1, THAN2)); c.fill_preserve(); to(c, INK); c.set_line_width(4); c.stroke()
    _el(c, -8 * -huong, -70, 50 * f, 66 * f); lg(c, 0, -130, 0, 0, (0, '#ffdf9a'), (1, '#f0a64c')); c.fill()
    for j in range(4):
        for i in range(4 - j % 2): xx = -8 * -huong + (i - (3 - j % 2) / 2) * 24; c.arc(xx, -104 + 22 * j, 10, .3, PI - .3); to(c, '#d98a35', .8); c.set_line_width(2.6); c.stroke()
    if canh <= .06: [(c.save(), c.translate(sd * 70 * f, -100), _canh(c, sd, 0, t), c.restore()) for sd in (-1, 1)]
    c.restore()
    # cổ
    d = math.hypot(dau[0], dau[1]); P = ((0, -128), (0 - .10 * dau[0], -190 + .10 * dau[1]), (hx - .55 * dau[0] - 0, hy + 62 - .30 * min(0, dau[1])), (hx, hy + 8)); w1 = tr(76, 50, kep(d / 260)) * rong_co
    if cui > 0:                                                      # cổ chồm tới: đi thẳng từ vai, vòng vào gáy
        xo = lambda x, y: (x * math.cos(nga) - y * math.sin(nga), x * math.sin(nga) + y * math.cos(nga)); sg = 1 if dau[0] < 0 else -1; g_ = (hx + 58 * sg * math.cos(nghieng), hy + 58 * sg * math.sin(nghieng)); P2 = (xo(0, -112), xo(0, -168), g_, (hx + 6 * sg, hy + 4)); P = tuple((tr(a[0], b[0], cui), tr(a[1], b[1], cui)) for a, b in zip(P, P2)); w1 = tr(w1, 66, cui)
    if duong: co_day(c, duong)
    else:
        q = _ong(c, P, tr(104, 88, cui), w1); lg(c, 0, hy, 0, -110, (0, '#ffd45f'), (.55, LONG), (1, LONG2)); c.fill_preserve(); to(c, INK); c.set_line_width(4); c.stroke()
        for i in range(3, 17, 2):
            xx, yy, nx, ny, w, tx, ty = q[i]
            for e in (-.55, 0, .55): px, py = xx + nx * w * e, yy + ny * w * e; c.move_to(px + tx * 9, py + ty * 9); c.line_to(px - tx * 8, py - ty * 8); to(c, '#cf7a17', .75); c.set_line_width(3.4); c.set_line_cap(1); c.stroke()
    c.save(); c.rotate(nga)
    for i in range(7):                                               # vạt lông cổ toả răng cưa
        u = -1 + 2 * i / 6; bx, by = u * 54, -130 + 10 * (1 - u * u); c.move_to(bx - 11, by - 12); c.line_to(bx + u * 8, by + 34); c.line_to(bx + 11, by - 12); c.close_path(); lg(c, 0, by - 12, 0, by + 34, (0, LONG), (1, '#e07d18')); c.fill_preserve(); to(c, INK, .85); c.set_line_width(2.6); c.stroke()
    if no < 1:                                                       # nơ
        c.save(); c.translate(-4 * -huong, -146 + 14 * cui); c.rotate(.0 + 2.2 * no); c.scale(1.05, 1.05)
        for sd in (-1, 1): c.move_to(0, 0); c.curve_to(sd * 14, -24, sd * 40, -26, sd * 40, -4); c.curve_to(sd * 42, 24, sd * 16, 20, 0, 0); c.close_path(); tv(c, '#3b4fc4', 3.2)
        _el(c, 0, 0, 8, 9); tv(c, '#ffd23e', 3); c.restore()
    if yem > 0: _yem(c, yem, t, huong)
    c.restore(); c.save(); c.translate(hx, hy); c.rotate(nghieng); _dau_ga(c, huong, bc, mo, look, mao, kinh, t); c.restore(); c.restore()


def _muot(P, n=14):
    """Đường cong Catmull-Rom đi qua các điểm P."""
    Q = [P[0]] + list(P) + [P[-1]]; o = []
    for i in range(1, len(Q) - 2):
        a, b, d, e = Q[i - 1:i + 3]
        for j in range(n): u = j / n; o.append(tuple(.5 * (2 * b[k] + (d[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * d[k] - e[k]) * u * u + (3 * b[k] - a[k] - 3 * d[k] + e[k]) * u ** 3) for k in (0, 1)))
    return o + [P[-1]]


def co_day(c, P, w0=78, w1=46):
    """Cổ dài ngoằng đi theo đường P (điểm đầu ở vai, điểm cuối ở đầu); đoạn sau đè lên đoạn trước nên vắt chéo, thắt nút vẫn đọc được."""
    q = _muot(P); L = [0.0]
    for a, b in zip(q, q[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tong = L[-1] or 1; w = lambda i: tr(w0, w1, kep(L[i] / min(tong, 170))); n = len(q); k = 3; c.set_line_join(1)
    for i in range(0, n - 1, k):
        j = min(n - 1, i + k); doan = q[max(0, i - 1):min(n, j + 2)]
        c.set_line_cap(0); c.move_to(*doan[0]); [c.line_to(*p) for p in doan[1:]]; to(c, INK); c.set_line_width(w(i) + 8); c.stroke()
        c.set_line_cap(1); c.move_to(*q[max(0, i - 2)]); [c.line_to(*p) for p in q[max(0, i - 2) + 1:j + 1]]; to(c, '#eda238'); c.set_line_width(w(i)); c.stroke(); c.move_to(*q[max(0, i - 2)]); [c.line_to(*p) for p in q[max(0, i - 2) + 1:j + 1]]; to(c, '#ffc94f'); c.set_line_width(w(i) * .62); c.stroke()
        if (i // k) % 2: continue
        a, b = q[i], q[min(n - 1, i + 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; tx, ty = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        for e in (-.27, 0, .27): x, y = a[0] - ty * w(i) * e, a[1] + tx * w(i) * e; c.move_to(x - tx * 6, y - ty * 6); c.line_to(x + tx * 7, y + ty * 7); to(c, '#cf7a17', .8); c.set_line_width(3.2); c.stroke()


def _yem(c, k, t, huong):
    """Khăn ăn quấn cổ: k 0..1 bung ra."""
    c.save(); c.translate(-3 * -huong, -146); c.scale(1, max(.05, k)); r = 4 * math.sin(t * 5)
    for sd in (-1, 1): c.move_to(sd * 34, -6); c.curve_to(sd * 60, -30, sd * 84, -26, sd * 78, -8); c.curve_to(sd * 72, 6, sd * 50, 8, sd * 34, 4); c.close_path(); tv(c, '#ffffff', 3.4)
    c.move_to(-52, -10); c.curve_to(-20, 6, 20, 6, 52, -10); c.curve_to(56, 40, 40 + r, 92, r, 112); c.curve_to(-40 + r, 92, -56, 40, -52, -10); c.close_path(); to(c, '#fffdf6'); c.fill_preserve(); c.save(); c.clip()
    for i in range(-3, 4): c.move_to(i * 24, -20); c.line_to(i * 24, 120); c.move_to(-80, 48 + i * 24); c.line_to(80, 48 + i * 24)
    to(c, '#e8475a', .55); c.set_line_width(7); c.stroke(); c.restore()
    c.move_to(-52, -10); c.curve_to(-20, 6, 20, 6, 52, -10); c.curve_to(56, 40, 40 + r, 92, r, 112); c.curve_to(-40 + r, 92, -56, 40, -52, -10); c.close_path(); to(c, INK); c.set_line_width(3.8); c.stroke(); c.restore()


def dau_ga_o(x, y, s, dau=(0, 0), huong=-1.0): return x + (8 * huong + dau[0]) * s / 100, y + (-238 + dau[1]) * s / 100
def mo_ga_o(x, y, s, dau=(0, 0), huong=-1.0, nghieng=0.0):
    """Đầu mỏ trên cảnh (khi nhìn nghiêng)."""
    hx, hy = dau_ga_o(x, y, s, dau, huong); sg = -1 if huong < 0 else 1; dx, dy = (30 + 58) * sg * abs(huong) ** .6, 21; a = nghieng
    return hx + (dx * math.cos(a) - dy * math.sin(a)) * s / 100, hy + (dx * math.sin(a) + dy * math.cos(a)) * s / 100


# ------------------------------------------------------------------ bàn, ghế, bảng, vương miện, bục
def ghe(c, x, y, s, quay=0.0, vit=0.0, t=0.0, mat=0.0):
    """Ghế xoay lưng cao bọc nhung đỏ. quay 0: thấy mặt trước (chỗ ngồi), 1: thấy lưng ghế; giữa chừng thì hẹp lại. vit 0..1: mỏ dẹp ló ra khỏi bóng tối."""
    k = abs(math.cos(quay * PI)); truoc = math.cos(quay * PI) > 0; kk = max(.12, k); c.save(); c.translate(x, y); c.scale(s / 100, s / 100); rrect(c, -9, -30, 18, 40, 6); tv(c, '#7a5a3a', 3.4); _el(c, 0, 12, 58, 12); tv(c, '#5a4028', 3.4)
    c.scale(kk, 1); c.move_to(-88, -26); c.curve_to(-104, -190, -84, -300, 0, -306); c.curve_to(84, -300, 104, -190, 88, -26); c.close_path(); lg(c, -90, -300, 90, 0, (0, '#f0b24a'), (1, '#a8691f')); c.fill_preserve(); to(c, INK); c.set_line_width(4.5); c.stroke()
    c.move_to(-72, -36); c.curve_to(-86, -186, -68, -284, 0, -288); c.curve_to(68, -284, 86, -186, 72, -36); c.close_path()
    if truoc:
        rg(c, 0, -120, 10, 190, (0, '#2a0b1c'), (.7, '#4d1024'), (1, '#8a1a30')); c.fill()
        if vit > 0: c.save(); c.translate(0, -150 + 8 * (1 - vit)); c.scale(1 / kk * k, 1); dau_vit(c, vit, mat, t); c.restore()
        for sd in (-1, 1): rrect(c, sd * 82 - 17, -96, 34, 80, 14); tv(c, '#c9283c', 4)
    else:
        lg(c, 0, -290, 0, -30, (0, '#e23a4c'), (1, '#8a1a30')); c.fill()
        for j in range(4):
            for i in range(4 - j % 2): _el(c, (i - (3 - j % 2) / 2) * 38, -240 + 52 * j, 5, 5); to(c, '#ffd45a'); c.fill()
    c.restore()


def dau_vit(c, k, mat, t):
    """Vịt trong bóng tối: mỏ ló ra trước, rồi hai mắt mở, cái đầu trắng mờ hiện dần."""
    if mat > 0:
        a = kep(mat); c.save(); c.push_group(); c.move_to(-44, 130); c.curve_to(-40, 60, -58, 30, -60, -30); c.curve_to(-62, -112, 62, -112, 60, -30); c.curve_to(58, 30, 40, 60, 44, 130); c.close_path(); lg(c, 0, -110, 0, 110, (0, '#d9cfc4'), (.6, '#a8949c'), (1, '#5a3348')); c.fill_preserve(); to(c, INK); c.set_line_width(4); c.stroke()
        for i in range(3): c.move_to(-6 + 6 * i, -90); c.curve_to(-14 + 12 * i, -112, -6 + 14 * i, -124, 6 + 14 * i, -120 + 4 * i); to(c, INK); c.set_line_width(5); c.set_line_cap(1); c.stroke()
        c.pop_group_to_source(); c.paint_with_alpha(.92 * a); c.restore()
        for sd in (-1, 1):
            c.save(); c.translate(sd * 25, -52); c.scale(1, max(.05, bat(mat, 2.2))); _el(c, 0, 0, 20, 23); to(c, '#fffdf2'); c.fill_preserve(); c.save(); c.clip(); _el(c, 0, 5, 13, 14); to(c, '#2f8fb8'); c.fill(); _el(c, 0, 5, 7.5, 8.5); to(c, '#160a12'); c.fill(); _el(c, -4, 0, 3, 3.4); to(c, '#ffffff'); c.fill(); c.rectangle(-30, -30, 60, 20); to(c, '#b9a7ab'); c.fill(); c.move_to(-30, -10); c.line_to(30, -10); to(c, INK); c.set_line_width(5); c.stroke(); c.restore(); _el(c, 0, 0, 20, 23); to(c, INK); c.set_line_width(4); c.stroke(); c.restore()
    c.save(); c.translate(0, 4); mo_vit(c, k, t, 1.12); c.restore()


def mo_to(c, cx, y, t=0.0, ha=0.0):
    """Mỏ vịt khổng lồ ló lên từ mép dưới khung (cảnh con mắt to)."""
    c.move_to(cx - 330, y + 420); c.curve_to(cx - 330, y + 130, cx - 190, y, cx, y); c.curve_to(cx + 190, y, cx + 330, y + 130, cx + 330, y + 420); c.close_path(); lg(c, 0, y, 0, y + 400, (0, '#ffd04a'), (1, '#f08a12')); c.fill_preserve(); to(c, INK); c.set_line_width(14); c.stroke()
    for sd in (-1, 1): _el(c, cx + sd * 62, y + 92, 17, 27); to(c, '#9a5208'); c.fill()
    c.move_to(cx - 200, y + 120); c.curve_to(cx - 160, y + 60, cx - 110, y + 36, cx - 60, y + 30); c.set_source_rgba(1, 1, 1, .5); c.set_line_width(18); c.set_line_cap(1); c.stroke()


def mo_vit(c, k, t, s=1.0):
    """Mỏ vịt nhìn thẳng ló khỏi bóng tối."""
    c.save(); c.scale(s * (.7 + .3 * k), s * (.7 + .3 * k)); o = 7 * max(0, math.sin(t * 11)) * (k > .9)
    c.move_to(-46, 10); c.curve_to(-40, 40 + o, 40, 40 + o, 46, 10); c.close_path(); tv(c, '#d9730d', 4); c.move_to(-52, 6); c.curve_to(-46, -18, -20, -30, 0, -30); c.curve_to(20, -30, 46, -18, 52, 6); c.curve_to(34, 24, -34, 24, -52, 6); c.close_path(); lg(c, 0, -30, 0, 20, (0, '#ffc93d'), (1, '#f08a12')); c.fill_preserve(); to(c, INK); c.set_line_width(4); c.stroke()
    for x in (-10, 10): _el(c, x, -14, 3.4, 5); to(c, '#9a5208'); c.fill()
    c.restore()


def ban_gk(c, x, y, w=300, h=190, sap=0.0, bang_ten=True):
    """Bàn giám khảo phủ khăn đỏ. y: chân bàn. sap 0..1: gãy đôi sập xuống."""
    def nua(sd):
        c.save(); c.translate(x, y - h); c.translate(0, h * .62 * sap); c.rotate(sd * .40 * sap * -1)
        x0, x1 = (-w / 2, 0) if sd < 0 else (0, w / 2); c.rectangle(x0, 0, x1 - x0, h * (1 - .62 * sap)); lg(c, 0, 0, 0, h, (0, '#d9263c'), (1, '#8c1428')); c.fill_preserve(); to(c, INK); c.set_line_width(5); c.stroke()
        for i in range(1, 4): xx = x0 + (x1 - x0) * i / 4; c.move_to(xx, 24); c.curve_to(xx - 8, h * .5, xx + 8, h * .7, xx, h * (1 - .62 * sap) - 4); to(c, '#6b0e1e', .55); c.set_line_width(6); c.stroke()
        rrect(c, x0 - (16 if sd < 0 else 0), -18, x1 - x0 + 16, 34, 9); tv(c, '#f3c24b', 5); c.restore()
    if sap <= 0:
        c.save(); c.translate(x, y - h); c.rectangle(-w / 2, 0, w, h); lg(c, 0, 0, 0, h, (0, '#d9263c'), (1, '#8c1428')); c.fill_preserve(); to(c, INK); c.set_line_width(5); c.stroke()
        for i in range(1, 7): xx = -w / 2 + w * i / 7; c.move_to(xx, 24); c.curve_to(xx - 8, h * .5, xx + 8, h * .7, xx, h - 4); to(c, '#6b0e1e', .55); c.set_line_width(6); c.stroke()
        if bang_ten: rrect(c, -w * .43, 50, w * .86, 76, 14); tv(c, '#fff4d6', 5); chu(c, 'GIÁM KHẢO', 0, 102, min(44, w * .137), '#a3182a')
        rrect(c, -w / 2 - 16, -18, w + 32, 34, 9); tv(c, '#f3c24b', 5); c.restore()
    else: nua(1); nua(-1)


def chen_dua(c, x, y, r):
    """Chén cơm với đôi đũa, nét to dễ đọc. (x, y): tâm miệng chén, r: nửa bề ngang."""
    c.save(); c.translate(x, y); c.scale(r / 100, r / 100)
    for a in (-.42, -.60): c.save(); c.translate(30, -10); c.rotate(a + PI / 2 * -1 + PI * .5); c.rotate(-.35); rrect(c, -9, -205, 18, 230, 8); tv(c, '#a34a1c', 7); c.restore()
    c.move_to(-82, 0); c.curve_to(-78, -52, -44, -78, -8, -76); c.curve_to(36, -86, 80, -50, 82, 0); c.close_path(); tv(c, '#fffdf5', 7)
    for a, b in ((-46, -28), (-18, -48), (14, -32), (44, -46), (-4, -20), (58, -20)): _el(c, a, b, 9, 5); to(c, '#d8cbb0'); c.fill()
    c.move_to(-100, 0); c.curve_to(-96, 74, -50, 100, -34, 102); c.line_to(34, 102); c.curve_to(50, 100, 96, 74, 100, 0); c.close_path(); lg(c, 0, 0, 0, 102, (0, '#4d8fe0'), (1, '#2456a8')); c.fill_preserve(); to(c, INK); c.set_line_width(8); c.stroke()
    c.move_to(-88, 28); c.curve_to(-50, 48, 50, 48, 88, 28); c.set_source_rgba(1, 1, 1, .85); c.set_line_width(9); c.stroke(); rrect(c, -40, 98, 80, 18, 7); tv(c, '#2456a8', 7); c.restore()


def bang(c, x, y, w, mat='ngon', lat=1.0, rot=0.0, can=True):
    """Bảng chấm cầm tay: mat 'ngon' (chén đũa) | 'dep' (ngôi sao) | 'do' (chén đũa gạch chéo). lat: bề ngang khi lật (1 thẳng mặt, 0 cạnh). (x, y) tâm bảng."""
    k = w / 400; c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k)
    if can: rrect(c, -14, 180, 28, 210, 10); tv(c, '#c48a4a', 7)
    c.scale(max(.03, lat), 1); rrect(c, -200, -230, 400, 440, 46); nen, vien = {'ngon': ('#fff3cf', '#f08a24'), 'dep': ('#fff0f6', '#e8468a'), 'do': ('#e8eef5', '#6b7688')}[mat]; to(c, nen); c.fill_preserve(); to(c, INK); c.set_line_width(24); c.stroke_preserve(); to(c, vien); c.set_line_width(14); c.stroke()
    if mat == 'dep':
        for i in range(10): a = -PI / 2 + i * PI / 5; q = 128 if i % 2 == 0 else 58; c.line_to(q * math.cos(a), -52 + q * math.sin(a))
        c.close_path(); lg(c, 0, -180, 0, 80, (0, '#ffe14d'), (1, '#ffab1c')); c.fill_preserve(); to(c, INK); c.set_line_width(9); c.set_line_join(1); c.stroke(); chu(c, 'ĐẸP!', 0, 172, 96, '#c4206a')
    else:
        chen_dua(c, 0, -62, 108)
        if mat == 'do':
            for (x0, y0, x1, y1) in ((-140, -200, 140, 62), (140, -200, -140, 62)):
                for ww, m in ((46, '#ffffff'), (30, '#d3182a')): c.move_to(x0, y0); c.line_to(x1, y1); to(c, m); c.set_line_width(ww); c.set_line_cap(1); c.stroke()
            chu(c, 'DỞ!', 0, 186, 88, '#4d5768')
        else: chu(c, 'NGON!', 0, 184, 80, '#d3520f')
    c.restore()


def vuong_mien(c, x, y, s, rot=0.0, can=0.0):
    """Vương miện vỏ bánh mì; (x, y) giữa vành dưới. can 0..1: góc trái bị bẻ mất."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s / 100, s / 100); P = [(-62, 0), (-74, -62), (-38, -34), (-24, -84), (2, -40), (30, -86), (42, -34), (76, -60), (62, 0)]
    if can > 0: P = [(-30, 0), (-44, -14), (-28, -26), (-36, -40), (-24, -84), (2, -40), (30, -86), (42, -34), (76, -60), (62, 0)]
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.curve_to(30, 13, (P[0][0]) * .5, 13, *P[0]); c.close_path(); c.set_line_join(1); to(c, INK); c.set_line_width(20); c.stroke_preserve(); lg(c, 0, -80, 0, 10, (0, '#f7c56b'), (.6, '#d98b35'), (1, '#a85f20')); c.set_line_width(12); c.stroke_preserve(); c.fill()
    for a, b in ((-20, -16), (6, -20), (32, -14)) + (((-46, -14),) if not can else ()): c.move_to(a - 8, b + 5); c.line_to(a + 8, b - 5); to(c, '#fff0c8'); c.set_line_width(7); c.set_line_cap(1); c.stroke()
    for a, b in ((-24, -84), (30, -86), (76, -60)) + (((-74, -62),) if not can else ()): _el(c, a, b, 9, 9); tv(c, '#ffe08a', 4)
    c.restore()


def buc(c, x, y, w=250, h=92):
    """Bục nhận giải số 1, (x, y) giữa đáy."""
    c.move_to(x - w / 2, y); c.line_to(x - w / 2 + 6, y - h); c.line_to(x + w / 2 - 6, y - h); c.line_to(x + w / 2, y); c.close_path(); lg(c, 0, y - h, 0, y, (0, '#ffd96b'), (1, '#d8932a')); c.fill_preserve(); to(c, INK); c.set_line_width(5); c.stroke()
    _el(c, x, y - h, w / 2 - 6, 15); tv(c, '#fff0bd', 5); chu(c, '1', x, y - h * .14, h * .74, '#ffffff', '#a3182a', .24)


# ------------------------------------------------------------------ sân khấu (vẽ một lần rồi nhớ)
_SK = {}
def _ve_san_khau(c):
    # hai cột tre, dây cờ, màn đỏ hai bên, phông sau
    c.rectangle(-28, 820, 838, 590); lg(c, 0, 820, 0, 1410, (0, '#5b2a78'), (.55, '#8a3a86'), (1, '#c45a7c')); c.fill()
    r = random.Random(3)
    for i in range(16): a = -PI / 2 + (i - 7.5) * .19; c.move_to(391, 1410); c.line_to(391 + 1100 * math.cos(a - .045), 1410 + 1100 * math.sin(a - .045)); c.line_to(391 + 1100 * math.cos(a + .045), 1410 + 1100 * math.sin(a + .045)); c.close_path()
    c.save(); c.clip(); c.rectangle(-28, 820, 838, 590); c.set_source_rgba(1, .86, .55, .20); c.fill(); c.restore()
    for _ in range(26): lap(c, r.uniform(0, 790), r.uniform(960, 1330), r.uniform(6, 15), .65, '#ffe9a8')
    for sd, x0 in ((1, -46), (-1, 828)):                             # màn
        c.move_to(x0, 812)
        for i in range(5): c.line_to(x0 + sd * (22 + i * 24), 812)
        c.curve_to(x0 + sd * 120, 1010, x0 + sd * 92, 1130, x0 + sd * 44, 1190); c.curve_to(x0 + sd * 74, 1270, x0 + sd * 84, 1330, x0 + sd * 80, 1412); c.line_to(x0, 1412); c.close_path(); lg(c, x0, 0, x0 + sd * 120, 0, (0, '#8c1428'), (.3, '#e23a4c'), (.5, '#a81c34'), (.75, '#e8475a'), (1, '#9c1830')); c.fill_preserve(); to(c, INK); c.set_line_width(5); c.stroke(); rrect(c, x0 + (8 if sd > 0 else -62), 1180, 54, 20, 8); tv(c, '#f3c24b', 4)
    for x in (-52, 834):                                             # cột tre
        rrect(c, x - 17, 700, 34, 730, 12); lg(c, x - 17, 0, x + 17, 0, (0, '#a8b84e'), (.4, '#dfe08a'), (1, '#7c8a34')); c.fill_preserve(); to(c, INK); c.set_line_width(4.5); c.stroke()
        for yy in range(790, 1400, 118): c.move_to(x - 18, yy); c.line_to(x + 18, yy); to(c, '#5f6a26'); c.set_line_width(6); c.stroke()
    c.move_to(-60, 806)                                              # diềm trên
    for i in range(9): x0 = -60 + i * 100.5; c.curve_to(x0 + 14, 872, x0 + 86, 872, x0 + 100.5, 806)
    c.line_to(844, 770); c.line_to(-60, 770); c.close_path(); lg(c, 0, 770, 0, 866, (0, '#b81c36'), (1, '#e8475a')); c.fill_preserve(); to(c, INK); c.set_line_width(5); c.stroke()
    for i in range(10): _el(c, -60 + i * 100.5, 812, 8, 10); tv(c, '#ffd45a', 3.4)
    # mặt sàn gỗ
    c.move_to(-60, 1405); c.line_to(842, 1405); c.line_to(906, 1566); c.line_to(-124, 1566); c.close_path(); lg(c, 0, 1405, 0, 1566, (0, '#c98a4c'), (1, '#e9b06a')); c.fill_preserve(); to(c, INK); c.set_line_width(5); c.stroke()
    for i in range(1, 9): a = i / 9; c.move_to(tr(-60, 842, a), 1407); c.line_to(tr(-124, 906, a), 1564); to(c, '#8f5a28', .55); c.set_line_width(4); c.stroke()
    c.rectangle(-124, 1566, 1030, 78); lg(c, 0, 1566, 0, 1644, (0, '#9c5f2c'), (1, '#6d3d1a')); c.fill_preserve(); to(c, INK); c.set_line_width(5); c.stroke()
    MAU = ('#ffd23e', '#e8475a', '#3fb8a8', '#ffffff', '#f08a24')
    for i in range(13): x0 = -118 + i * 79; c.move_to(x0, 1570); c.line_to(x0 + 72, 1570); c.line_to(x0 + 36, 1628); c.close_path(); tv(c, MAU[i % 5], 3.6)


def san_khau(c, t, den=1.0, ten=True, bien=True):
    """Sân khấu hội thi. bien=False: chỉ phông, màn, cột (biển vẽ riêng bằng bien_ten); ten=False: biển trống chữ."""
    K = 1.5; X0, Y0, W_, H_ = -170, 640, 1120, 1020
    if 'a' not in _SK: s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W_ * K), int(H_ * K)); q = cairo.Context(s); q.scale(K, K); q.translate(-X0, -Y0); _ve_san_khau(q); s.flush(); _SK['a'] = s
    c.save(); c.translate(X0, Y0); c.scale(1 / K, 1 / K); c.set_source_surface(_SK['a'], 0, 0); c.paint(); c.restore()
    if not bien: return
    # bảng tên cuộc thi và bóng đèn chạy
    c.save(); c.translate(391, 905); c.rotate(-.012); rrect(c, -305, -62, 610, 124, 26); to(c, INK); c.set_line_width(26); c.stroke_preserve(); to(c, '#ffd45a'); c.set_line_width(18); c.stroke_preserve(); lg(c, 0, -62, 0, 62, (0, '#c21c4e'), (1, '#8c1240')); c.fill()
    if ten: chu(c, 'THI HẠT ĐẸP', 0, 30, 82, '#fff6da', '#5a0c2a', .16)
    n = 26
    for i in range(n):
        u = i / n * 2 * (610 + 124); x, y = (-305 + u, -62) if u < 610 else (305, -62 + u - 610) if u < 734 else (305 - (u - 734), 62) if u < 1344 else (-305, 62 - (u - 1344)); s = (int(t * 4) + i) % 2 == 0; _el(c, x, y, 7.5, 7.5); to(c, '#fffbe0' if s and den > .5 else '#d98a1c'); c.fill()
    c.restore()


def den_roi(c, x, y, r=150, a=.5, x0=391, y0=560, mau='#fff2b8'):
    """Luồng đèn từ trên rọi xuống (x, y)."""
    c.move_to(x0 - 26, y0); c.line_to(x0 + 26, y0); c.line_to(x + r, y); c.line_to(x - r, y); c.close_path(); g = cairo.LinearGradient(x0, y0, x, y); m = rgb(mau)[:3]; g.add_color_stop_rgba(0, *m, a * .15); g.add_color_stop_rgba(1, *m, a); c.set_source(g); c.fill(); _el(c, x, y, r, r * .22); to(c, mau, a * .9); c.fill()


# ------------------------------------------------------------------ sợi nếp
def soi(c, x0, y0, x1, y1, n=4, day=16, vong=30, t=0.0):
    """Sợi nếp dẻo từ (x0, y0) tới (x1, y1): giữa thắt lại."""
    L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / (L + 1), (x1 - x0) / (L + 1); c.save(); c.set_line_cap(1)
    for v in (1, 0):
        for i in range(n):
            u = (i - (n - 1) / 2); a, b = u * day * 1.7, u * day * .5; w = max(3.5, day * (1 - .25 * kep(L / 500)) * (1.0 if i % 2 else .72)); vg = vong * (.7 + .3 * math.sin(i * 2.1 + t * 6))
            c.move_to(x0 + nx * a, y0 + ny * a); c.curve_to(tr(x0, x1, .33) + nx * b, tr(y0, y1, .33) + ny * b + vg, tr(x0, x1, .66) + nx * b, tr(y0, y1, .66) + ny * b + vg, x1 + nx * a, y1 + ny * a)
            if v: to(c, INK, .9); c.set_line_width(w + 7)
            else: to(c, '#fffaf0'); c.set_line_width(w)
            c.stroke()
    c.restore()


def giot_mieng(c, x, y, r):
    c.move_to(x, y - r * 1.9); c.curve_to(x + r * .3, y - r, x + r, y - r * .3, x + r, y + r * .15); c.arc(x, y + r * .15, r, 0, PI); c.curve_to(x - r, y - r * .3, x - r * .3, y - r, x, y - r * 1.9); c.close_path(); c.set_source_rgba(.62, .88, 1, .95); c.fill_preserve(); to(c, '#2f6f9c'); c.set_line_width(max(2.5, r * .16)); c.stroke(); _el(c, x - r * .3, y, r * .22, r * .34); c.set_source_rgba(1, 1, 1, .95); c.fill()


# ------------------------------------------------------------------ mắt to nửa khung
def mat_to(c, t, loai='ga', liec=(0, 0), mi=0.12, ve_bong=None, cx=540, cy=1010, R=400, kinh=True):
    """Trọn khung: lông quanh con mắt khổng lồ, trong tròng mắt in bóng ve_bong(c) (vẽ trong ô đơn vị 100 = bán kính đồng tử)."""
    a, b, d = (('#ffcf5a', '#ee9426', '#c9691a') if loai == 'ga' else ('#fffdf2', '#e9e2cc', '#b9ae90')); rg(c, cx - 100, cy - 200, 100, 1300, (0, a), (.6, b), (1, d)); c.paint(); r = random.Random(5)
    for j in range(13, 1, -1):                                       # lông xếp vòng
        for i in range(26): g = i * 2 * PI / 26 + (j % 2) * .12; q = R * .82 + j * 74; x, y = cx + q * math.cos(g), cy + q * math.sin(g) * 1.06; c.save(); c.translate(x, y); c.rotate(g + r.uniform(-.08, .08)); c.move_to(-34, -46); c.curve_to(50, -40, 74, -14, 86, 0); c.curve_to(74, 14, 50, 40, -34, 46); c.close_path(); lg(c, -34, 0, 86, 0, (0, b), (1, a)); c.fill_preserve(); to(c, d, .85); c.set_line_width(5); c.stroke(); c.restore()
    if loai == 'ga':                                                 # quầng da đỏ
        _el(c, cx, cy, R * 1.13, R * 1.13); rg(c, cx, cy, R * .8, R * 1.13, (0, '#c4151f'), (1, '#f2574a')); c.fill_preserve(); to(c, INK); c.set_line_width(9); c.stroke()
    _el(c, cx, cy, R, R); c.set_source_rgba(1, 1, .96, 1); c.fill_preserve(); to(c, INK); c.set_line_width(13); c.stroke_preserve(); c.save(); c.clip()
    px, py = cx + liec[0] * R * .30, cy + liec[1] * R * .30; ri, rp = R * .74, R * .60; m1, m2 = ('#ffb21e', '#d9650c') if loai == 'ga' else ('#5fc3d8', '#1f6f96')
    _el(c, px, py, ri, ri); rg(c, px, py, rp * .8, ri, (0, m2), (1, m1)); c.fill_preserve(); to(c, INK); c.set_line_width(9); c.stroke()
    for i in range(40): g = i * PI / 20; c.move_to(px + rp * .95 * math.cos(g), py + rp * .95 * math.sin(g)); c.line_to(px + ri * .95 * math.cos(g), py + ri * .95 * math.sin(g)); to(c, m2, .55); c.set_line_width(6); c.stroke()
    _el(c, px, py, rp, rp); rg(c, px, py + rp * .2, 10, rp * 1.1, (0, '#5a3b52'), (.7, '#2b1524'), (1, '#160a12')); c.fill()
    if ve_bong: c.save(); _el(c, px, py, rp, rp); c.clip(); c.translate(px, py); c.scale(rp / 100, rp / 100); ve_bong(c); c.restore()
    c.set_source_rgba(1, 1, 1, .95); _el(c, px - rp * .56, py - rp * .62, rp * .19, rp * .25); c.fill(); _el(c, px + rp * .62, py + rp * .56, rp * .09, rp * .11); c.fill()
    for y0, sg in ((cy - R - 20, 1), (cy + R + 20, -1)):             # mí
        k = mi if sg > 0 else mi * .35; yy = y0 + sg * (2 * R + 40) * k; c.move_to(cx - R - 40, y0 - sg * 60); c.line_to(cx + R + 40, y0 - sg * 60); c.line_to(cx + R + 40, yy); c.curve_to(cx + R * .4, yy + sg * 60, cx - R * .4, yy + sg * 60, cx - R - 40, yy); c.close_path(); lg(c, 0, y0, 0, yy + sg * 50, (0, a), (1, b)); c.fill_preserve(); to(c, INK); c.set_line_width(14); c.stroke()
    c.restore(); _el(c, cx, cy, R, R); to(c, INK); c.set_line_width(13); c.stroke()
    if kinh: _el(c, cx, cy, R * 1.24, R * 1.24); to(c, '#2a1826'); c.set_line_width(46); c.stroke_preserve(); to(c, '#6d4a63'); c.set_line_width(14); c.stroke(); c.arc(cx, cy, R * 1.10, 3.75, 4.35); c.set_source_rgba(1, 1, 1, .55); c.set_line_width(22); c.set_line_cap(1); c.stroke()


# ------------------------------------------------------------------ Tập 13 bản v3: bãi trống, biển đổi chữ, bảng điểm, chén đũa
_SAN = []
def san():
    """Sân vườn chiều KHÔNG có nhà lá (nhà bị ăn hết ở Tập 12), nền rõ; nhớ trên đĩa tạm. Dùng như BC.lay('san_vuon_chieu')."""
    if not _SAN:
        import anh_sang as AS, boi_canh as BC, dao_cu as DC
        ten = 'san_vuon_chieu'
        def dung():
            cu, DC.nha_la = DC.nha_la, lambda *a, **k: None
            try:
                with AS.hinh_moi(**{'huong': BC.THONG_TIN[ten]['huong_nang'], **BC.HINH_MOI[ten], 'nen_ro': True}): k = BC._san_vuon('hoang_hon', co_gon=False); BC._them_vuon(k)
            finally: DC.nha_la = cu
            return k
        _SAN.append(AS.nho_dia('canh_tap13_bai_trong', 'bai_trong_v1', dung))
    return _SAN[0]


XANH, DO = ('#ff5fa2', '#c4206a'), ('#7fae2e', '#46701a')          # nền biển ĐẸP!, XẤU!
def bien_ten(c, t, x=391, y=742, chu_=None, cot=830):
    """Biển sân khấu có đèn chạy, tâm (x, y), hai dây treo xuống tới y = cot. chu_: None = tên cuộc thi, hoặc (chữ, tiếng Anh, điểm, nền, giây từ lúc bật)."""
    cao_ = 68 if not chu_ else 86
    for sd in (-1, 1): c.move_to(x + sd * 230, y); c.line_to(x + sd * 230, cot); to(c, INK); c.set_line_width(20); c.stroke_preserve(); to(c, '#c48a4a'); c.set_line_width(11); c.stroke()
    q = chu_[4] if chu_ else 9; c.save(); c.translate(x, y); k = 1 + .22 * (1 - kep(q / .22)); c.scale(k, k); c.rotate(-.012 + (.05 * math.sin(q * 30) * math.exp(-6 * q) if chu_ else 0))
    m = chu_[3] if chu_ else ('#c21c4e', '#8c1240'); rrect(c, -315, -cao_, 630, 2 * cao_, 28); to(c, INK); c.set_line_width(26); c.stroke_preserve(); to(c, '#ffd45a'); c.set_line_width(18); c.stroke_preserve(); lg(c, 0, -62, 0, 62, (0, m[0]), (1, m[1])); c.fill()
    if not chu_: chu(c, 'THI HẠT ĐẸP', 0, 30, 84, '#fff6da', '#5a0c2a', .16)
    else: chu(c, chu_[0], -150, 14, 100, '#ffffff', INK, .15); chu(c, chu_[1], -150, 72, 32, '#fff3c0', INK, .18); chu(c, f'= {chu_[2]}', 150, 38, 112, '#ffe14d', INK, .15)
    for i in range(26):
        u = i / 26 * 2 * 766; a, b = (-315 + u, -68) if u < 630 else (315, -68 + u - 630) if u < 766 else (315 - (u - 766), 68) if u < 1396 else (-315, 68 - (u - 1396)); b *= cao_ / 68; _el(c, a, b, 7.5, 7.5); to(c, '#fffbe0' if (int(t * 4) + i) % 2 == 0 else '#d98a1c'); c.fill()
    c.restore()


def bang_so(c, x, y, w, so, lat=1.0, rot=0.0):
    """Bảng điểm cầm tay, số thật to."""
    k = w / 400; m = {'10': ('#fff7d6', '#1fa35a', '#138045'), '0': ('#f3e6ea', '#e0263c', '#a3182a')}[so]; c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); rrect(c, -16, 160, 32, 260, 10); tv(c, '#c48a4a', 8)
    c.scale(max(.04, lat), 1); _el(c, 0, 0, 215, 215); to(c, m[0]); c.fill_preserve(); to(c, INK); c.set_line_width(26); c.stroke_preserve(); to(c, m[1]); c.set_line_width(16); c.stroke(); chu(c, so, 0, 92, 262, m[1], '#ffffff', .10); c.restore()


def chen(c, x, y, r):
    """Chén không, (x, y) giữa miệng chén, r nửa bề ngang. Cần cả cơm và đũa trong một món: chen_dua."""
    c.save(); c.translate(x, y); c.scale(r / 100, r / 100); _el(c, 0, 0, 98, 22); tv(c, '#1c3f7c', 7)
    c.move_to(-100, 0); c.curve_to(-96, 74, -50, 100, -34, 102); c.line_to(34, 102); c.curve_to(50, 100, 96, 74, 100, 0); c.curve_to(60, 26, -60, 26, -100, 0); c.close_path(); lg(c, 0, 0, 0, 102, (0, '#4d8fe0'), (1, '#2456a8')); c.fill_preserve(); to(c, INK); c.set_line_width(8); c.stroke(); c.move_to(-86, 34); c.curve_to(-50, 56, 50, 56, 86, 34); c.set_source_rgba(1, 1, 1, .85); c.set_line_width(9); c.stroke(); rrect(c, -40, 98, 80, 18, 7); tv(c, '#2456a8', 7); c.restore()


def dua(c, x0, y0, x1, y1, mo=.0, day=17, tay=True):
    """Đôi đũa từ tay gà (x0, y0) tới (x1, y1); mo: độ há (px) ở đầu đũa."""
    a = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(a), math.cos(a)
    for sd in (-1, 1):
        ax, ay = x0 + nx * 13 * sd, y0 + ny * 13 * sd; bx, by = x1 + nx * mo * sd, y1 + ny * mo * sd; ux, uy = ax - (bx - ax) * .16, ay - (by - ay) * .16; g = math.atan2(by - uy, bx - ux); px, py = -math.sin(g), math.cos(g)
        c.move_to(ux + px * day * .62, uy + py * day * .62); c.line_to(bx + px * day * .36, by + py * day * .36); c.line_to(bx - px * day * .36, by - py * day * .36); c.line_to(ux - px * day * .62, uy - py * day * .62); c.close_path(); tv(c, '#b4552a', 5)
        for u in (.03, .10): c.move_to(tr(ux, bx, u) + px * day * .5, tr(uy, by, u) + py * day * .5); c.line_to(tr(ux, bx, u) - px * day * .5, tr(uy, by, u) - py * day * .5); to(c, '#ffd45a'); c.set_line_width(5); c.stroke()
    if tay:                                                          # chóp cánh nắm đũa
        c.save(); c.translate(x0, y0); c.rotate(a)
        for i in range(4): c.save(); c.translate(-26 + 17 * i, 0); c.rotate(.12 * (i - 1.5)); _el(c, 0, 0, 13, 33); lg(c, 0, -30, 0, 30, (0, '#c9562b'), (1, '#8f3218')); c.fill_preserve(); to(c, INK); c.set_line_width(4); c.stroke(); c.restore()
        c.restore()


def mot_dua(c, x0, y0, x1, y1, day=22, tay=False):
    """Một chiếc đũa, để vẽ chiếc trước chiếc sau nhân vật đang bị gắp. tay=True: kèm chóp cánh nắm đũa."""
    a = math.atan2(y1 - y0, x1 - x0); px, py = -math.sin(a), math.cos(a); ux, uy = x0 - (x1 - x0) * .14, y0 - (y1 - y0) * .14
    c.move_to(ux + px * day * .6, uy + py * day * .6); c.line_to(x1 + px * day * .36, y1 + py * day * .36); c.line_to(x1 - px * day * .36, y1 - py * day * .36); c.line_to(ux - px * day * .6, uy - py * day * .6); c.close_path(); tv(c, '#b4552a', 5)
    if tay:
        c.save(); c.translate(x0, y0 - 10); c.rotate(a)
        for i in range(4): c.save(); c.translate(-26 + 17 * i, 0); c.rotate(.12 * (i - 1.5)); _el(c, 0, 0, 13, 36); lg(c, 0, -30, 0, 30, (0, '#c9562b'), (1, '#8f3218')); c.fill_preserve(); to(c, INK); c.set_line_width(4); c.stroke(); c.restore()
        c.restore()


# ------------------------------------------------------------------ mặt xấu, bóp méo mặt
def meo_nv(c, ham, x, y, R, k, T):
    """Vẽ nhân vật ra giấy riêng rồi vặn xoáy, bóp méo; (x, y) tâm mặt, R bán kính vùng vặn."""
    n = 420; f = n / (2 * R * 1.5); s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n * 2, n * 2); q = cairo.Context(s); q.scale(2 * f, 2 * f); q.translate(R * 1.5 - x, R * 1.5 - y); ham(q); s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(n * 2, n * 2, 4); yy, xx = np.mgrid[0:n * 2, 0:n * 2].astype(np.float32); dx, dy = xx - n, yy - n; d = np.hypot(dx, dy) / (n * .80); w = np.clip(1 - d, 0, 1) ** 1.5
    g = k * (1.25 + .16 * math.sin(T * 13)) * w; co, si = np.cos(g), np.sin(g); u = dx * co - dy * si + k * 34 * np.sin(yy / 46 + T * 9) * np.minimum(1, w * 3); v = dx * si + dy * co + k * 20 * np.sin(xx / 52 + T * 7) * np.minimum(1, w * 3)
    b = np.ascontiguousarray(cv2.remap(a, u + n, v + n, cv2.INTER_LINEAR)); o = cairo.ImageSurface.create_for_data(bytearray(b.tobytes()), cairo.FORMAT_ARGB32, n * 2, n * 2); c.save(); c.translate(x - R * 1.5, y - R * 1.5); c.scale(1 / (2 * f), 1 / (2 * f)); c.set_source_surface(o, 0, 0); c.paint(); c.restore()


def mat_le(c, loai, x, y, s, p, T, luoi=1.0):
    """Mặt xấu: mắt lé vào giữa, miệng méo, lè lưỡi. Gọi sau D.ve(mat=False)."""
    L = D.LOAI[loai]; mx, my = D.diem(loai, x, y, s, p, (0, L['mat'][0])); k = s / 100; c.save(); c.translate(mx, my); c.rotate(p['rot']); c.scale(k, k)
    for sd, r in ((-1, 13.5), (1, 10.5)): _el(c, sd * 14, 0, r, r * 1.1); to(c, '#ffffff'); c.fill_preserve(); to(c, INK); c.set_line_width(2.4); c.stroke(); _el(c, sd * 14 - sd * r * .52, 2.5 + 1.5 * math.sin(T * 17), 4.6, 5); to(c, '#2a1408'); c.fill()
    c.move_to(-25, -17); c.line_to(-7, -20); c.move_to(6, -14); c.line_to(24, -21); to(c, INK); c.set_line_width(3.6); c.set_line_cap(1); c.stroke()
    c.move_to(-17, 19); c.curve_to(-8, 27, 0, 15, 17, 24); to(c, INK); c.set_line_width(3.4); c.stroke()
    if luoi > 0: h = (17 + 2.5 * math.sin(T * 19)) * luoi; c.move_to(-2, 21); c.curve_to(-6, 21 + h * 1.3, 14, 21 + h * 1.4, 12, 22); c.close_path(); tv(c, '#ff6f86', 2.4); c.move_to(4, 24); c.line_to(4.5, 20 + h * .75); to(c, '#c43c58'); c.set_line_width(1.8); c.stroke()
    for sd in (-1, 1): _el(c, sd * 26, 13, 6, 3.6); c.set_source_rgba(1, .45, .45, .5); c.fill()
    c.restore()


def _goc_mat(c, loai, x, y, s, p):
    mx, my = D.diem(loai, x, y, s, p, (0, D.LOAI[loai]['mat'][0])); c.translate(mx, my); c.rotate(p['rot']); c.scale(s / 100, s / 100)


def _mat_heo(c, loai, x, y, s, p, T):
    c.save(); _goc_mat(c, loai, x, y, s, p)
    for sd in (-1, 1):
        _el(c, sd * 15, -2, 11, 16); to(c, '#ffffff'); c.fill_preserve(); to(c, INK); c.set_line_width(2.4); c.stroke(); _el(c, sd * 15, -9 + 1.2 * math.sin(T * 9), 4.4, 5); to(c, '#2a1408'); c.fill()
        _el(c, sd * 15, 13, 11, 4.6); to(c, '#ff9d9d'); c.fill_preserve(); to(c, INK); c.set_line_width(2); c.stroke()
        c.move_to(sd * 27, -22); c.line_to(sd * 8, -26); to(c, INK); c.set_line_width(3.4); c.set_line_cap(1); c.stroke()
    _el(c, 0, 14, 10, 7.5); tv(c, '#ff9fb0', 2.4); [(_el(c, sd * 3.8, 14, 2.1, 3.4), to(c, '#7d1430'), c.fill()) for sd in (-1, 1)]
    rrect(c, -20, 25, 40, 14, 6); to(c, '#5a1020'); c.fill_preserve(); to(c, INK); c.set_line_width(2.6); c.stroke()
    for i, w in enumerate((8, 10, 7, 10)): rrect(c, -18 + 9.3 * i, 25, w, 8 + 4 * (i % 2), 2); to(c, '#fffbe6'); c.fill_preserve(); to(c, INK); c.set_line_width(1.8); c.stroke()
    c.restore()


def _mat_tre(c, loai, x, y, s, p, T):
    c.save(); _goc_mat(c, loai, x, y, s, p)
    for ex, r in ((-14, 17), (17, 7.5)): _el(c, ex, -3, r, r * 1.08); to(c, '#ffffff'); c.fill_preserve(); to(c, INK); c.set_line_width(2.5); c.stroke(); _el(c, ex + r * .3 * math.cos(T * 8), -3 + r * .3 * math.sin(T * 8), r * .33, r * .36); to(c, '#2a1408'); c.fill()
    c.move_to(-30, -24); c.curve_to(-20, -32, -8, -30, 0, -23); c.move_to(9, -15); c.line_to(27, -13); to(c, INK); c.set_line_width(3.6); c.set_line_cap(1); c.stroke()
    c.move_to(-22, 24); c.curve_to(-14, 15, -4, 15, 0, 20); c.curve_to(4, 15, 16, 14, 23, 25); c.curve_to(10, 23, -10, 23, -22, 24); c.close_path(); tv(c, '#ff6f86', 2.4)
    c.move_to(-23, 25); c.curve_to(-10, 23, 10, 23, 24, 26); c.curve_to(16, 43 + 2 * math.sin(T * 16), -14, 43 + 2 * math.sin(T * 16), -23, 25); c.close_path(); tv(c, '#ff5878', 2.4); c.restore()


def xau(c, loai, x, y, s, T, kieu=0, k=1.0, pk=True):
    """Cả người làm mặt xấu, trả về tư thế. kieu 0: lé mắt lè lưỡi, lùn bè; 1: kéo mí, mũi heo, răng bàn cào; 2: mắt to mắt nhỏ, môi trề, vặn xoáy.
    loai: 'gao' | 'caphe' | 'muoi' | 'nep'. k 0..1: lúc mới bật ra còn quá đà. pk=False: Gạo không đội nón."""
    k = kep(k); e = 1 + .25 * (1 - k); w = math.sin(T * 14)
    if kieu % 3 == 0:                                                # lé mắt lè lưỡi, người lùn bè
        p = D.P(sq=.80 * e, rot=.12 + .02 * w, dy=8, tay=((-60, -34), (60, -34)), chan=((-30, 0), (30, 0))); D.ve(c, loai, x, y, s, p, 'vui', (0, 0), 0, (), T, mat=False); mat_le(c, loai, x, y, s * 1.14, p | {'dy': p['dy'] + 6}, T, 1.5)
    elif kieu % 3 == 1:                                              # kéo xệ mí, mũi heo, răng bàn cào
        p = D.P(sq=1.22 / e, rot=-.10 + .02 * w, tay=((-27, -6), (27, -6)), chan=((-9, 0), (9, 0))); D.ve(c, loai, x, y, s, p, 'vui', (0, 0), 0, (), T, mat=False); _mat_heo(c, loai, x, y, s, p, T)
    else:                                                            # một mắt to một mắt nhỏ, môi trề, vặn xoáy
        p = D.P(sq=.92 * e, rot=.05 * w, tay=((-56, 6), (50, -44)), chan=((-24, 0), (14, -10)))
        def ham(q): D.ve(q, loai, x, y, s, p, 'vui', (0, 0), 0, (), T, mat=False); _mat_tre(q, loai, x, y, s, p, T)
        meo_nv(c, ham, x, y - .64 * s, .86 * s, .42 + .10 * w, T)
    if loai == 'gao' and pk:
        hx, hy = D.diem('gao', x, y, s, p, (0, -50)); c.save(); c.translate(hx, hy); c.rotate(p['rot'] + (PI + .10 if kieu % 3 == 0 else .75 if kieu % 3 == 1 else -.62)); c.scale(s / 100, s / 100)
        c.translate(0, 62 if kieu % 3 == 0 else 52); non_la(c, 0); c.restore()
    return p


# ------------------------------------------------------------------ hiệu ứng, chân gà, cổ thắt nơ
def lanh(c, x, y, r, T, n=5, s=1.0):
    """Vòng lấp lánh trên đầu lúc tạo dáng đẹp."""
    for i in range(n): a = -PI / 2 + (i - (n - 1) / 2) * .62; lap(c, x + r * math.cos(a), y + r * .9 * math.sin(a), 30 * s * (.35 + .65 * abs(math.sin(T * 5 + i * 1.7))), 1, '#fff6b0')


def bui_(c, x, y, t, t0, r=60, seed=1, dur=.45, mau=(1, .95, .86)):
    """Bụi tung từ giây t0, kéo dài dur giây."""
    k = (t - t0) / dur
    if not 0 <= k <= 1: return
    q = np.random.RandomState(seed)
    for i in range(14): a = q.uniform(-math.pi, 0); d = r * (1 + 3.0 * (1 - (1 - k) ** 2)) * q.uniform(.5, 1); _el(c, x + d * math.cos(a) * 1.4, y + d * math.sin(a) * .7, r * q.uniform(.4, .8) * (1 - .4 * k), r * q.uniform(.4, .8) * (1 - .4 * k)); c.set_source_rgba(*mau, .9 * (1 - k)); c.fill()


def toi(img, x, y, r, a=.62, mau=(46, 20, 30)):
    """Tắt đèn, chừa một quầng sáng."""
    yy, xx = np.mgrid[0:480, 0:270].astype(np.float32) * 4; d = np.hypot(xx - x, (yy - y) * .85); m = np.clip((d - r) / (r * .7), 0, 1); m = m * m * (3 - 2 * m) * a
    m = cv2.resize(m, (1080, 1920))[..., None]; return (img * (1 - m) + np.float32(mau) * m).astype(np.uint8)


def chan_ga(c, x, y, T):
    """Hai chân gà chổng lên trời, giãy."""
    for sd in (-1, 1): a = .22 * sd + .10 * math.sin(T * 9 + sd); c.save(); c.translate(x + 26 * sd, y); c.rotate(a); c.set_line_cap(1); [(c.move_to(0, 0), c.line_to(0, -96), c.move_to(0, -96), c.line_to(-26, -128), c.move_to(0, -96), c.line_to(0, -138), c.move_to(0, -96), c.line_to(26, -128), to(c, m), c.set_line_width(w), c.stroke()) for w, m in ((21, INK), (13, '#f2a21b'))]; c.restore()


def duong_toi(P, u):
    """Phần đường cong qua các điểm P tính tới điểm thứ u (số lẻ được): cho cổ gà dài dần ra. Kết quả đưa vào ga(duong=...)."""
    q = _muot(P, 14); n = max(4, int(kep(u / (len(P) - 1)) * (len(q) - 1))); q = q[:n + 1]; return q[::7] + ([q[-1]] if (n % 7) else [])


DUONG_NO = [(0, -128), (0, -190), (-60, -272), (-150, -300), (-176, -236), (-110, -196), (0, -232), (110, -196), (176, -236), (150, -300), (60, -262), (4, -262), (0, -340)]          # cổ gà thắt nơ
def no_ga(c, T, x, y, s, bc='chong', mo=.2, ngh=0.0, k=1.0, huong=-.6):
    """Gà với cái cổ thắt thành nơ. k 0..1: nơ bung ra; ngh: đầu nghiêng."""
    P = [(a * (1 + .05 * math.sin(T * 9)) * k, tr(-170, b, k) if b < -190 else b) for a, b in DUONG_NO]
    ga(c, x, y, s, T, bc=bc, mo=mo, look=(-.4, .5), huong=huong, no=1, kinh=None, yem=1, mao=.3, duong=P, nghieng=ngh, duoi=False); c.save(); c.translate(x, y - 2.38 * s); c.scale(s / 100, s / 100); _el(c, 0, 0, 30, 36); lg(c, 0, -36, 0, 36, (0, '#ffd970'), (1, '#e8962a')); c.fill_preserve(); to(c, INK); c.set_line_width(4); c.stroke(); c.move_to(-10, -20); c.curve_to(-4, -6, -4, 6, -10, 20); c.move_to(8, -20); c.curve_to(12, -6, 12, 6, 8, 20); to(c, '#c9771c'); c.set_line_width(3.4); c.stroke(); c.restore()


def la_to(c, vi, en, x, y, co, T, t0, t1, mau='#ffe14d', vien='#a3182a', rot=-.03, en_co=52, ghi=True, en_dy=0):
    """Chữ la to bật ra từ giây t0 tới t1, tiếng Anh nhỏ bên dưới. Gọi trong lớp chữ (ve_chu_len)."""
    import trend_rieng as TR
    if not t0 <= T <= t1: return
    k = max(.02, TR._bat((T - t0) / .16, 2.0)); c.save(); c.translate(x, y); c.scale(k, k); c.rotate(rot + .008 * math.sin(T * 40) * (T - t0 < .4)); w = TR._chu(c, vi, 0, 0, co, mau, vien); c.restore()
    if en and T - t0 > .09: TR._chu(c, en, x, y + co * .20 + en_co + en_dy, en_co, '#ffffff', '#5a2410', .24)
    if ghi and T - t0 > .14: ghi_hop_chu(c, x - w / 2 - co * .1, y - co * .85, x + w / 2 + co * .1, y + co * .20 + en_co * 1.25 + en_dy, vi, '#ffffff', vien, 'het')
