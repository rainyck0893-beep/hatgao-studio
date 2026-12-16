import math, random
import cairocffi as cairo
from core import *

# ================================================================ bowl & girl
def draw_rice_heap(c, cx, cy, w, seed=3):
    hh = w * 0.30
    c.save()
    c.move_to(cx - w * 0.5, cy)
    c.curve_to(cx - w * 0.46, cy - hh * 1.1, cx + w * 0.46, cy - hh * 1.1, cx + w * 0.5, cy)
    c.close_path()
    g = cairo.RadialGradient(cx - w * 0.1, cy - hh * 0.7, 5, cx, cy - hh * 0.3, w * 0.6)
    g.add_color_stop_rgba(0, 1, 1, 1, 1)
    g.add_color_stop_rgba(1, 0.9, 0.88, 0.82, 1)
    c.set_source(g); c.fill()
    r = random.Random(seed)
    for i in range(int(w * 0.55)):
        u = r.uniform(-0.47, 0.47)
        top = cy - hh * 0.82 * (1 - (u / 0.5) ** 2)
        y = r.uniform(top, cy - 4)
        small_grain(c, cx + u * w, y, w * 0.018, r.uniform(-1.5, 1.5), col=(1, 1, 1), a=0.95)
    c.restore()

def draw_bowl(c, cx, cy, w):
    """cy = rim line"""
    h = w * 0.48
    c.save()
    # inner rim back
    ellipse(c, cx, cy, w * 0.5, w * 0.07)
    c.set_source_rgba(*rgb('#e9e4da')); c.fill()
    c.restore()

def draw_bowl_front(c, cx, cy, w):
    h = w * 0.48
    c.save()
    c.move_to(cx - w * 0.5, cy)
    c.curve_to(cx - w * 0.47, cy + h * 0.75, cx - w * 0.22, cy + h * 0.95, cx - w * 0.16, cy + h)
    c.line_to(cx + w * 0.16, cy + h)
    c.curve_to(cx + w * 0.22, cy + h * 0.95, cx + w * 0.47, cy + h * 0.75, cx + w * 0.5, cy)
    c.curve_to(cx + w * 0.3, cy + w * 0.07, cx - w * 0.3, cy + w * 0.07, cx - w * 0.5, cy)
    c.close_path()
    g = cairo.LinearGradient(cx - w * 0.5, 0, cx + w * 0.5, 0)
    g.add_color_stop_rgba(0, *rgb('#d9dde6'))
    g.add_color_stop_rgba(0.35, *rgb('#ffffff'))
    g.add_color_stop_rgba(1, *rgb('#c9cfdb'))
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(*rgb('#5d6f99', 0.8)); c.set_line_width(w * 0.006); c.stroke()
    # blue bands
    for off, lw in ((0.09, 0.016), (0.13, 0.006), (0.80, 0.012)):
        yy = cy + h * off + (w * 0.05 if off < 0.5 else 0)
        half = w * 0.5 * (1 - (off ** 1.6) * 0.62)
        c.move_to(cx - half + w * 0.01, yy)
        c.curve_to(cx - half * 0.5, yy + w * 0.05 * (1 - off), cx + half * 0.5, yy + w * 0.05 * (1 - off), cx + half - w * 0.01, yy)
        c.set_source_rgba(*rgb('#2f5aa8', 0.9)); c.set_line_width(w * lw); c.stroke()
    # simple flower motif
    for k in (-1, 0, 1):
        fx, fy = cx + k * w * 0.2, cy + h * 0.46 + abs(k) * -h * 0.04
        for p in range(5):
            a = p * 2 * math.pi / 5
            ellipse(c, fx + math.cos(a) * w * 0.022, fy + math.sin(a) * w * 0.022, w * 0.016, w * 0.016)
            c.set_source_rgba(*rgb('#3a64b0', 0.85)); c.fill()
        ellipse(c, fx, fy, w * 0.01, w * 0.01); c.set_source_rgba(1, 1, 1, 1); c.fill()
    # foot
    rrect(c, cx - w * 0.17, cy + h - 2, w * 0.34, w * 0.05, w * 0.015)
    c.set_source_rgba(*rgb('#d4d9e3')); c.fill_preserve()
    c.set_source_rgba(*rgb('#5d6f99', 0.7)); c.set_line_width(2); c.stroke()
    c.restore()

