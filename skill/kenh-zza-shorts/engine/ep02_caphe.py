"""Tập 2 – Hạt Cà Phê lên đường (trụ cột: Hành trình). Bản "sinh động – vui vẻ" theo yêu cầu của Minh."""
import math, random
import cairocffi as cairo
from core import *
from fx import *

TITLE = 'Hạt Cà Phê lên đường'
MOOD = 'vui'

# ================================================================ new character: Hạt Cà Phê
def caphe(c, x, y, s, stage='cherry', roast=0.0, rot=0.0, eyes=0.45, smile=0.5, mouth=None, brows=None, star=False,
          arm_up=0.0, wave=0.0, squash=1.0, look=0.0, legs=True, shades=False):
    """Hạt Cà Phê: mầm lá xanh trên đầu là dấu nhận diện; mắt lim dim (buồn ngủ) là tính cách.
    stage: 'cherry' quả chín đỏ tròn | 'bean' hạt (màu theo roast 0 xanh nhạt → 1 nâu rang)."""
    c.save(); c.translate(x, y); c.rotate(rot)
    k = s / 100.0
    c.scale(k / math.sqrt(squash), k * squash)
    ink = rgb('#5a3a22')
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*ink); c.set_line_width(5)
    if legs:
        c.move_to(-12, 42); c.line_to(-15, 70); c.stroke(); c.move_to(12, 42); c.line_to(15, 70); c.stroke()
        ellipse(c, -18, 72, 8, 4.5); c.fill(); ellipse(c, 18, 72, 8, 4.5); c.fill()
    la = math.radians(lerp(35, -60, arm_up))
    c.move_to(-34, 6); c.line_to(-34 - 26 * math.cos(la), 6 + 26 * math.sin(la)); c.stroke()
    ellipse(c, -34 - 28 * math.cos(la), 6 + 28 * math.sin(la), 5, 5); c.fill()
    ra = math.radians(lerp(35, -60, 1 if wave else arm_up) + (15 * math.sin(wave) if wave else 0))
    c.move_to(34, 6); c.line_to(34 + 26 * math.cos(ra), 6 + 26 * math.sin(ra)); c.stroke()
    ellipse(c, 34 + 28 * math.cos(ra), 6 + 28 * math.sin(ra), 5, 5); c.fill()
    # body
    if stage == 'cherry':
        ellipse(c, 0, 0, 40, 44)
        g = cairo.RadialGradient(-14, -16, 4, 0, 0, 60)
        g.add_color_stop_rgba(0, 1, 0.55, 0.5, 1); g.add_color_stop_rgba(0.5, 0.86, 0.17, 0.2, 1); g.add_color_stop_rgba(1, 0.55, 0.06, 0.1, 1)
    else:
        ellipse(c, 0, 0, 35, 47)
        c0 = (lerp(0.86, 0.62, roast), lerp(0.82, 0.38, roast), lerp(0.62, 0.2, roast))
        c1 = (lerp(0.66, 0.36, roast), lerp(0.62, 0.2, roast), lerp(0.44, 0.1, roast))
        g = cairo.RadialGradient(-12, -16, 4, 0, 0, 62)
        g.add_color_stop_rgba(0, min(1, c0[0] + 0.12), min(1, c0[1] + 0.12), min(1, c0[2] + 0.12), 1)
        g.add_color_stop_rgba(0.55, *c0, 1); g.add_color_stop_rgba(1, *c1, 1)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(*ink); c.set_line_width(3.2); c.stroke()
    if stage != 'cherry':
        # rãnh giữa hạt cà phê (chạy dọc phía sau mặt, lệch phải)
        c.move_to(22, -40); c.curve_to(30, -18, 18, 16, 26, 38)
        c.set_source_rgba(0.25, 0.14, 0.06, 0.55); c.set_line_width(3.5); c.stroke()
    ellipse(c, -16, -20, 5, 9); c.set_source_rgba(1, 1, 1, 0.75); c.fill()
    # mầm lá trên đầu
    c.move_to(0, -44); c.curve_to(-2, -54, 2, -58, 0, -62)
    c.set_source_rgba(*rgb('#3f7a2a')); c.set_line_width(3.5); c.stroke()
    c.move_to(0, -60); c.curve_to(10, -78, 32, -74, 34, -66); c.curve_to(24, -58, 10, -56, 0, -60)
    c.set_source_rgba(*rgb('#5fae3e')); c.fill_preserve(); c.set_source_rgba(*rgb('#2f5a1e')); c.set_line_width(2); c.stroke()
    face(c, eyes=eyes, smile=smile, look=look, mouth=mouth, brows=brows, star=star, ex=13, ey=-6, cx=22, cy=8, my=10,
         cheek=0.4 if stage == 'cherry' else 0.55)
    if shades:
        for sx in (-13, 13):
            rrect(c, sx - 11, -13, 22, 13, 5); c.set_source_rgba(0.1, 0.1, 0.12, 1); c.fill()
            c.move_to(sx - 7, -10); c.line_to(sx - 2, -10); c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(2); c.stroke()
        c.move_to(-2, -8); c.line_to(2, -8); c.set_source_rgba(0.1, 0.1, 0.12, 1); c.set_line_width(3); c.stroke()
    c.restore()

