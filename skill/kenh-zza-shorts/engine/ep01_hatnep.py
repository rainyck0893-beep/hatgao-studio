"""Tập 1 – Hạt Gạo gặp Hạt Nếp (trụ cột: Bạn bè)"""
import math, random
import cairocffi as cairo
from core import *

TITLE = 'Hạt Gạo gặp Hạt Nếp'

# ================================================================ new character: Hạt Nếp
def nep(c, x, y, s, rot=0.0, eyes=1.0, smile=0.6, wave=0.0, arm_up=0.0, squash=1.0, look=0.0, sweat=False):
    """Hạt Nếp: tròn hơn, trắng đục như sữa, quấn khăn rằn đen trắng, nút khăn bên phải."""
    c.save()
    c.translate(x, y); c.rotate(rot)
    k = s / 100.0
    c.scale(k / math.sqrt(squash), k * squash)
    ink = rgb('#6e5238')
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*ink); c.set_line_width(5)
    c.move_to(-14, 40); c.line_to(-17, 72); c.stroke()
    c.move_to(14, 40); c.line_to(17, 72); c.stroke()
    ellipse(c, -20, 74, 8, 4.5); c.fill(); ellipse(c, 20, 74, 8, 4.5); c.fill()
    la = math.radians(lerp(35, -55, arm_up))
    c.move_to(-38, 6); c.line_to(-38 - 26 * math.cos(la), 6 + 26 * math.sin(la)); c.stroke()
    ellipse(c, -38 - 28 * math.cos(la), 6 + 28 * math.sin(la), 5, 5); c.fill()
    ra = math.radians(lerp(35, -60, 1 if wave else arm_up) + (15 * math.sin(wave) if wave else 0))
    c.move_to(38, 6); c.line_to(38 + 26 * math.cos(ra), 6 + 26 * math.sin(ra)); c.stroke()
    ellipse(c, 38 + 28 * math.cos(ra), 6 + 28 * math.sin(ra), 5, 5); c.fill()
    # body: rounder, milky opaque
    ellipse(c, 0, 0, 41, 46)
    g = cairo.RadialGradient(-12, -14, 4, 0, 0, 60)
    g.add_color_stop_rgba(0, 1, 0.99, 0.96, 1)
    g.add_color_stop_rgba(0.55, 0.97, 0.94, 0.86, 1)
    g.add_color_stop_rgba(1, 0.86, 0.81, 0.70, 1)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(*ink); c.set_line_width(3.2); c.stroke()
    ellipse(c, -17, -12, 5, 8); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
    # khan ran band (clipped to body)
    c.save()
    ellipse(c, 0, 0, 41, 46); c.clip()
    c.rectangle(-50, -36, 100, 16); c.set_source_rgba(0.97, 0.96, 0.93, 1); c.fill()
    for i in range(-9, 9):
        for j in range(2):
            if (i + j) % 2 == 0:
                c.rectangle(i * 6, -36 + j * 8, 6, 8)
                c.set_source_rgba(0.16, 0.15, 0.16, 1); c.fill()
    c.restore()
    c.set_source_rgba(*ink); c.set_line_width(2)
    c.move_to(-40, -20); c.curve_to(-20, -18, 20, -18, 40, -20); c.stroke()
    # knot + tails on the right
    for dx, dy, ang in ((10, 18, 0.5), (16, 8, 0.15)):
        c.save(); c.translate(40, -27); c.rotate(ang)
        rrect(c, 0, -5, 26, 10, 4); c.set_source_rgba(0.16, 0.15, 0.16, 1); c.fill()
        for q in range(3):
            c.rectangle(4 + q * 8, -5, 3, 10); c.set_source_rgba(0.97, 0.96, 0.93, 1); c.fill()
        c.restore()
    ellipse(c, 40, -27, 7, 7); c.set_source_rgba(0.16, 0.15, 0.16, 1); c.fill()
    # face
    ex0 = look * 4
    for sx in (-13, 13):
        if eyes > 0.18:
            ellipse(c, sx + ex0, 0, 6.5, 8.8 * eyes); c.set_source_rgba(0.18, 0.13, 0.1, 1); c.fill()
            if eyes >= 0.9:
                c.save(); ellipse(c, sx + ex0, 0, 6.5, 8.8 * eyes); c.clip()
                g = cairo.RadialGradient(sx + ex0, 4, 0.5, sx + ex0, 4, 8)
                g.add_color_stop_rgba(0, 0.62, 0.38, 0.2, 1); g.add_color_stop_rgba(1, 0.62, 0.38, 0.2, 0)
                c.set_source(g); c.paint(); c.restore()
            ellipse(c, sx + ex0 - 2, -3 * eyes, 2.6, 2.9 * eyes); c.set_source_rgba(1, 1, 1, 1); c.fill()
            ellipse(c, sx + ex0 + 2.2, 3 * eyes, 1.1, 1.2 * eyes); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
        elif eyes >= 0:
            c.move_to(sx - 6, 1); c.curve_to(sx - 2, 4, sx + 2, 4, sx + 6, 1)
            c.set_source_rgba(0.18, 0.13, 0.1, 1); c.set_line_width(3); c.stroke()
        else:
            c.move_to(sx - 6, 2); c.curve_to(sx - 3, -5, sx + 3, -5, sx + 6, 2)
            c.set_source_rgba(0.18, 0.13, 0.1, 1); c.set_line_width(3); c.stroke()
    for sx in (-25, 25):
        ellipse(c, sx, 13, 7.5, 4.8); c.set_source_rgba(1, 0.5, 0.58, 0.6); c.fill()
    if smile > 0.8:
        c.move_to(-9, 13); c.curve_to(-7, 26, 7, 26, 9, 13); c.close_path()
        c.set_source_rgba(0.55, 0.2, 0.2, 1); c.fill_preserve()
        c.set_source_rgba(0.18, 0.13, 0.1, 1); c.set_line_width(2.5); c.stroke()
    else:
        d = 4 + 8 * smile
        c.move_to(-7, 14); c.curve_to(-4, 14 + d, 4, 14 + d, 7, 14)
        c.set_source_rgba(0.18, 0.13, 0.1, 1); c.set_line_width(3); c.stroke()
    c.restore()
    if sweat:
        drop(c, x - s * 0.5, y - s * 0.35, s * 0.08)