def draw_girl(c, cx, cy, s):
    """cy = head center"""
    c.save()
    k = s
    skin = rgb('#f6d3b3'); hair = rgb('#2b211d')
    # body / shirt
    c.move_to(cx - 330 * k, cy + 900 * k)
    c.curve_to(cx - 320 * k, cy + 380 * k, cx - 200 * k, cy + 270 * k, cx, cy + 270 * k)
    c.curve_to(cx + 200 * k, cy + 270 * k, cx + 320 * k, cy + 380 * k, cx + 330 * k, cy + 900 * k)
    c.close_path()
    c.set_source_rgba(*rgb('#f28c8c')); c.fill()
    # collar
    c.move_to(cx - 80 * k, cy + 272 * k); c.curve_to(cx - 40 * k, cy + 340 * k, cx + 40 * k, cy + 340 * k, cx + 80 * k, cy + 272 * k)
    c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(14 * k); c.stroke()
    # neck
    rrect(c, cx - 45 * k, cy + 180 * k, 90 * k, 100 * k, 30 * k); c.set_source_rgba(*skin); c.fill()
    # pigtails
    for sx in (-1, 1):
        ellipse(c, cx + sx * 245 * k, cy + 40 * k, 70 * k, 95 * k); c.set_source_rgba(*hair); c.fill()
        ellipse(c, cx + sx * 200 * k, cy - 30 * k, 26 * k, 26 * k); c.set_source_rgba(*rgb('#f05a6a')); c.fill()
    # back hair
    ellipse(c, cx, cy - 10 * k, 232 * k, 230 * k); c.set_source_rgba(*hair); c.fill()
    # face
    ellipse(c, cx, cy + 15 * k, 200 * k, 205 * k); c.set_source_rgba(*skin); c.fill()
    # bangs
    c.move_to(cx - 215 * k, cy + 10 * k)
    c.curve_to(cx - 220 * k, cy - 230 * k, cx + 220 * k, cy - 230 * k, cx + 215 * k, cy + 10 * k)
    c.curve_to(cx + 150 * k, cy - 70 * k, cx + 90 * k, cy - 40 * k, cx + 50 * k, cy - 75 * k)
    c.curve_to(cx, cy - 40 * k, cx - 40 * k, cy - 60 * k, cx - 70 * k, cy - 80 * k)
    c.curve_to(cx - 120 * k, cy - 40 * k, cx - 170 * k, cy - 60 * k, cx - 215 * k, cy + 10 * k)
    c.set_source_rgba(*hair); c.fill()
    ellipse(c, cx - 80 * k, cy - 140 * k, 40 * k, 14 * k); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    # eyes - happy closed
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):
        ex = cx + sx * 80 * k; ey = cy + 40 * k
        c.move_to(ex - 30 * k, ey + 6 * k); c.curve_to(ex - 15 * k, ey - 24 * k, ex + 15 * k, ey - 24 * k, ex + 30 * k, ey + 6 * k)
        c.set_source_rgba(*rgb('#2b211d')); c.set_line_width(9 * k); c.stroke()
        ellipse(c, cx + sx * 125 * k, cy + 95 * k, 34 * k, 20 * k); c.set_source_rgba(1, 0.5, 0.55, 0.45); c.fill()
    # smile
    c.move_to(cx - 45 * k, cy + 105 * k); c.curve_to(cx - 30 * k, cy + 160 * k, cx + 30 * k, cy + 160 * k, cx + 45 * k, cy + 105 * k)
    c.close_path(); c.set_source_rgba(*rgb('#b5434a')); c.fill()
    c.restore()

def draw_hands(c, cx, cy, w):
    skin = rgb('#f6d3b3')
    for sx in (-1, 1):
        c.save()
        ellipse(c, cx + sx * w * 0.5, cy + w * 0.12, w * 0.075, w * 0.11)
        c.set_source_rgba(*skin); c.fill_preserve()
        c.set_source_rgba(*rgb('#c99a78', 0.7)); c.set_line_width(3); c.stroke()
        c.restore()

# ================================================================ SCENE 1  dawn field
def s1_sky(c):
    g = cairo.LinearGradient(0, 0, 0, 1000)
    g.add_color_stop_rgba(0, *rgb('#a9c3e0'))
    g.add_color_stop_rgba(0.5, *rgb('#f6cdb4'))
    g.add_color_stop_rgba(1, *rgb('#fde7b0'))
    c.set_source(g); c.paint()
    # soft clouds
    r = random.Random(11)
    for i in range(7):
        x, y = r.uniform(0, W), r.uniform(150, 650)
        for j in range(5):
            ellipse(c, x + j * 60 - 120, y + r.uniform(-15, 15), 90, 32)
            c.set_source_rgba(1, 0.95, 0.92, 0.35); c.fill()

def s1_land(c):
    hz = 930
    # distant tree line
    r = random.Random(5)
    for i in range(70):
        x = r.uniform(-50, W + 50)
        ellipse(c, x, hz - r.uniform(0, 18), r.uniform(40, 90), r.uniform(18, 38))
        c.set_source_rgba(*rgb('#6f8f72', 0.95)); c.fill()
    for x, h, ln in ((120, 210, 20), (300, 260, -25), (820, 240, 30), (960, 190, -10), (680, 170, 12)):
        coconut(c, x, hz, h, ln, col='#5f7f66', trunk='#6d6f5a')
    # mist
    g = cairo.LinearGradient(0, hz - 30, 0, hz + 70)
    g.add_color_stop_rgba(0, 1, 0.95, 0.85, 0); g.add_color_stop_rgba(0.5, 1, 0.95, 0.85, 0.55); g.add_color_stop_rgba(1, 1, 0.95, 0.85, 0)
    c.rectangle(0, hz - 30, W, 100); c.set_source(g); c.fill()
    # field base
    g = cairo.LinearGradient(0, hz, 0, H)
    g.add_color_stop_rgba(0, *rgb('#d9c46a')); g.add_color_stop_rgba(1, *rgb('#8fa23f'))
    c.rectangle(0, hz + 5, W, H - hz); c.set_source(g); c.fill()
    field_rows(c, hz + 5, H + 60, 21, dark='#8ea43c', light='#e7c45c', density=1.1, h0=14, h1=120)