def bean_small(c, x, y, r, ang, roast):
    c.save(); c.translate(x, y); c.rotate(ang)
    ellipse(c, 0, 0, r * 0.75, r)
    c.set_source_rgba(lerp(0.84, 0.45, roast), lerp(0.79, 0.26, roast), lerp(0.58, 0.12, roast), 1); c.fill_preserve()
    c.set_source_rgba(0.3, 0.18, 0.08, 0.6); c.set_line_width(max(1, r * 0.1)); c.stroke()
    c.move_to(0, -r * 0.8); c.curve_to(r * 0.2, -r * 0.3, -r * 0.2, r * 0.3, 0, r * 0.8)
    c.set_source_rgba(0.25, 0.14, 0.06, 0.6); c.set_line_width(max(1, r * 0.09)); c.stroke()
    c.restore()

def leaf(c, x, y, L, ang, col='#4f8f35'):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.move_to(0, 0); c.curve_to(L * 0.3, -L * 0.28, L * 0.75, -L * 0.25, L, 0)
    c.curve_to(L * 0.75, L * 0.25, L * 0.3, L * 0.28, 0, 0)
    c.set_source_rgba(*rgb(col)); c.fill_preserve()
    c.set_source_rgba(*rgb('#2f5a1e')); c.set_line_width(2.5); c.stroke()
    c.move_to(0, 0); c.line_to(L * 0.92, 0); c.set_source_rgba(0.85, 0.95, 0.7, 0.6); c.set_line_width(2); c.stroke()
    c.restore()

def gui(c, cx, top, w, h, part='front'):
    """Gùi Tây Nguyên: miệng rộng, đáy hẹp, đan nan."""
    if part == 'back':
        ellipse(c, cx, top, w / 2, w * 0.13); c.set_source_rgba(*rgb('#5a3a1c')); c.fill()
        return
    c.save()
    c.move_to(cx - w / 2, top); c.line_to(cx - w * 0.26, top + h); c.line_to(cx + w * 0.26, top + h); c.line_to(cx + w / 2, top)
    c.curve_to(cx + w * 0.3, top + w * 0.13, cx - w * 0.3, top + w * 0.13, cx - w / 2, top); c.close_path()
    c.set_source_rgba(*rgb('#c9914f')); c.fill_preserve()
    c.save(); c.clip()
    for i in range(16):
        yy = top + i * h / 14
        c.move_to(cx - w, yy); c.curve_to(cx - w * 0.2, yy + 18, cx + w * 0.2, yy + 18, cx + w, yy)
        c.set_source_rgba(*rgb('#8f5c2c', 0.7)); c.set_line_width(5); c.stroke()
    for i in range(-10, 11):
        c.move_to(cx + i * w * 0.05, top - 5); c.line_to(cx + i * w * 0.026, top + h + 5)
        c.set_source_rgba(*rgb('#e5b574', 0.5)); c.set_line_width(4); c.stroke()
    # hoa văn đỏ đen thổ cẩm
    for yy in (top + h * 0.35, top + h * 0.62):
        c.rectangle(cx - w, yy, 2 * w, 14); c.set_source_rgba(*rgb('#a8322d', 0.85)); c.fill()
        c.rectangle(cx - w, yy + 14, 2 * w, 6); c.set_source_rgba(0.15, 0.1, 0.08, 0.8); c.fill()
    c.restore()
    c.set_source_rgba(*rgb('#5a3a1c')); c.set_line_width(5); c.stroke()
    c.move_to(cx - w / 2, top); c.curve_to(cx - w * 0.3, top + w * 0.13, cx + w * 0.3, top + w * 0.13, cx + w / 2, top)
    c.set_source_rgba(*rgb('#8a5a2a')); c.set_line_width(14); c.stroke()
    c.restore()

def sun_face(c, x, y, r, t):
    c.save(); c.translate(x, y)
    for i in range(12):
        a = i * math.pi / 6 + t * 0.6
        c.move_to(math.cos(a) * r * 1.15, math.sin(a) * r * 1.15)
        c.line_to(math.cos(a) * r * (1.5 + 0.08 * math.sin(t * 6 + i)), math.sin(a) * r * (1.5 + 0.08 * math.sin(t * 6 + i)))
        c.set_source_rgba(1, 0.8, 0.25, 0.9); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    ellipse(c, 0, 0, r, r); c.set_source_rgba(*rgb('#ffcc3d')); c.fill_preserve()
    c.set_source_rgba(*rgb('#e09a1c')); c.set_line_width(5); c.stroke()
    c.scale(r / 50, r / 50)
    face(c, eyes=-1, smile=1.0, mouth='wide', ex=15, ey=-6, cx=26, cy=8, my=10, cheek=0.7)
    c.restore()