def drop(c, x, y, r):
    c.save()
    c.move_to(x, y - r * 1.8); c.curve_to(x + r, y - r * 0.4, x + r, y + r, x, y + r)
    c.curve_to(x - r, y + r, x - r, y - r * 0.4, x, y - r * 1.8)
    c.set_source_rgba(0.55, 0.78, 0.95, 0.9); c.fill(); c.restore()

def strands(c, x1, y1, x2, y2, t, n=4, sag=40):
    """Sợi nếp dính kéo giãn giữa hai điểm."""
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    dist = abs(x2 - x1)
    w0 = max(3.0, 14 - dist * 0.03)
    for k in range(n):
        oy = (k - (n - 1) / 2) * 16
        sg = sag * (0.5 + 0.5 * math.sin(t * 3 + k)) + dist * 0.06
        mx = (x1 + x2) / 2
        c.move_to(x1, y1 + oy)
        c.curve_to(lerp(x1, mx, 0.6), y1 + oy + sg, lerp(x2, mx, 0.6), y2 + oy + sg, x2, y2 + oy)
        c.set_source_rgba(0.55, 0.5, 0.45, 0.35); c.set_line_width(w0 + 3); c.stroke_preserve()
        c.set_source_rgba(1, 1, 0.98, 0.97); c.set_line_width(w0); c.stroke()
    c.restore()

def qmark(c, x, y, size, a):
    c.save()
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size); c.move_to(x, y)
    c.text_path('?'); c.set_source_rgba(1, 1, 1, a); c.set_line_width(8); c.stroke_preserve()
    c.set_source_rgba(*rgb('#c0562e', a)); c.fill(); c.restore()