S1 = {}
def scene1(c, t, dur=7.0):
    if 'sky' not in S1:
        S1['sky'] = make_bg(s1_sky)
        S1['land'] = make_bg(s1_land, keep_alpha=True)
    z = lerp(1.0, 1.08, ease(t / dur))
    c.save()
    c.translate(540, 1050); c.scale(z, z); c.translate(-540, -1050)
    c.set_source_surface(S1['sky']); c.paint()
    # sun rising
    sy = lerp(1010, 800, ease(t / dur * 1.1))
    g = cairo.RadialGradient(700, sy, 40, 700, sy, 420)
    g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.75); g.add_color_stop_rgba(1, 1, 0.85, 0.6, 0)
    c.set_source(g); c.paint()
    ellipse(c, 700, sy, 105, 105); c.set_source_rgba(*rgb('#ffb257')); c.fill()
    ellipse(c, 700, sy, 82, 82); c.set_source_rgba(*rgb('#ffcb6e')); c.fill()
    # birds
    for i in range(3):
        bx = -100 + (t * 90 + i * 140) % 1300
        by = 420 + i * 45 + 10 * math.sin(t * 2 + i)
        fl = 14 * math.sin(t * 9 + i)
        c.move_to(bx - 22, by - fl); c.curve_to(bx - 10, by - 8, bx - 4, by, bx, by)
        c.curve_to(bx + 4, by, bx + 10, by - 8, bx + 22, by - fl)
        c.set_source_rgba(*rgb('#5b4a5a', 0.8)); c.set_line_width(4); c.stroke()
    c.set_source_surface(S1['land']); c.paint()
    # side stalks
    rice_stalk(c, 900, 2000, 960, 1250, 18 * math.sin(t * 1.3 + 1), n_grains=10, scale=0.8)
    rice_stalk(c, 80, 2000, 40, 1350, 14 * math.sin(t * 1.1 + 2), n_grains=9, scale=0.7)
    # hero stalk
    sway = 16 * math.sin(t * 1.2)
    pts = rice_stalk(c, 470, 2000, 470, 1060, sway, n_grains=13, scale=1.05)
    hx, hy = 470 + sway, 1060
    # character
    wake = ease((t - 1.8) / 0.4)
    eyes = 0.1 if t < 1.8 else (lerp(0.1, 1.0, wake))
    if 5.6 < t < 5.75: eyes = 0.1
    stretch = ease((t - 2.4) / 0.5) * (1 - ease((t - 3.6) / 0.5))
    smile = 0.3 if t < 3.8 else (1.0 if t > 4.1 else 0.6)
    look = ease((t - 3.8) / 0.5)
    bob = 4 * math.sin(t * 2.2)
    grain(c, hx + 20, hy - 120 + bob - stretch * 12, 215, rot=0.05 * math.sin(t * 1.2) - 0.05 * look,
          eyes=eyes, smile=smile, arm_up=stretch, squash=1 + 0.07 * stretch, look=look, legs_sit=True,
          hat_tilt=-0.05 * look)
    # zzz while sleeping
    if t < 1.9:
        for i in range(3):
            ph = (t * 0.8 + i / 3) % 1
            c.save()
            c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(30 + 26 * ph)
            c.move_to(hx + 110 + ph * 60, hy - 260 - ph * 120)
            c.set_source_rgba(0.35, 0.3, 0.45, (1 - ph) * (1 - ease((t - 1.5) / 0.4)))
            c.show_text('z'); c.restore()
    c.restore()
    ta = ease((t - 0.2) / 0.5) * (1 - ease((t - 3.4) / 0.5))
    title_text(c, 'HÀNH TRÌNH', ta, 300, 64, col='#7a3e14')
    title_text(c, 'CỦA HẠT GẠO', ta, 400, 92, col='#7a3e14')
    caption(c, 'Tôi là một hạt gạo nhỏ… sinh ra giữa cánh đồng miền Tây.', cap_alpha(t, dur, 0.6))
    dip(c, t, dur, fin=0.3)