# ================================================================ backgrounds
def hill_bg(c):
    g = cairo.LinearGradient(0, 0, 0, 900)
    g.add_color_stop_rgba(0, *rgb('#8fd0f2')); g.add_color_stop_rgba(1, *rgb('#e9f6ec'))
    c.set_source(g); c.paint()
    r = random.Random(4)
    for i in range(5):
        x, y = r.uniform(0, W), r.uniform(150, 520)
        for j in range(6):
            ellipse(c, x + j * 55 - 140, y + r.uniform(-18, 18), 85, 40); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    # núi xa
    c.move_to(0, 820)
    for i in range(12):
        c.line_to(i * 100 + 50, 700 + 60 * math.sin(i * 1.3)); c.line_to(i * 100 + 100, 780)
    c.line_to(W, 900); c.line_to(0, 900); c.close_path(); c.set_source_rgba(*rgb('#8fb3c7')); c.fill()
    # đồi xanh nhiều lớp
    for k, (y0, col) in enumerate(((860, '#9cc76a'), (980, '#7fb04f'), (1120, '#6a9c3f'))):
        c.move_to(0, y0)
        for i in range(0, W + 100, 60):
            c.line_to(i, y0 - 50 * math.sin(i / 230 + k * 1.7) - 20 * math.sin(i / 90 + k))
        c.line_to(W, H); c.line_to(0, H); c.close_path(); c.set_source_rgba(*rgb(col)); c.fill()
        # hàng cà phê trên đồi
        for i in range(0, W + 60, 70 - k * 8):
            yy = y0 - 50 * math.sin(i / 230 + k * 1.7) - 20 * math.sin(i / 90 + k) + 25 + k * 10
            ellipse(c, i, yy, 30 + k * 10, 22 + k * 8); c.set_source_rgba(*rgb('#2f6a2a', 0.9)); c.fill()
            for q in range(2 + k):
                ellipse(c, i + r.uniform(-20, 20), yy + r.uniform(-10, 10), 4 + k, 4 + k); c.set_source_rgba(0.85, 0.15, 0.15, 0.9); c.fill()
    # lối đất đỏ bazan
    c.move_to(420, 1920); c.curve_to(470, 1600, 620, 1400, 560, 1150); c.line_to(600, 1150)
    c.curve_to(700, 1400, 640, 1650, 760, 1920); c.close_path(); c.set_source_rgba(*rgb('#b9583a')); c.fill()
    g = cairo.LinearGradient(0, 820, 0, 960)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.5); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.rectangle(0, 820, W, 140); c.set_source(g); c.fill()

def yard_bg(c):
    g = cairo.LinearGradient(0, 0, 0, 900)
    g.add_color_stop_rgba(0, *rgb('#7cc6f0')); g.add_color_stop_rgba(1, *rgb('#f3f6e8'))
    c.set_source(g); c.paint()
    for k, (y0, col) in enumerate(((840, '#9cc76a'), (920, '#7fb04f'))):
        c.move_to(0, y0)
        for i in range(0, W + 100, 60):
            c.line_to(i, y0 - 40 * math.sin(i / 200 + k * 2))
        c.line_to(W, 1100); c.line_to(0, 1100); c.close_path(); c.set_source_rgba(*rgb(col)); c.fill()
    # nhà rông
    c.move_to(150, 900); c.line_to(250, 560); c.line_to(350, 900); c.close_path(); c.set_source_rgba(*rgb('#7a4b2a')); c.fill()
    for i in range(8):
        c.move_to(170 + i * 22, 880 - i * 4); c.line_to(250, 580); c.set_source_rgba(*rgb('#a0703f', 0.6)); c.set_line_width(3); c.stroke()
    c.rectangle(190, 900, 120, 70); c.set_source_rgba(*rgb('#8a5a33')); c.fill()
    for i in range(4):
        c.rectangle(195 + i * 36, 970, 10, 60); c.set_source_rgba(*rgb('#5a3a1c')); c.fill()
    # sân phơi xi măng
    c.move_to(0, 1030); c.line_to(W, 1000); c.line_to(W, H); c.line_to(0, H); c.close_path()
    c.set_source_rgba(*rgb('#e6dccb')); c.fill()
    r = random.Random(7)
    for i in range(900):
        f = r.random() ** 0.7
        y = lerp(1040, H, f); x = r.uniform(-20, W + 20)
        bean_small(c, x, y, lerp(5, 16, f), r.uniform(0, 6.28), 0.12 + r.uniform(-0.05, 0.08))