def heart(c, x, y, s, a):
    c.save(); c.translate(x, y)
    c.move_to(0, s * 0.9)
    c.curve_to(-s * 1.6, -s * 0.2, -s * 0.6, -s * 1.4, 0, -s * 0.45)
    c.curve_to(s * 0.6, -s * 1.4, s * 1.6, -s * 0.2, 0, s * 0.9)
    c.set_source_rgba(1, 0.42, 0.5, a); c.fill(); c.restore()

def banh_tet(c, cx, cy, L, Hh, prog=1.0):
    """Đòn bánh tét nằm ngang: lá chuối xanh, lạt tre buộc."""
    if prog <= 0.01:
        return
    w = L * prog
    c.save()
    rrect(c, cx - w / 2, cy - Hh / 2, w, Hh, Hh / 2)
    g = cairo.LinearGradient(0, cy - Hh / 2, 0, cy + Hh / 2)
    g.add_color_stop_rgba(0, *rgb('#7fb24e')); g.add_color_stop_rgba(0.45, *rgb('#5f9a3c')); g.add_color_stop_rgba(1, *rgb('#3d6f27'))
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    for i in range(7):
        yy = cy - Hh / 2 + (i + 0.5) * Hh / 7
        c.move_to(cx - w / 2, yy); c.line_to(cx + w / 2, yy + 4)
        c.set_source_rgba(0.85, 0.95, 0.7, 0.28); c.set_line_width(3); c.stroke()
    n = max(1, int(w / 95))
    for i in range(n):
        xx = cx - w / 2 + (i + 0.5) * w / n
        c.move_to(xx - 6, cy - Hh / 2 - 4); c.curve_to(xx + 6, cy - Hh / 4, xx + 6, cy + Hh / 4, xx - 6, cy + Hh / 2 + 4)
        c.set_source_rgba(*rgb('#e6cf96')); c.set_line_width(13); c.stroke()
        c.move_to(xx - 6, cy - Hh / 2 - 4); c.curve_to(xx + 6, cy - Hh / 4, xx + 6, cy + Hh / 4, xx - 6, cy + Hh / 2 + 4)
        c.set_source_rgba(*rgb('#b5995c', 0.6)); c.set_line_width(2); c.stroke()
    c.restore()
    rrect(c, cx - w / 2, cy - Hh / 2, w, Hh, Hh / 2)
    c.set_source_rgba(*rgb('#2f5a1e')); c.set_line_width(5); c.stroke()
    c.restore()