# ================================================================ SCENE 2  harvest
def s2_bg(c):
    hz = 760
    g = cairo.LinearGradient(0, 0, 0, hz)
    g.add_color_stop_rgba(0, *rgb('#9cc7e8')); g.add_color_stop_rgba(1, *rgb('#e8f1ef'))
    c.set_source(g); c.paint()
    r = random.Random(4)
    for i in range(5):
        x, y = r.uniform(0, W), r.uniform(120, 520)
        for j in range(6):
            ellipse(c, x + j * 55 - 140, y + r.uniform(-20, 20), 80, 38); c.set_source_rgba(1, 1, 1, 0.55); c.fill()
    for i in range(60):
        x = r.uniform(-50, W + 50)
        ellipse(c, x, hz - r.uniform(0, 15), r.uniform(40, 80), r.uniform(16, 30)); c.set_source_rgba(*rgb('#6a9168')); c.fill()
    for x, h, ln in ((90, 200, 15), (980, 230, -20), (720, 160, 10)):
        coconut(c, x, hz, h, ln, col='#4f7a52', trunk='#6a5a44')
    g = cairo.LinearGradient(0, hz, 0, H)
    g.add_color_stop_rgba(0, *rgb('#e2c766')); g.add_color_stop_rgba(1, *rgb('#a7ad45'))
    c.rectangle(0, hz, W, H - hz); c.set_source(g); c.fill()
    field_rows(c, hz, H + 60, 33, dark='#9aa840', light='#ecc85e', density=1.0, h0=16, h1=110)
    # farmer silhouette in distance (non la, bending)
    fx, fy = 790, 900
    c.set_source_rgba(*rgb('#5a6a8a', 0.9))
    c.move_to(fx - 26, fy + 10); c.curve_to(fx - 30, fy - 30, fx + 10, fy - 60, fx + 34, fy - 40)
    c.line_to(fx + 30, fy + 10); c.close_path(); c.fill()
    c.move_to(fx + 30, fy - 96); c.line_to(fx - 15, fy - 58); c.line_to(fx + 78, fy - 62); c.close_path()
    c.set_source_rgba(*rgb('#e8cf86')); c.fill()
    c.set_source_rgba(*rgb('#5a6a8a', 0.9)); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(fx + 20, fy - 35); c.line_to(fx + 55, fy + 5); c.stroke()

S2 = {}
def basket_back(c, cx, cy, w):
    ellipse(c, cx, cy, w * 0.5, w * 0.12); c.set_source_rgba(*rgb('#6b4423')); c.fill()
    draw_rice_heap(c, cx, cy + w * 0.03, w * 0.86, seed=8)

def basket_front(c, cx, cy, w):
    h = w * 0.55
    c.save()
    c.move_to(cx - w * 0.5, cy)
    c.curve_to(cx - w * 0.48, cy + h * 0.7, cx - w * 0.35, cy + h, cx, cy + h)
    c.curve_to(cx + w * 0.35, cy + h, cx + w * 0.48, cy + h * 0.7, cx + w * 0.5, cy)
    c.curve_to(cx + w * 0.3, cy + w * 0.12, cx - w * 0.3, cy + w * 0.12, cx - w * 0.5, cy)
    c.close_path()
    c.set_source_rgba(*rgb('#c8924f')); c.fill_preserve()
    c.save(); c.clip()
    for i in range(14):
        yy = cy + i * h / 12
        c.move_to(cx - w * 0.6, yy); c.curve_to(cx - w * 0.2, yy + 22, cx + w * 0.2, yy + 22, cx + w * 0.6, yy)
        c.set_source_rgba(*rgb('#8f5c2c', 0.75)); c.set_line_width(5); c.stroke()
    for i in range(-10, 11):
        xx = cx + i * w * 0.05
        c.move_to(xx, cy - 10); c.line_to(xx * 0.92 + cx * 0.08, cy + h + 10)
        c.set_source_rgba(*rgb('#e2b26e', 0.55)); c.set_line_width(4); c.stroke()
    c.restore()
    c.set_source_rgba(*rgb('#6b4423')); c.set_line_width(5); c.stroke()
    # rim
    c.move_to(cx - w * 0.5, cy); c.curve_to(cx - w * 0.3, cy + w * 0.12, cx + w * 0.3, cy + w * 0.12, cx + w * 0.5, cy)
    c.set_source_rgba(*rgb('#9a6532')); c.set_line_width(16); c.stroke()
    c.restore()