def roast_bg(c):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *rgb('#5b3a29')); g.add_color_stop_rgba(0.6, *rgb('#8c5634')); g.add_color_stop_rgba(1, *rgb('#3d261a'))
    c.set_source(g); c.paint()
    for i in range(10):
        c.rectangle(0, 160 + i * 110, W, 6); c.set_source_rgba(0, 0, 0, 0.12); c.fill()
    # quầy bếp
    c.rectangle(0, 1200, W, 60); c.set_source_rgba(*rgb('#a46c3f')); c.fill()
    # bếp lò
    rrect(c, 240, 1420, 600, 420, 30); c.set_source_rgba(*rgb('#6b6560')); c.fill()
    rrect(c, 330, 1560, 420, 220, 20); c.set_source_rgba(0.15, 0.08, 0.05, 1); c.fill()
    g = cairo.RadialGradient(540, 1250, 50, 540, 1250, 700)
    g.add_color_stop_rgba(0, 1, 0.6, 0.2, 0.35); g.add_color_stop_rgba(1, 1, 0.5, 0.1, 0)
    c.set_source(g); c.paint()

def cafe_bg(c):
    c.set_source_rgba(*rgb('#fbe7cf')); c.paint()
    g = cairo.RadialGradient(800, 400, 30, 800, 400, 1000)
    g.add_color_stop_rgba(0, 1, 0.98, 0.88, 0.9); g.add_color_stop_rgba(1, 1, 0.95, 0.85, 0)
    c.set_source(g); c.paint()
    for i in range(6):
        c.rectangle(0, 120 + i * 160, W, 80); c.set_source_rgba(*rgb('#f4d7b4', 0.5)); c.fill()
    # bàn gỗ
    c.rectangle(0, 1460, W, H - 1460); c.set_source_rgba(*rgb('#a8693c')); c.fill()
    for i in range(8):
        y = 1490 + i * 60
        c.move_to(0, y); c.curve_to(300, y + 10, 700, y - 10, W, y + 6)
        c.set_source_rgba(*rgb('#7d4a26', 0.45)); c.set_line_width(4); c.stroke()
    c.rectangle(0, 1450, W, 22); c.set_source_rgba(*rgb('#8a5530')); c.fill()

def end_bg(c):
    g = cairo.RadialGradient(540, 1000, 100, 540, 1000, 1200)
    g.add_color_stop_rgba(0, *rgb('#fff3dc')); g.add_color_stop_rgba(1, *rgb('#f3cf9b'))
    c.set_source(g); c.paint()
    for i in range(14):
        a = i * math.pi / 7
        c.move_to(540, 1050); c.line_to(540 + math.cos(a) * 1600, 1050 + math.sin(a) * 1600)
        c.line_to(540 + math.cos(a + 0.12) * 1600, 1050 + math.sin(a + 0.12) * 1600); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.22); c.fill()

BG = {}
def bgs(name, fn):
    if name not in BG:
        BG[name] = make_bg(fn)
    return BG[name]

# ================================================================ glass with phin
def glass_back(c, cx, base, h, coffee_h, t):
    w = 300
    # cốc
    c.save()
    c.move_to(cx - w / 2, base - h); c.line_to(cx - w * 0.42, base); c.line_to(cx + w * 0.42, base); c.line_to(cx + w / 2, base - h); c.close_path()
    c.set_source_rgba(0.85, 0.93, 0.97, 0.45); c.fill_preserve()
    c.save(); c.clip()
    c.rectangle(cx - w, base - 95, 2 * w, 95); c.set_source_rgba(*rgb('#f4e3b5')); c.fill()
    if coffee_h > 0:
        g = cairo.LinearGradient(0, base - 95 - coffee_h, 0, base - 95)
        g.add_color_stop_rgba(0, *rgb('#5a3216')); g.add_color_stop_rgba(1, *rgb('#3a1d0b'))
        c.rectangle(cx - w, base - 95 - coffee_h, 2 * w, coffee_h); c.set_source(g); c.fill()
        c.rectangle(cx - w, base - 110, 2 * w, 30); c.set_source_rgba(0.75, 0.55, 0.35, 0.6); c.fill()
    # đá viên
    for i, (ox, oy) in enumerate(((-60, 160), (50, 210), (-10, 260), (70, 120))):
        yy = base - oy + 6 * math.sin(t * 2 + i)
        c.save(); c.translate(cx + ox, yy); c.rotate(0.3 * i + 0.1 * math.sin(t + i))
        rrect(c, -38, -38, 76, 76, 14); c.set_source_rgba(1, 1, 1, 0.45); c.fill_preserve()
        c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(3); c.stroke()
        c.restore()
    c.restore()
    c.move_to(cx - w / 2, base - h); c.line_to(cx - w * 0.42, base); c.line_to(cx + w * 0.42, base); c.line_to(cx + w / 2, base - h)
    c.set_source_rgba(0.55, 0.7, 0.8, 0.9); c.set_line_width(5); c.stroke()
    c.move_to(cx - w / 2 + 25, base - h + 30); c.line_to(cx - w * 0.42 + 22, base - 30)
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(10); c.stroke()
    c.restore()