# ================================================================ kitchen background
def kitchen_bg(c):
    c.set_source_rgba(*rgb('#f6e2c2')); c.paint()
    g = cairo.RadialGradient(260, 380, 30, 260, 380, 900)
    g.add_color_stop_rgba(0, 1, 0.97, 0.86, 0.9); g.add_color_stop_rgba(1, 1, 0.95, 0.85, 0)
    c.set_source(g); c.paint()
    # window
    rrect(c, 90, 600, 340, 380, 18); c.set_source_rgba(*rgb('#fff6dc')); c.fill_preserve()
    c.set_source_rgba(*rgb('#a46c3f')); c.set_line_width(16); c.stroke()
    c.rectangle(252, 600, 16, 380); c.set_source_rgba(*rgb('#a46c3f')); c.fill()
    for i in range(3):
        coconut(c, 150 + i * 110, 980, 160 + i * 30, 10 - i * 8, col='#9fc28a', trunk='#b8a27c')
    # shelf with clay jars
    c.rectangle(560, 860, 460, 22); c.set_source_rgba(*rgb('#8a5a33')); c.fill()
    for x, w_, h_, col in ((640, 110, 150, '#b8673f'), (780, 90, 120, '#c98a4f'), (920, 120, 170, '#9c5434')):
        c.move_to(x - w_ * 0.3, 860 - h_); c.line_to(x + w_ * 0.3, 860 - h_)
        c.curve_to(x + w_ * 0.75, 860 - h_ * 0.7, x + w_ * 0.6, 860, x + w_ * 0.35, 860)
        c.line_to(x - w_ * 0.35, 860)
        c.curve_to(x - w_ * 0.6, 860, x - w_ * 0.75, 860 - h_ * 0.7, x - w_ * 0.3, 860 - h_)
        c.set_source_rgba(*rgb(col)); c.fill()
        c.rectangle(x - w_ * 0.32, 860 - h_ - 8, w_ * 0.64, 14); c.set_source_rgba(*rgb('#6e3b22')); c.fill()
    # table
    c.rectangle(0, 1180, W, H - 1180); c.set_source_rgba(*rgb('#b97c48')); c.fill()
    for i in range(10):
        y = 1210 + i * 70
        c.move_to(0, y); c.curve_to(300, y + 10, 700, y - 10, W, y + 6)
        c.set_source_rgba(*rgb('#8f5a30', 0.45)); c.set_line_width(4); c.stroke()
    c.rectangle(0, 1170, W, 22); c.set_source_rgba(*rgb('#93603a')); c.fill()
    # woven tray (nia)
    ellipse(c, 540, 1330, 470, 125); c.set_source_rgba(0.3, 0.18, 0.08, 0.25); c.fill()
    ellipse(c, 540, 1310, 460, 118); c.set_source_rgba(*rgb('#d9a961')); c.fill()
    for r_ in range(1, 9):
        ellipse(c, 540, 1310, 460 * r_ / 9, 118 * r_ / 9)
        c.set_source_rgba(*rgb('#a9783a', 0.5)); c.set_line_width(4); c.stroke()
    ellipse(c, 540, 1310, 460, 118); c.set_source_rgba(*rgb('#8a5a2a')); c.set_line_width(10); c.stroke()
    r = random.Random(8)
    for i in range(70):
        a = r.uniform(0, 2 * math.pi); rr = r.uniform(0.55, 0.95)
        small_grain(c, 540 + math.cos(a) * 440 * rr, 1310 + math.sin(a) * 105 * rr, 9, r.uniform(-1.5, 1.5), col=(1, 1, 0.98))

BG = {}
def bg():
    if 'k' not in BG:
        BG['k'] = make_bg(kitchen_bg)
    return BG['k']

FEET = 1262   # y of feet on the tray
S = 270       # character size

def gao_y(s=S):
    return FEET - 74 * s / 100

def nep_y(s=S):
    return FEET - 74 * s / 100

# ================================================================ scenes
def scene1(c, t, dur=5.0):
    c.set_source_surface(bg()); c.paint()
    gx = 320
    look = ease((t - 1.3) / 0.4)
    grain(c, gx, gao_y() + 3 * math.sin(t * 2), S, eyes=1 if not (3.4 < t < 3.55) else 0.1, smile=0.4, look=look)
    # Nep falls in and bounces
    p = (t - 0.5) / 0.7
    nx = 770
    if p < 0:
        ny = -300
        sq = 1.0
    elif p < 1:
        ny = lerp(-300, nep_y(), p * p)
        sq = 1.0
    else:
        q = t - 1.2
        ny = nep_y() - abs(math.sin(q * 7)) * 90 * math.exp(-q * 3)
        sq = 1 - 0.18 * math.exp(-q * 6) * abs(math.cos(q * 7))
    nep(c, nx, ny, S, eyes=1, smile=0.9 if t > 1.6 else 0.5, look=-ease((t - 1.6) / 0.4), squash=sq)
    if t > 1.8:
        qa = ease((t - 1.8) / 0.3)
        qmark(c, gx + 60, gao_y() - 330 - 10 * math.sin(t * 4), 110, qa)
    title_text(c, 'HẠT GẠO #1', ease((t - 0.0) / 0.25), 300, 60, col='#a0521f')
    caption(c, 'Hai anh em… mà khác nhau dữ vậy?', ease((t - 0.05) / 0.25) * (1 - ease((t - (dur - 0.5)) / 0.35)), y=440, size=58)
    dip(c, t, dur, fin=0.05)