def scene2(c, t, dur=5.5):
    if 'bg' not in S2:
        S2['bg'] = make_bg(s2_bg)
    c.set_source_surface(S2['bg']); c.paint()
    sway = 14 * math.sin(t * 1.4)
    rice_stalk(c, 240, 2000, 190, 950, sway, n_grains=12, scale=1.0)
    rice_stalk(c, 950, 2000, 1000, 1150, 12 * math.sin(t * 1.2 + 1), n_grains=10, scale=0.8)
    bx, by, bw = 600, 1560, 520
    basket_back(c, bx, by, bw)
    # flight
    p = ease((t - 0.7) / 1.7)
    x0, y0 = 200 + sway, 890
    x1, y1 = bx, by - 60
    x = lerp(x0, x1, p); y = lerp(y0, y1, p) - math.sin(p * math.pi) * 380
    landed = t > 2.4
    if not landed:
        # trail
        for i in range(8):
            q = max(0, p - i * 0.04)
            tx = lerp(x0, x1, q); ty = lerp(y0, y1, q) - math.sin(q * math.pi) * 380
            if p > 0.02:
                star4(c, tx + 30 * math.sin(i * 2.3), ty + 20 * math.cos(i * 1.7), 18 - i * 1.6, 0.8 - i * 0.09)
        rot = p * 2 * math.pi if 0 < p < 1 else 0
        grain(c, x, y, 190, rot=rot, eyes=1 if p < 0.2 else -1, smile=1.0, arm_up=1 if p > 0 else 0)
    else:
        pop = ease((t - 2.4) / 0.35)
        bounce = abs(math.sin((t - 2.4) * 5)) * 30 * max(0, 1 - (t - 2.4) / 1.5)
        grain(c, bx, by - 70 - pop * 40 - bounce, 190, eyes=-1 if t < 3.6 else 1, smile=1.0,
              arm_up=1.0, squash=1 + 0.05 * math.sin(t * 8) * max(0, 1 - (t - 2.4)))
        for i in range(6):
            a = i * math.pi / 3 + t
            rr = 150 + 20 * math.sin(t * 3 + i)
            star4(c, bx + math.cos(a) * rr, by - 150 + math.sin(a) * rr * 0.6, 16 + 6 * math.sin(t * 5 + i), 0.85 * (1 - ease((t - 4.2) / 0.6)))
    basket_front(c, bx, by, bw)
    caption(c, 'Người nông dân gặt lúa, mang tôi về nhà.', cap_alpha(t, dur), y=470)
    dip(c, t, dur)

# ================================================================ SCENE 3  boat at sunset
def s3_sky(c):
    hz = 1000
    g = cairo.LinearGradient(0, 0, 0, hz)
    g.add_color_stop_rgba(0, *rgb('#6f5e96')); g.add_color_stop_rgba(0.55, *rgb('#e58a73')); g.add_color_stop_rgba(1, *rgb('#fbc97a'))
    c.set_source(g); c.paint()
    r = random.Random(9)
    for i in range(6):
        x, y = r.uniform(0, W), r.uniform(150, 700)
        for j in range(6):
            ellipse(c, x + j * 70 - 170, y + r.uniform(-10, 10), 110, 22); c.set_source_rgba(*rgb('#f7a98c', 0.35)); c.fill()
    g = cairo.RadialGradient(540, hz - 20, 40, 540, hz - 20, 500)
    g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.8); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    c.set_source(g); c.paint()
    ellipse(c, 540, hz - 10, 140, 140); c.set_source_rgba(*rgb('#ffcf6b')); c.fill()
    # water
    g = cairo.LinearGradient(0, hz, 0, H)
    g.add_color_stop_rgba(0, *rgb('#f0a873')); g.add_color_stop_rgba(0.4, *rgb('#b07a8f')); g.add_color_stop_rgba(1, *rgb('#5b5684'))
    c.rectangle(0, hz, W, H - hz); c.set_source(g); c.fill()
    # banks
    c.move_to(-10, hz + 40); c.curve_to(150, hz - 20, 260, hz - 10, 360, hz + 8); c.line_to(-10, hz + 10); c.close_path()
    c.set_source_rgba(*rgb('#3e3a55')); c.fill()
    c.move_to(W + 10, hz + 60); c.curve_to(900, hz - 30, 780, hz - 5, 700, hz + 6); c.line_to(W + 10, hz + 6); c.close_path()
    c.set_source_rgba(*rgb('#3e3a55')); c.fill()
    for x, h, ln in ((40, 330, 30), (170, 260, -20), (280, 200, 25), (880, 300, -30), (1010, 360, 20), (760, 190, -10)):
        coconut(c, x, hz + 15, h, ln, col='#3a3653', trunk='#3a3653')
    rice = random.Random(2)
    for i in range(90):
        y = rice.uniform(hz + 30, H)
        x = rice.uniform(0, W)
        L = lerp(30, 160, (y - hz) / (H - hz))
        c.move_to(x - L / 2, y); c.line_to(x + L / 2, y)
        c.set_source_rgba(1, 0.85, 0.75, 0.15); c.set_line_width(3); c.stroke()