def phin(c, cx, top):
    c.save()
    ellipse(c, cx, top + 150, 190, 22); c.set_source_rgba(*rgb('#b9bfc6')); c.fill_preserve()
    c.set_source_rgba(*rgb('#6f767d')); c.set_line_width(4); c.stroke()
    g = cairo.LinearGradient(cx - 110, 0, cx + 110, 0)
    g.add_color_stop_rgba(0, *rgb('#9aa1a8')); g.add_color_stop_rgba(0.4, *rgb('#eef1f4')); g.add_color_stop_rgba(1, *rgb('#8a9097'))
    c.move_to(cx - 110, top); c.line_to(cx - 95, top + 150); c.line_to(cx + 95, top + 150); c.line_to(cx + 110, top); c.close_path()
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*rgb('#6f767d')); c.set_line_width(4); c.stroke()
    ellipse(c, cx, top, 118, 22); c.set_source_rgba(*rgb('#d5dade')); c.fill_preserve()
    c.set_source_rgba(*rgb('#6f767d')); c.stroke()
    c.restore()

# ================================================================ scenes
def scene1(c, t, dur=4.5):
    z = lerp(1.0, 1.06, t / dur) + punch(t, 0.85, 0.06) + punch(t, 1.7, 0.09)
    with Cam(c, z, 600, 1000, shake_at(t, 1.7, 16), t):
        c.set_source_surface(bgs('hill', hill_bg)); c.paint()
        sw = 10 * math.sin(t * 1.4)
        # cành cà phê
        c.move_to(-30, 640); c.curve_to(200, 600 + sw, 450, 700 + sw, 720, 760 + sw)
        c.set_source_rgba(*rgb('#6b4a2e')); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for i, (lx, ly, a) in enumerate(((80, 620, -0.6), (180, 610, 0.5), (300, 640, -0.5), (420, 680, 0.6), (560, 720, -0.4), (650, 745, 0.5))):
            leaf(c, lx, ly + sw * (lx / 700), 170, a + 0.05 * math.sin(t * 2 + i) + (math.pi if i % 2 else 0) * 0)
            leaf(c, lx + 20, ly + 10 + sw * (lx / 700), 150, a + 2.6 + 0.05 * math.sin(t * 2 + i))
        for q in range(6):
            ellipse(c, 380 + q * 26, 712 + sw * 0.6 + (q % 2) * 18, 20, 22); c.set_source_rgba(*rgb('#c8262e')); c.fill()
        # quả cà phê nhân vật, treo trên cuống
        hx, hy = 600 + sw * 0.9 + 12 * math.sin(t * 1.8), 935
        c.move_to(600 + sw * 0.9, 740 + sw); c.line_to(hx, hy - 120)
        c.set_source_rgba(*rgb('#3f7a2a')); c.set_line_width(7); c.stroke()
        awake = t > 1.7
        caphe(c, hx, hy, 230, stage='cherry', rot=0.12 * math.sin(t * 1.8), legs=True,
              eyes=1 if awake else 0.1, mouth='o' if awake else ('yawn' if 0.15 < t < 0.7 else None),
              brows='up' if awake else None, smile=0.3, arm_up=0.6 if awake else 0)
        if not awake:
            zzz(c, hx + 120, hy - 140, t)
        # Hạt Gạo bật lên
        if t > 0.75:
            p = back((t - 0.75) / 0.35, 2.2)
            grain(c, 830, 1330 - 260 * p + hop(t - 0.75, 0.45, 20), 230, eyes=1, smile=1.0, mouth='wide', arm_up=1.0,
                  squash=squash_from_hop(t - 0.75, 0.45, 0.1))
    title_text(c, 'HẠT GẠO #2', ease(t / 0.25), 300, 60, col='#a0521f')
    caption_pop(c, 'Hạt Cà Phê này… buồn ngủ muốn xỉu!', t, 0.02, dur - 0.35, y=440)
    pop_text(c, 'DẬY ĐI BẠN ƠI!', 420, 1320, t, 0.9, hold=1.2, size=62, col='#ffffff', stroke='#6b3410', bg='#ffe14d')
    dip(c, t, dur, fin=0.01, fout=0.2)