def scene2(c, t, dur=6.0):
    c.set_source_surface(bg()); c.paint()
    gx = 320
    wave = t * 7 if 0.3 < t < 2.0 else 0
    p = ease((t - 2.0) / 1.0)
    nx = lerp(770, 535, p)
    hug = t > 3.0
    grain(c, gx, gao_y() + 3 * math.sin(t * 2), S, eyes=-1 if hug else 1, smile=1.0, wave=wave, arm_up=0.8 if hug else 0)
    nep(c, nx, nep_y() - (abs(math.sin(t * 9)) * 25 if 2.0 < t < 3.0 else 0), S, eyes=-1 if hug else 1, smile=1.0,
        arm_up=1.0 if t > 2.0 else 0, look=-1)
    if hug:
        for i in range(5):
            ph = ((t - 3.0) * 0.6 + i / 5) % 1
            heart(c, 430 + (i - 2) * 90 + 15 * math.sin(t * 3 + i), gao_y() - 280 - ph * 260, 20, math.sin(ph * math.pi) * 0.9)
    caption(c, 'Hạt Gạo gặp người anh em mới: Hạt Nếp!', cap_alpha(t, dur, 0.2), y=440)
    dip(c, t, dur)

def scene3(c, t, dur=6.5):
    c.set_source_surface(bg()); c.paint()
    # Gao tries to walk away; distance grows in tugs
    tug = max(0.0, t - 0.6)
    d = 35 + 110 * ease(tug / 2.0) + 40 * abs(math.sin(tug * 2.5)) * min(1, tug)
    d += 60 * ease((t - 3.5) / 1.5)
    gx = 700 - 210 - d
    nx = 700
    lean = -0.22 * min(1, tug)
    # strands from Gao's right side to Nep's left side
    strands(c, gx + 0.25 * S, gao_y() + 15, nx - 0.33 * S, nep_y() + 15, t, n=4)
    grain(c, gx, gao_y(), S, rot=lean, eyes=1.0, smile=0.0, arm_up=0.0, look=1, squash=1.03)
    drop(c, gx - 100, gao_y() - 95, 20)
    nep(c, nx, nep_y() + 2 * math.sin(t * 3), S, eyes=-1, smile=1.0, arm_up=1.0, look=-1)
    caption(c, 'Nhưng mà… Hạt Nếp dính quá trời!', cap_alpha(t, dur, 0.2), y=440)
    dip(c, t, dur)

def scene4(c, t, dur=6.0):
    c.set_source_surface(bg()); c.paint()
    if t < 2.4:
        # big pull, stretching far
        pull = ease(t / 2.0)
        gx = lerp(260, 205, pull) + 6 * math.sin(t * 30) * pull
        nx = lerp(700, 850, pull)
        strands(c, gx + 0.25 * S, gao_y() + 15, nx - 0.33 * S, nep_y() + 15, t, n=5, sag=30)
        grain(c, gx, gao_y(), S, rot=-0.35 * pull, eyes=0.1 if pull > 0.5 else 1, smile=0.0, arm_up=0.3, squash=1 + 0.05 * pull)
        drop(c, gx - 100, gao_y() - 100, 22)
        nep(c, nx, nep_y(), S, rot=0.15 * pull, eyes=1, smile=0.3, arm_up=0.5, look=-1, sweat=pull > 0.6)
    else:
        # boing! snap back, spin together into the middle
        q = t - 2.4
        snap = ease(q / 0.45)
        cx = 540
        spin = q * 7 * math.exp(-q * 0.6) if q < 3 else 0
        r_ = lerp(300, 120, snap)
        a = spin
        gx, gy = cx - r_ * math.cos(a), gao_y() - 40 * math.sin(a) * (q < 2.5)
        nx, ny = cx + r_ * math.cos(a), nep_y() + 40 * math.sin(a) * (q < 2.5)
        strands(c, min(gx, nx) + 0.25 * S, (gy + ny) / 2 + 15, max(gx, nx) - 0.25 * S, (gy + ny) / 2 + 10, t, n=4, sag=10)
        dizzy = q > 2.0
        grain(c, gx, gy, S, rot=0.25 * math.sin(q * 8) * (1 - min(1, q / 3)), eyes=0.1 if dizzy else 1, smile=0.3)
        nep(c, nx, ny, S, rot=-0.25 * math.sin(q * 8) * (1 - min(1, q / 3)), eyes=0.1 if dizzy else 1, smile=0.3)
        if dizzy:
            for i in range(5):
                ang = t * 4 + i * 2 * math.pi / 5
                star4(c, cx + math.cos(ang) * 240, gao_y() - 300 + math.sin(ang) * 40, 22, 0.9, col=(1, 0.85, 0.3))
        if 0.3 < q < 0.9:
            title_text(c, 'BOING!', 1 - ease((q - 0.6) / 0.3), 1000, 110, col='#c0562e')
    caption(c, 'Kéo cỡ nào cũng không ra!', cap_alpha(t, dur, 0.2), y=440)
    dip(c, t, dur)