S3 = {}
def boat(c, x, y, rot, t):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(1.3, 1.3)
    # hull
    c.move_to(-300, -40)
    c.curve_to(-250, 60, 250, 60, 320, -60)
    c.curve_to(250, -20, -230, -10, -300, -40)
    c.close_path()
    c.set_source_rgba(*rgb('#6a3f24')); c.fill_preserve()
    c.set_source_rgba(*rgb('#3f2414')); c.set_line_width(5); c.stroke()
    c.move_to(-290, -30); c.curve_to(-200, -8, 220, -16, 312, -52)
    c.set_source_rgba(*rgb('#b94a3a')); c.set_line_width(10); c.stroke()
    # boat eye on bow
    ellipse(c, 250, -18, 20, 12); c.set_source_rgba(1, 1, 1, 1); c.fill()
    ellipse(c, 254, -18, 8, 8); c.set_source_rgba(0.1, 0.08, 0.06, 1); c.fill()
    # sacks
    for sx, sw, sh in ((-150, 130, 95), (-20, 150, 115), (120, 125, 90)):
        rrect(c, sx - sw / 2, -40 - sh, sw, sh, 32)
        c.set_source_rgba(*rgb('#e9d6ad')); c.fill_preserve()
        c.set_source_rgba(*rgb('#9b7c4f')); c.set_line_width(4); c.stroke()
        c.move_to(sx - sw * 0.3, -40 - sh + 22); c.line_to(sx + sw * 0.3, -40 - sh + 22)
        c.set_source_rgba(*rgb('#9b7c4f', 0.7)); c.set_line_width(3); c.stroke()
    c.restore()

def scene3(c, t, dur=5.5):
    if 'bg' not in S3:
        S3['bg'] = make_bg(s3_sky)
    c.set_source_surface(S3['bg']); c.paint()
    # sun reflection shimmer
    r = random.Random(1)
    for i in range(26):
        y = 1030 + i * 26
        w = (200 - i * 5) * (0.7 + 0.3 * math.sin(t * 3 + i * 1.7))
        off = 20 * math.sin(t * 1.5 + i)
        c.move_to(540 - w / 2 + off, y); c.line_to(540 + w / 2 + off, y)
        c.set_source_rgba(1, 0.86, 0.55, 0.55 - i * 0.018); c.set_line_width(7); c.stroke()
    bx = lerp(430, 640, t / dur)
    by = 1390 + 10 * math.sin(t * 2.0)
    rot = 0.025 * math.sin(t * 1.6)
    # reflection
    c.save(); c.translate(bx, by + 70); c.scale(1, -0.45)
    c.scale(1.3, 1.3); c.move_to(-300, -40); c.curve_to(-250, 60, 250, 60, 320, -60); c.curve_to(250, -20, -230, -10, -300, -40)
    c.set_source_rgba(0.2, 0.15, 0.25, 0.3); c.fill(); c.restore()
    # ripples
    for i in range(4):
        ph = (t * 0.7 + i / 4) % 1
        c.move_to(bx - 340 - ph * 160, by + 40 + i * 8); c.line_to(bx - 260 - ph * 160, by + 40 + i * 8)
        c.set_source_rgba(1, 0.9, 0.8, 0.5 * (1 - ph)); c.set_line_width(4); c.stroke()
    boat(c, bx, by, rot, t)
    gx = bx - 26 + math.sin(rot) * -130
    grain(c, gx, by - 200 - 85 + 4 * math.sin(t * 2.6), 200, rot=rot, eyes=1 if (t % 2.7) > 0.15 else 0.1,
          smile=0.7, legs_sit=True, look=-0.6, wave=t * 6 if 2.5 < t < 4 else 0)
    caption(c, 'Tôi theo ghe xuôi dòng sông Cửu Long…', cap_alpha(t, dur), y=470)
    dip(c, t, dur)

# ================================================================ SCENE 4  rice mill
def s4_bg(c):
    c.set_source_rgba(*rgb('#f1d6a9')); c.paint()
    for i in range(12):
        x = i * 95
        c.move_to(x, 0); c.line_to(x, H)
        c.set_source_rgba(*rgb('#d8b582', 0.6)); c.set_line_width(4); c.stroke()
    # beams
    for y in (150, 330):
        c.rectangle(0, y, W, 60); c.set_source_rgba(*rgb('#8a5a33')); c.fill()
    c.move_to(0, 520); c.line_to(W, 260); c.line_to(W, 320); c.line_to(0, 580); c.close_path()
    c.set_source_rgba(*rgb('#7b4f2c')); c.fill()
    # window light
    c.move_to(760, 380); c.line_to(980, 380); c.line_to(600, 1900); c.line_to(180, 1900); c.close_path()
    c.set_source_rgba(1, 0.97, 0.85, 0.28); c.fill()
    rrect(c, 760, 400, 220, 240, 10); c.set_source_rgba(*rgb('#fff6d8')); c.fill()
    c.rectangle(862, 400, 14, 240); c.set_source_rgba(*rgb('#8a5a33')); c.fill()
    c.rectangle(760, 512, 220, 14); c.fill()
    # rice pile bottom-left
    draw_rice_heap(c, 280, 1880, 640, seed=12)
    # sacks right
    for sx, sy in ((860, 1700), (990, 1640), (930, 1800)):
        rrect(c, sx - 90, sy - 120, 180, 220, 50); c.set_source_rgba(*rgb('#e7d2a6')); c.fill_preserve()
        c.set_source_rgba(*rgb('#9b7c4f')); c.set_line_width(4); c.stroke()
    # floor
    c.rectangle(0, 1880, W, 60); c.set_source_rgba(*rgb('#a7774a')); c.fill()