def scene2(c, t, dur=4.5):
    sh = 18 if t < 0.6 else shake_at(t, 1.6, 20)
    with Cam(c, 1.0 + punch(t, 1.6, 0.07), 540, 1300, sh, t):
        c.set_source_surface(bgs('hill', hill_bg)); c.paint()
        sw = (40 if t < 0.6 else 8) * math.sin(t * 20 if t < 0.6 else t * 1.4)
        c.move_to(-30, 640); c.curve_to(200, 600 + sw, 450, 700 + sw, 720, 760 + sw)
        c.set_source_rgba(*rgb('#6b4a2e')); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for i, (lx, ly, a) in enumerate(((80, 620, -0.6), (180, 610, 0.5), (300, 640, -0.5), (420, 680, 0.6), (560, 720, -0.4), (650, 745, 0.5))):
            leaf(c, lx, ly + sw * (lx / 700), 170, a + 0.1 * math.sin(t * 9 + i))
            leaf(c, lx + 20, ly + 10 + sw * (lx / 700), 150, a + 2.6 + 0.1 * math.sin(t * 9 + i))
        gx, gtop = 420, 1430
        gui(c, gx, gtop, 360, 360, 'back')
        p = (t - 0.6) / 1.0
        def draw_at(cc, x, y, r):
            caphe(cc, x, y, 200, stage='cherry', rot=r, eyes=-1, mouth='wide', arm_up=1.0)
        if t < 0.6:
            caphe(c, 600 + sw * 0.9, 935, 230, stage='cherry', rot=0.25 * math.sin(t * 20), eyes=1, mouth='o', brows='up', arm_up=1.0)
        elif p < 1:
            pos = lambda q: (lerp(600, gx, q), lerp(935, gtop - 60, q) - math.sin(q * math.pi) * 260, q * 2 * math.pi)
            hist = [pos(max(0, p - k * 0.06)) for k in (4, 3, 2, 1)]
            trail(c, draw_at, hist, alpha=0.25)
            x, y, r = pos(p)
            speed_lines(c, x, y, math.atan2(gtop - 935, gx - 600) + 0.6, t=t)
            draw_at(c, x, y, r)
        else:
            q = t - 1.6
            pk = back(min(1, (q - 0.5) / 0.35)) if q > 0.5 else 0
            caphe(c, gx, gtop - 20 - 120 * pk + hop(max(0, q - 0.9), 0.5, 18), 200, stage='cherry',
                  eyes=0.1 if q < 0.5 else 1, mouth='o' if q < 0.9 else 'wide', smile=1.0, arm_up=1.0 if q > 0.9 else 0,
                  squash=squash_from_hop(max(0, q - 0.9), 0.5, 0.1))
        gui(c, gx, gtop, 360, 360, 'front')
        dust(c, gx, gtop + 360, t, 1.6, dur=0.7, size=44, r0=110, col=(0.8, 0.5, 0.36))
        # Hạt Gạo nhảy theo bên cạnh
        grain(c, 820, 1520 - hop(t, 0.5, 70), 210, eyes=1, smile=1.0, mouth='wide', wave=t * 8, squash=squash_from_hop(t, 0.5, 0.14))
    caption_pop(c, 'Hái từ đồi cà phê\nTây Nguyên…', t, 0.15, dur - 0.35, y=440)
    pop_text(c, 'BỊCH!', 250, 1180, t, 1.6, hold=0.6, size=100, col='#ffffff', stroke='#8a4317', bg='#ffd166')
    dip(c, t, dur, fin=0.2, fout=0.2)

def scene3(c, t, dur=5.0):
    with Cam(c, 1.0 + punch(t, 1.2, 0.04) + punch(t, 2.4, 0.04) + punch(t, 3.6, 0.04), 540, 1300, 0, t):
        c.set_source_surface(bgs('yard', yard_bg)); c.paint()
        sun_face(c, 880, 215, 90, t)
        # Cà Phê nằm phơi nắng, lật mình mỗi 1.2 giây
        k = int(t / 1.2); ph = (t % 1.2) / 1.2
        flip = ease(ph / 0.25)
        base = 1.45 if k % 2 == 0 else -1.45
        nxt = -base
        rot = lerp(base, nxt, flip) if t > 1.2 else base
        jump = math.sin(min(1, ph / 0.25) * math.pi) * 90 if t > 1.2 else 0
        caphe(c, 520, 1330 - jump, 240, stage='bean', roast=0.12, rot=rot, eyes=-1, smile=1.0, shades=True, legs=True,
              squash=1 - 0.12 * math.sin(min(1, ph / 0.25) * math.pi) if t > 1.2 else 1)
        sweat(c, 640, 1190 - jump, 16 + 4 * math.sin(t * 6))
        # Hạt Gạo quạt bằng lá
        gx, gy = 830, 1380 - hop(t, 0.6, 14)
        grain(c, gx, gy, 200, eyes=1, smile=1.0, arm_up=0.2, look=-1)
        la = -0.9 + 0.7 * math.sin(t * 9)
        leaf(c, gx - 60, gy + 10, 200, math.pi + la, col='#5fae3e')
    caption_pop(c, '…phơi nắng cho khô giòn…', t, 0.15, dur - 0.35, y=440)
    pop_text(c, 'NẮNG QUÁ TRỜI!', 480, 760, t, 2.5, hold=0.9, size=56, col='#ffffff', stroke='#6b3410', bg='#ffe680')
    dip(c, t, dur, fin=0.2, fout=0.2)