def scene5(c, t, dur=7.0):
    c.set_source_surface(bg()); c.paint()
    cx, cy = 540, 1130
    pop = ease((t - 1.1) / 0.5)
    bounce = abs(math.sin((t - 1.1) * 5)) * 22 * max(0, 1 - (t - 1.1) / 1.6) if t > 1.1 else 0
    hy = cy - 90 - pop * 130 - bounce
    if t > 1.0:
        grain(c, cx - 140, hy, 235, eyes=-1 if t < 4 else 1, smile=1.0, wave=t * 7 if t > 3.2 else 0)
        nep(c, cx + 140, hy, 235, eyes=-1, smile=1.0, arm_up=1.0 if t > 2.0 else 0)
    banh_tet(c, cx, cy, 720, 280, ease(t / 1.0))
    if t > 1.4:
        for i in range(8):
            ang = i * math.pi / 4 + t * 0.8
            star4(c, cx + math.cos(ang) * 420, cy - 90 + math.sin(ang) * 260, 16 + 8 * math.sin(t * 5 + i), 0.85 * ease((t - 1.4) / 0.5))
    caption(c, 'Thôi thì… dính luôn, thành đòn bánh tét!', cap_alpha(t, dur, 0.4), y=440)
    dip(c, t, dur)

def end_bg(c):
    g = cairo.RadialGradient(540, 1000, 100, 540, 1000, 1200)
    g.add_color_stop_rgba(0, *rgb('#fff6e3')); g.add_color_stop_rgba(1, *rgb('#f1d9b0'))
    c.set_source(g); c.paint()
    r = random.Random(3)
    for i in range(40):
        ellipse(c, r.uniform(0, W), r.uniform(0, H), r.uniform(20, 60), r.uniform(20, 60)); c.set_source_rgba(1, 0.9, 0.7, 0.12); c.fill()

EB = {}
def scene6(c, t, dur=4.5):
    if 'e' not in EB:
        EB['e'] = make_bg(end_bg)
    c.set_source_surface(EB['e']); c.paint()
    cx, cy = 540, 1120
    grain(c, cx - 110, cy - 165 + 3 * math.sin(t * 2), 180, eyes=1, smile=1.0, wave=t * 7)
    nep(c, cx + 110, cy - 165 + 3 * math.sin(t * 2 + 1), 180, eyes=-1, smile=1.0, arm_up=1.0)
    banh_tet(c, cx, cy, 560, 220, 1.0)
    title_text(c, 'Mỗi hạt một tính,', ease((t - 0.2) / 0.5), 560, 68, col='#8a4317')
    title_text(c, 'ở cạnh nhau', ease((t - 0.45) / 0.5), 660, 68, col='#8a4317')
    title_text(c, 'mới thành bánh ngon.', ease((t - 0.7) / 0.5), 760, 68, col='#8a4317')
    title_text(c, 'Theo dõi để xem tập sau nhé!', ease((t - 1.3) / 0.5), 1450, 48, col='#5a3a1c')
    dip(c, t, dur, fin=0.45, fout=0.6)

SCENES = [(scene1, 5.0), (scene2, 6.0), (scene3, 6.5), (scene4, 6.0), (scene5, 7.0), (scene6, 4.5)]