S4 = {}
CH0, CH1 = (1000, 640), (200, 1560)
def chute_point(f, lateral=0.0):
    x = lerp(CH0[0], CH1[0], f); y = lerp(CH0[1], CH1[1], f)
    dx, dy = CH1[0] - CH0[0], CH1[1] - CH0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    return x + nx * lateral, y + ny * lateral

def scene4(c, t, dur=5.0):
    if 'bg' not in S4:
        S4['bg'] = make_bg(s4_bg)
    c.set_source_surface(S4['bg']); c.paint()
    ang = math.atan2(CH1[1] - CH0[1], CH1[0] - CH0[0])
    # chute plank
    c.save()
    p0 = chute_point(0, -80); p1 = chute_point(1, -80); p2 = chute_point(1, 80); p3 = chute_point(0, 80)
    c.move_to(*p0); c.line_to(*p1); c.line_to(*p2); c.line_to(*p3); c.close_path()
    c.set_source_rgba(*rgb('#c48a52')); c.fill()
    for lat in (-80, 80):
        a = chute_point(0, lat); b = chute_point(1, lat)
        c.move_to(*a); c.line_to(*b); c.set_source_rgba(*rgb('#7b4f2c')); c.set_line_width(18); c.stroke()
    c.restore()
    # streaming grains
    r = random.Random(4)
    for i in range(70):
        sp = r.uniform(0.18, 0.3); off = r.random(); lat = r.uniform(-60, 60)
        f = (off + t * sp) % 1
        x, y = chute_point(f, lat)
        w_ = lerp(0.0, 1.0, f)
        col = (lerp(0.86, 1.0, w_), lerp(0.74, 1.0, w_), lerp(0.5, 0.98, w_))
        small_grain(c, x, y, 13, ang + r.uniform(-0.6, 0.6) + t * r.uniform(-3, 3), col=col)
    # hero
    f = ease((t - 0.3) / 3.6) * 0.92
    hx, hy = chute_point(f, -10)
    grain(c, hx, hy - 120, 185, rot=0.3 + 0.05 * math.sin(t * 10), eyes=-1, smile=1.0, arm_up=1.0, legs_sit=True)
    for i in range(10):
        a = i * 0.63 + t * 2
        rr = 140 + 40 * math.sin(t * 4 + i)
        star4(c, hx + math.cos(a) * rr, hy - 100 + math.sin(a) * rr, 14 + 10 * (0.5 + 0.5 * math.sin(t * 7 + i * 2)), 0.9)
    caption(c, '…qua bao nhiêu công đoạn, để trở nên trắng ngần.', cap_alpha(t, dur), y=1500 + 0)
    dip(c, t, dur)

# ================================================================ SCENE 5  kitchen
def s5_bg(c):
    c.set_source_rgba(*rgb('#f7e3c6')); c.paint()
    g = cairo.RadialGradient(820, 300, 30, 820, 300, 900)
    g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.9); g.add_color_stop_rgba(1, 1, 0.95, 0.85, 0)
    c.set_source(g); c.paint()
    rrect(c, 640, 120, 360, 420, 20); c.set_source_rgba(*rgb('#fff7df')); c.fill_preserve()
    c.set_source_rgba(*rgb('#a46c3f')); c.set_line_width(16); c.stroke()
    c.rectangle(812, 120, 16, 420); c.set_source_rgba(*rgb('#a46c3f')); c.fill()
    # little plant
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.35
        c.move_to(170, 640); c.curve_to(170 + math.cos(a) * 60, 640 + math.sin(a) * 90, 170 + math.cos(a) * 110, 640 + math.sin(a) * 150, 170 + math.cos(a) * 130, 640 + math.sin(a) * 170)
        c.set_source_rgba(*rgb('#6f9a5a')); c.set_line_width(14); c.stroke()
    rrect(c, 120, 630, 100, 110, 14); c.set_source_rgba(*rgb('#c9744a')); c.fill()
    draw_girl(c, 540, 640, 1.0)
    # table
    c.rectangle(0, 1420, W, H - 1420); c.set_source_rgba(*rgb('#b97c48')); c.fill()
    for i in range(9):
        y = 1450 + i * 55
        c.move_to(0, y); c.curve_to(300, y + 10, 700, y - 10, W, y + 6)
        c.set_source_rgba(*rgb('#8f5a30', 0.45)); c.set_line_width(4); c.stroke()
    c.rectangle(0, 1410, W, 22); c.set_source_rgba(*rgb('#93603a')); c.fill()
    # bowl static parts
    BW = 600
    draw_bowl(c, 540, 1180, BW)
    draw_rice_heap(c, 540, 1185, BW * 0.97, seed=5)
    draw_bowl_front(c, 540, 1180, BW)
    draw_hands(c, 540, 1180, BW)
    ellipse(c, 540, 1478, 220, 26); c.set_source_rgba(0.3, 0.18, 0.08, 0.25); c.fill()