FLAME = random.Random(2)
def scene4(c, t, dur=6.0):
    roast = ease(t / 4.6)
    sh = 5 + shake_at(t, 3.8, 22) + shake_at(t, 1.0, 10) + shake_at(t, 2.2, 12)
    with Cam(c, 1.0 + punch(t, 3.8, 0.1) + punch(t, 1.0, 0.04) + punch(t, 2.2, 0.05), 540, 1250, sh, t):
        c.set_source_surface(bgs('roast', roast_bg)); c.paint()
        # lửa
        for i in range(9):
            fx_ = 360 + i * 45; fh = 130 + 50 * math.sin(t * 13 + i * 2.1)
            c.move_to(fx_ - 30, 1600); c.curve_to(fx_ - 30, 1600 - fh * 0.6, fx_ + 8 * math.sin(t * 9 + i), 1600 - fh, fx_ + 2, 1600 - fh)
            c.curve_to(fx_ + 30, 1600 - fh * 0.5, fx_ + 30, 1600, fx_ - 30, 1600)
            c.set_source_rgba(1, 0.45 + 0.2 * (i % 2), 0.1, 0.9); c.fill()
        # chảo gang
        ellipse(c, 540, 1440, 380, 70); c.set_source_rgba(0.12, 0.1, 0.1, 1); c.fill()
        c.move_to(160, 1440); c.curve_to(200, 1540, 880, 1540, 920, 1440); c.close_path(); c.set_source_rgba(0.2, 0.18, 0.18, 1); c.fill()
        rrect(c, 900, 1420, 200, 34, 14); c.set_source_rgba(0.15, 0.12, 0.1, 1); c.fill()
        r = random.Random(3)
        for i in range(40):
            per = r.uniform(0.35, 0.6); off = r.random()
            hy = hop(t + off, per, r.uniform(20, 120))
            bean_small(c, 540 + r.uniform(-320, 320), 1440 + r.uniform(-30, 30) - hy, 16, r.uniform(0, 6) + t * r.uniform(-6, 6), roast)
        # hương thơm bốc lên
        for i in range(5):
            ph = (t * 0.5 + i / 5) % 1
            x0 = 300 + i * 120
            c.move_to(x0, 1380 - ph * 500)
            for kk in range(1, 6):
                c.line_to(x0 + 30 * math.sin(kk + t * 3 + i), 1380 - ph * 500 - kk * 40)
            c.set_source_rgba(0.95, 0.85, 0.7, 0.5 * math.sin(ph * math.pi)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        # Cà Phê nhảy như bắp rang
        per = 0.55
        hy = hop(t, per, 420)
        ang = math.pi / 2 if math.cos(math.pi * t / per) > 0 else -math.pi / 2
        if hy > 150:
            speed_lines(c, 540, 1300 - hy, -math.pi / 2 if math.cos(math.pi * t / per) > 0 else math.pi / 2, n=5, length=120, spread=140, t=t, a=0.5)
        caphe(c, 540, 1330 - hy, 220, stage='bean', roast=roast, rot=0.3 * math.sin(t * 7), eyes=1, mouth='o' if t < 3.8 else 'wide',
              brows='up', arm_up=1.0, squash=squash_from_hop(t, per, 0.2))
        sweat(c, 650, 1200 - hy, 14)
        # Hạt Gạo đứng trên quầy, há hốc
        grain(c, 900, 1140 - hop(t, 0.4, 10), 170, eyes=1, mouth='o', brows='up', arm_up=1.0, look=-1)
    caption_pop(c, '…rang lên thơm lừng…', t, 0.15, dur - 0.35, y=440)
    pop_text(c, 'NÓNG!', 260, 900, t, 1.0, hold=0.7, size=90, col='#ffffff', stroke='#d6402b', bg='#ffb347', rot=-0.15)
    pop_text(c, 'NÓNG!!', 800, 820, t, 2.2, hold=0.7, size=100, col='#ffffff', stroke='#d6402b', bg='#ffb347', rot=0.12)
    pop_text(c, 'TÁCH!', 540, 760, t, 3.8, hold=1.0, size=130, col='#ffffff', stroke='#5a2d0c', bg='#ffe14d', rot=-0.05)
    dip(c, t, dur, fin=0.2, fout=0.2)

def scene5(c, t, dur=6.5):
    wake = 3.3
    with Cam(c, 1.0 + punch(t, wake + 0.1, 0.1), 540, 1300, shake_at(t, wake + 0.1, 14), t):
        c.set_source_surface(bgs('cafe', cafe_bg)); c.paint()
        cx, base = 540, 1750
        coffee_h = 230 * ease(t / 3.2)
        glass_back(c, cx, base, 520, coffee_h, t)
        phin(c, cx, 1150)
        # giọt cà phê
        for i in range(8):
            ph = (t * 2.5 + i / 8) % 1
            if t < 3.2:
                dy = 1300 + ph * (base - 95 - coffee_h - 1300)
                ellipse(c, cx, dy, 9, 13); c.set_source_rgba(*rgb('#3a1d0b', 0.95)); c.fill()
        if t < wake:
            caphe(c, cx, 1055 + 3 * math.sin(t * 2), 190, stage='bean', roast=1.0, eyes=0.45, smile=0.3, legs=True)
            zzz(c, cx + 100, 910, t, a=0.8)
        else:
            q = t - wake
            up = back(min(1, q / 0.45), 2.4)
            caphe(c, cx, 1055 - 120 * up + hop(max(0, q - 0.5), 0.45, 30), 230, stage='bean', roast=1.0, star=True, mouth='wide',
                  arm_up=1.0, rot=0.15 * math.sin(q * 10), squash=squash_from_hop(max(0, q - 0.5), 0.45, 0.12))
        gx = 210
        grain(c, gx, 1450 - hop(t, 0.5, 40 if t > wake else 12), 190, eyes=-1 if t > wake else 1,
              mouth='wide' if t > wake else None, smile=1.0, arm_up=1.0 if t > wake else 0, wave=t * 7 if t < wake else 0,
              squash=squash_from_hop(t, 0.5, 0.1))
        confetti(c, t, wake + 0.1, cx=540, cy=950, n=80, spread=750, seed=4)
    caption_pop(c, '…để thành ly cà phê sữa đá!', t, 0.15, dur - 0.35, y=440)
    pop_text(c, 'TỈNH RỒI!!!', 540, 700, t, wake + 0.1, hold=2.6, size=104, col='#ffe14d', stroke='#7a3e14')
    dip(c, t, dur, fin=0.2, fout=0.25)

def scene6(c, t, dur=5.0):
    c.set_source_surface(bgs('end', end_bg)); c.paint()
    # hai bạn nhảy múa luân phiên
    grain(c, 330, 1180 - hop(t, 0.5, 60), 200, eyes=-1, mouth='wide', arm_up=1.0 if int(t / 0.5) % 2 else 0.3,
          rot=0.15 * math.sin(t * 6.28), squash=squash_from_hop(t, 0.5, 0.14))
    caphe(c, 750, 1180 - hop(t + 0.25, 0.5, 60), 210, stage='bean', roast=1.0, star=True, mouth='wide',
          arm_up=1.0 if int(t / 0.5) % 2 == 0 else 0.3, rot=-0.15 * math.sin(t * 6.28), squash=squash_from_hop(t + 0.25, 0.5, 0.14))
    confetti(c, t, 0.1, cx=540, cy=700, n=70, spread=700, seed=9, dur=3.5)
    s1 = back((t - 0.2) / 0.35); s2 = back((t - 0.4) / 0.35)
    for txt, y, s in (('Bạn uống cà phê', 560, s1), ('đen hay sữa đá?', 665, s2)):
        if s > 0.01:
            c.save(); c.translate(540, y); c.scale(s, s); c.translate(-540, -y)
            title_text(c, txt, 1, y, 78, col='#8a4317'); c.restore()
    title_text(c, 'Bình luận cho Hạt Gạo biết nha!', ease((t - 1.1) / 0.4), 1430, 46, col='#5a3a1c')
    title_text(c, 'Theo dõi để xem tập sau!', ease((t - 1.4) / 0.4), 1505, 42, col='#5a3a1c')
    dip(c, t, dur, fin=0.2, fout=0.5)

SCENES = [(scene1, 4.5), (scene2, 4.5), (scene3, 5.0), (scene4, 6.0), (scene5, 6.5), (scene6, 5.0)]
_o = [0, 4.5, 9.0, 14.0, 20.0, 26.5]   # thời điểm bắt đầu mỗi cảnh
SFX = [(0.0, 'snore'), (0.75, 'slide'), (0.9, 'pop'), (1.7, 'boing'),
       (_o[1] + 0.05, 'whoosh'), (_o[1] + 0.6, 'pop'), (_o[1] + 0.7, 'slide'), (_o[1] + 1.6, 'thud'), (_o[1] + 1.62, 'boing', 0.7),
       (_o[2] + 0.05, 'whoosh'), (_o[2] + 1.2, 'whoosh', 0.7), (_o[2] + 2.4, 'whoosh', 0.7), (_o[2] + 2.5, 'pop'), (_o[2] + 3.6, 'whoosh', 0.7),
       (_o[3] + 0.05, 'sizzle'), (_o[3] + 1.0, 'pop'), (_o[3] + 2.0, 'sizzle'), (_o[3] + 2.2, 'pop'), (_o[3] + 3.8, 'crack', 1.3), (_o[3] + 3.82, 'thud'),
       (_o[4] + 0.6, 'plink', 0.6), (_o[4] + 1.0, 'plink', 0.6), (_o[4] + 1.4, 'plink', 0.6), (_o[4] + 1.9, 'clink'), (_o[4] + 2.4, 'plink', 0.6),
       (_o[4] + 3.25, 'slide'), (_o[4] + 3.4, 'fanfare'), (_o[4] + 3.45, 'cheer', 0.7),
       (_o[5] + 0.15, 'pop'), (_o[5] + 0.4, 'pop'), (_o[5] + 1.2, 'ding')]