S5 = {}
def steam(c, x0, y0, t, a=0.5, n=3, spread=150):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        ph = (t * 0.35 + i / n) % 1
        x = x0 + (i - (n - 1) / 2) * spread
        y = y0 - ph * 320
        c.move_to(x, y)
        for k in range(1, 7):
            c.line_to(x + 28 * math.sin(k * 0.9 + t * 2 + i), y - k * 32)
        c.set_source_rgba(1, 1, 1, a * math.sin(ph * math.pi)); c.set_line_width(16); c.stroke()

def scene5(c, t, dur=6.5):
    if 'bg' not in S5:
        S5['bg'] = make_bg(s5_bg)
    z = lerp(1.14, 1.0, ease(t / (dur * 0.85)))
    c.save()
    c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    c.set_source_surface(S5['bg']); c.paint()
    steam(c, 540, 1000, t, a=0.45)
    wave = t * 7 if t > 2.6 else 0
    grain(c, 540, 975 + 3 * math.sin(t * 2), 160, eyes=1 if not (4.6 < t < 4.75) else 0.1, smile=1.0 if t > 2.4 else 0.7,
          legs_sit=True, wave=wave, look=0.0)
    # floating hearts
    if t > 2.8:
        for i in range(4):
            ph = ((t - 2.8) * 0.45 + i / 4) % 1
            hx = 540 + (-1 if i % 2 == 0 else 1) * (300 + 40 * (i // 2)) + 20 * math.sin(t * 2 + i)
            hy = 1000 - ph * 420
            a = math.sin(ph * math.pi) * 0.85
            s = 22
            c.save(); c.translate(hx, hy)
            c.move_to(0, s * 0.9)
            c.curve_to(-s * 1.6, -s * 0.2, -s * 0.6, -s * 1.4, 0, -s * 0.45)
            c.curve_to(s * 0.6, -s * 1.4, s * 1.6, -s * 0.2, 0, s * 0.9)
            c.set_source_rgba(1, 0.42, 0.5, a); c.fill(); c.restore()
    c.restore()
    caption(c, 'Và cuối cùng… tôi nằm trong chén cơm của em.', cap_alpha(t, dur), y=1690)
    dip(c, t, dur)

# ================================================================ SCENE 6  end card
def s6_bg(c):
    g = cairo.RadialGradient(540, 1000, 100, 540, 1000, 1200)
    g.add_color_stop_rgba(0, *rgb('#fff6e3')); g.add_color_stop_rgba(1, *rgb('#f1d9b0'))
    c.set_source(g); c.paint()
    r = random.Random(3)
    for i in range(40):
        x, y = r.uniform(0, W), r.uniform(0, H)
        ellipse(c, x, y, r.uniform(20, 60), r.uniform(20, 60)); c.set_source_rgba(1, 0.9, 0.7, 0.12); c.fill()
    BW = 480
    draw_bowl(c, 540, 1160, BW)
    draw_rice_heap(c, 540, 1165, BW * 0.97, seed=6)
    draw_bowl_front(c, 540, 1160, BW)
    ellipse(c, 540, 1405, 170, 22); c.set_source_rgba(0.3, 0.18, 0.08, 0.18); c.fill()

S6 = {}
def scene6(c, t, dur=5.0):
    if 'bg' not in S6:
        S6['bg'] = make_bg(s6_bg)
    c.set_source_surface(S6['bg']); c.paint()
    steam(c, 540, 1000, t, a=0.5, spread=120)
    grain(c, 540, 1000 + 3 * math.sin(t * 2), 140, eyes=1 if not (3.0 < t < 3.15) else 0.1, smile=1.0, legs_sit=True,
          wave=t * 7 if t > 1.0 else 0)
    for i in range(8):
        a = i * math.pi / 4 + t * 0.5
        star4(c, 540 + math.cos(a) * 330, 1100 + math.sin(a) * 260, 14 + 8 * math.sin(t * 4 + i), 0.75 * ease(t / 0.8))
    title_text(c, 'Trân trọng', ease((t - 0.3) / 0.5), 560, 96, col='#8a4317')
    title_text(c, 'từng hạt gạo', ease((t - 0.55) / 0.5), 680, 96, col='#8a4317')
    title_text(c, 'Mỗi hạt gạo là một giọt mồ hôi', ease((t - 1.3) / 0.6), 1590, 50, col='#5a3a1c')
    title_text(c, 'của người nông dân.', ease((t - 1.5) / 0.6), 1660, 50, col='#5a3a1c')
    dip(c, t, dur, fin=0.45, fout=0.6)

TITLE = 'Hạt Gạo Phiêu Lưu'
SCENES = [(scene1, 7.0), (scene2, 5.5), (scene3, 5.5), (scene4, 5.0), (scene5, 6.5), (scene6, 5.0)]

