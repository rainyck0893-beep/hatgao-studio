"""Tập 8 – Hạt Gạo làm ông già Noel, bản 30 giây (Duet 21/12, làm lại theo góp ý của Minh: kịch bản rõ đầu đuôi).
Mở: Hạt Nếp treo vớ ước có quà → Hạt Gạo quyết làm ông già Noel bí mật → hộp quà to hơn vớ, 3 lần nhét không vô →
lao bằng đầu, kẹt trong vớ → sáng hôm sau Hạt Nếp kéo ra: "Ông già Noel… là cậu hả?!" → người tặng quà thành món quà."""
import math
import numpy as np, cv2
import cairocffi as cairo
from core import ease, lerp
from fx import pop_text, caption_pop
from dao_cu import day_den
from ep01_hatnep import banh_tet
from nang_cap import INK, gao2, nep2, bot, hau_ky, ve_chu_len, _el
import boi_canh as BC

HN = BC.THONG_TIN['san_vuon_chieu']['huong_nang']
NX, NY = 575, 1245                    # đinh treo vớ (trên cọc tre)
GY = 1480                             # tâm Hạt Gạo khi đứng
MOC = [(0, (330, 1400), (540, 1150), 2.0), (1.5, (470, 1380), (540, 1150), 1.45), (5.0, (470, 1380), (540, 1150), 1.45),
       (5.4, (330, 1420), (540, 1150), 1.95), (6.3, (330, 1420), (540, 1150), 1.95), (6.75, (420, 1380), (540, 1150), 1.5),
       (7.05, (470, 1290), (540, 1000), 2.7), (7.35, (470, 1290), (540, 1000), 2.7), (7.7, (620, 1360), (540, 1150), 1.45),
       (11.6, (720, 1370), (540, 1150), 1.35), (14.0, (700, 1330), (540, 1080), 1.55)]


def mu_noel(c, x, y, s, rot=0.0, sq=1.0, sup=0.0, t=0.0, bay=0.0):
    """Nón ông già Noel QUÁ KHỔ chụp lên nón lá. sup 0..1: sụp xuống che mắt. Toạ độ như gao2."""
    c.save(); c.translate(x, y); c.rotate(rot); k = s / 100.0; c.scale(k / math.sqrt(sq), k * sq)
    by = -74 + 66 * sup; lac = 0.25 * math.sin(t * 6) + bay
    c.move_to(-60, by); c.curve_to(-50, by - 70, 10, by - 120, 70 + 30 * lac, by - 95 + 20 * lac)
    c.curve_to(30, by - 70, 50, by - 30, 60, by); c.close_path()
    g = cairo.LinearGradient(-60, 0, 60, 0); g.add_color_stop_rgba(0, 0.85, 0.12, 0.14, 1); g.add_color_stop_rgba(1, 0.62, 0.05, 0.1, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.35, 0.05, 0.05, 1); c.set_line_width(2.4); c.stroke()
    for i in range(9):            # vành lông trắng xù
        _el(c, -66 + i * 16.5, by + 3 * math.sin(i * 2.1), 13, 15); c.set_source_rgba(1, 0.98, 0.95, 1); c.fill()
    _el(c, 72 + 30 * lac, by - 93 + 20 * lac, 17, 17); c.set_source_rgba(1, 0.98, 0.95, 1); c.fill_preserve()
    c.set_source_rgba(0.6, 0.55, 0.5, 1); c.set_line_width(1.6); c.stroke()
    c.restore()


def hop_qua(c, x, y, w, rot=0.0, mo=0.0):
    """Hộp quà đỏ nơ vàng, (x, y) = tâm đáy. mo 0..1: nắp bật lên."""
    c.save(); c.translate(x, y); c.rotate(rot)
    c.rectangle(-w / 2, -w * 0.8, w, w * 0.8); c.set_source_rgba(0.2, 0.55, 0.32, 1); c.fill_preserve()
    c.set_source_rgba(0.1, 0.25, 0.15, 1); c.set_line_width(3); c.stroke()
    c.rectangle(-w * 0.08, -w * 0.8, w * 0.16, w * 0.8); c.set_source_rgba(1, 0.82, 0.25, 1); c.fill()
    c.translate(0, -w * 0.8 - 90 * mo); c.rotate(-0.5 * mo)
    c.rectangle(-w * 0.56, -w * 0.18, w * 1.12, w * 0.18); c.set_source_rgba(0.15, 0.45, 0.26, 1); c.fill_preserve()
    c.set_source_rgba(0.1, 0.25, 0.15, 1); c.stroke()
    for sd in (-1, 1):
        _el(c, sd * w * 0.16, -w * 0.25, w * 0.16, w * 0.09); c.set_source_rgba(1, 0.78, 0.2, 1); c.fill_preserve()
        c.set_source_rgba(0.6, 0.4, 0.05, 1); c.set_line_width(2); c.stroke()
    c.restore()


def coc_tre(c):
    c.rectangle(NX - 28, NY - 90, 20, 1575 - NY + 90); c.set_source_rgba(0.62, 0.55, 0.3, 1); c.fill()
    for yy in range(NY - 60, 1560, 90):
        c.rectangle(NX - 30, yy, 24, 5); c.set_source_rgba(0.45, 0.4, 0.2, 1); c.fill()


def vo(c, t, keo=0.0, phong=0.0, lac=0.0, den=0.0, da=0.0):
    """Vớ Noel đỏ treo ở đinh (NX, NY). keo: giãn dài; phong: phồng; den 0..1: quấn dây đèn; da: chân đạp làm đèn sáng."""
    c.save(); c.translate(NX, NY); c.rotate(lac); c.scale(1 + 0.22 * phong, 1 + 0.45 * keo)
    c.move_to(-62, 40); c.line_to(-62, 190); c.curve_to(-62, 255, 10, 262, 70, 258); c.curve_to(125, 255, 128, 200, 90, 190)
    c.curve_to(70, 185, 62, 180, 62, 150); c.line_to(62, 40); c.close_path()
    g = cairo.LinearGradient(-62, 0, 62, 0); g.add_color_stop_rgba(0, 0.88, 0.14, 0.16, 1); g.add_color_stop_rgba(1, 0.6, 0.05, 0.09, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.32, 0.04, 0.05, 1); c.set_line_width(3); c.stroke()
    for yy in (110, 165):          # sọc trắng
        c.rectangle(-60, yy, 120, 12); c.set_source_rgba(1, 0.96, 0.92, 0.9); c.fill()
    for i in range(8):             # cổ vớ lông trắng
        _el(c, -66 + i * 19, 22 + 4 * math.sin(i * 1.7), 16, 22); c.set_source_rgba(1, 0.98, 0.95, 1); c.fill()
    if den > 0:
        for j, yy in enumerate((70, 140, 205)):
            if den > j / 3:
                day_den(c, -70, 80 + 30 * (j == 2), yy - 25, t * (1 + 3 * da), vong=18, so=5, nhay=True)
    c.restore()


def chan_kech(c, t, x, y, s):
    """Hai chân que đạp loạn ló khỏi miệng vớ (Hạt Gạo cắm đầu bên trong)."""
    k = s / 100
    for sd, ph in ((-1, 0), (1, 1.9)):
        a = math.sin(t * 20 + ph)
        x0, y0 = x + sd * 14 * k, y; x1, y1 = x0 + sd * (18 + 26 * a) * k, y - (50 + 14 * a) * k
        c.move_to(x0, y0); c.curve_to(x0 + sd * 10 * k, y0 - 20 * k, x1, y1 + 15 * k, x1, y1)
        c.set_source_rgba(0.98, 0.95, 0.88, 1); c.set_line_width(13 * k); c.set_line_cap(1); c.stroke_preserve()
        c.set_source_rgba(*INK); c.set_line_width(5 * k); c.stroke()
        _el(c, x1 + sd * 5 * k, y1 - 4 * k, 12 * k, 9 * k); c.set_source_rgba(*INK); c.fill()
        for q in range(3):
            c.move_to(x1 + sd * (22 + 8 * q) * k, y1 - (12 - 10 * q) * k); c.line_to(x1 + sd * (36 + 8 * q) * k, y1 - (16 - 12 * q) * k)
            c.set_source_rgba(1, 1, 1, 0.8 * abs(a)); c.set_line_width(3 * k); c.stroke()


def tt(t):
    g = dict(x=240, y=GY, rot=0, sq=1, bc='vui', look=(1, 0), ta=(0, 0), tp=(0, 0), chan='dung', ndy=0, sup=0.0, mh=0, an=False)
    h = dict(x=0, y=0, rot=0, hien=False)                     # hộp quà (tâm đáy)
    v = dict(keo=0, phong=0, lac=0.02 * math.sin(t * 2), den=0, da=0)
    m = dict(gan=True, x=0, y=0, rot=0)                       # nón Noel
    if t < 2.2:          # rón rén đẩy hộp
        p = ease(t / 2.2); g.update(x=lerp(160, 330, p), y=GY - 5 * abs(math.sin(t * 5)), bc='thich' if t < 1.3 else 'to_mo', tp=(0.35, 0), ta=(0.35, 0))
        h.update(x=g['x'] + 120, y=1565, hien=True)
    elif t < 3.6:        # LẦN 1: ôm hộp nhảy lên nhét vào miệng vớ → đụng cổ vớ, dội ra
        j = BC.nhay(t, 2.2, cao=200, bay=0.55)
        g.update(x=330 + 50 * min(1, (t - 2.2) * 2), y=GY + j['dy'], sq=j['squash'], ndy=j['non_dy'], bc='thich', tp=(0.6, 0), ta=(0.6, 0),
                 chan='bay' if j['bay'] else 'dung')
        hx = g['x'] + 115; hy = g['y'] + 85
        if t > 2.68:
            hx -= 40 * math.sin(min(1, (t - 2.68) / 0.25) * math.pi)
        h.update(x=hx, y=min(1565, hy), hien=True)
        if 2.68 < t < 3.1:
            v['lac'] += 0.08 * math.sin((t - 2.68) * 25) * (3.1 - t)
        if t > 3.1:
            g.update(bc='ngai', look=(1, -0.4))
    elif t < 5.0:        # LẦN 2: hộp kê trên miệng vớ, nhảy lên đè → vớ giãn rồi bật văng
        if t < 4.2:
            p = (t - 3.6) / 0.6
            g.update(x=lerp(380, 560, ease(min(1, p))), y=GY - 260 * math.sin(math.pi * min(1, p)) if p < 0.5 else lerp(GY - 260, NY - 170, ease((p - 0.5) * 2)) if p < 1 else NY - 170,
                     bc='tu_hao', chan='bay' if p < 1 else 'dung', ta=(1, 0), tp=(1, 0))
            if p > 1:
                g['y'] = NY - 170 + 60 * math.sin(min(1, (t - 4.2 + 0.6) * 2) * math.pi)
            h.update(x=NX + 8, y=NY + 45, hien=True)
            if t > 3.95:
                v['keo'] = 0.35 * math.sin(min(1, (t - 3.95) / 0.3) * math.pi / 2)
                g['y'] = NY - 175 + 0.35 * 200 * min(1, (t - 3.95) / 0.3); h['y'] = NY + 45 + 70 * min(1, (t - 3.95) / 0.3)
        else:            # bật văng ra
            p = min(1, (t - 4.2) / 0.55)
            v['keo'] = 0.35 * (1 - p) * math.cos(p * 9)
            g.update(x=lerp(NX, 300, p), y=lerp(NY - 175, GY + 18, p) - 320 * math.sin(math.pi * p), rot=-4 * p, bc='hoang', chan='bay', ndy=-30 * math.sin(math.pi * p))
            h.update(x=lerp(NX + 8, 790, p), y=lerp(NY + 45, 1565, p) - 300 * math.sin(math.pi * p), rot=5 * p, hien=True)
            if t > 4.75:
                g.update(x=300, y=GY + 18, rot=0, chan='ngoi', bc='nham', sq=1 - 0.2 * math.exp(-(t - 4.75) * 9), ndy=0)
                h.update(x=790, y=1565, rot=0)
    elif t < 6.6:        # khoảng lặng: nhìn máy quay, gật đầu, nón sụp che mắt
        h.update(x=790, y=1565, hien=True)
        g.update(x=300, y=GY, look=(0, 0.2))
        if t < 5.5:
            g.update(bc='nham', look=(0.3, 0.2))
        elif t < 6.1:
            g.update(bc='tu_hao', y=GY + 6 * math.sin((t - 5.5) * 20), sup=min(1, (t - 5.7) * 4) if t > 5.7 else 0, ta=(-1, 0), tp=(-1, 0))
        else:
            g.update(bc='tu_hao', sup=max(0, 1 - (t - 6.1) * 3), tp=(1, 0), x=lerp(300, 230, ease((t - 6.1) / 0.5)))
    elif t < 7.6:        # LẦN 3: chạy lấy đà, lao bằng đầu (nón sụp che mắt) → cắm vào vớ
        h.update(x=790, y=1565, hien=True)
        if t < 6.95:
            p = (t - 6.6) / 0.35; g.update(x=lerp(230, 380, p), y=GY - 12 * abs(math.sin(t * 16)), bc='tu_hao', sup=min(1, p * 1.5), ta=(-1, 0), tp=(-1, 0), chan='bay')
        else:
            p = min(1, (t - 6.95) / 0.55)
            g.update(x=lerp(380, NX, p), y=lerp(GY - 30, NY + 60, p) - 220 * math.sin(math.pi * p * 0.9), rot=math.pi * 0.95 * ease(p), bc='hoang',
                     sup=1 if t < 7.1 else 0, chan='bay', ta=(1, 0), tp=(1, 0), mh=2)
            if t > 7.1:
                m.update(gan=False, x=lerp(g['x'], NX - 18, ease(min(1, (t - 7.1) / 0.45))), y=lerp(g['y'] - 60, NY - 105, ease(min(1, (t - 7.1) / 0.45))) - 120 * math.sin(math.pi * min(1, (t - 7.1) / 0.45)),
                         rot=-0.3 + 2.2 * min(1, (t - 7.1) / 0.45))
            g['an'] = p >= 1
    else:                # kẹt trong vớ
        h.update(x=790, y=1565, hien=True, mo=0.0)
        g.update(an=True); m.update(gan=False, x=NX - 18, y=NY - 105, rot=1.9)
        v['phong'] = 0.35 * math.exp(-(t - 7.6) * 5) * math.cos((t - 7.6) * 30) + 0.06
        v['lac'] += 0.05 * math.sin(t * 9)
    nep = None
    if t > 9.0:          # Hạt Nếp ngái ngủ đi ra
        nx = lerp(1150, 885, ease(min(1, (t - 9.0) / 0.9)))
        bc = 'ngai' if t < 9.9 else ('to_mo' if t < 11.0 else ('cuoi' if t < 13.6 else 'vui'))
        nep = dict(x=nx, y=GY + 5 - 8 * abs(math.sin(t * 7)) * (t < 9.9), bc=bc, tp=(0.9, 0) if 10.9 < t < 11.6 or 11.9 < t < 13.4 else (0, 0))
        if t > 11.0:
            h['mo'] = ease(min(1, (t - 11.0) / 0.35))
        if t > 11.9:
            v['den'] = min(1, (t - 11.9) / 0.9); v['da'] = 1 if t > 12.8 else 0
    return g, h, v, m, nep


def proj(cam, x, y):
    Z, (cx, cy) = cam['zoom'], cam['tam_zoom']
    return (x - cam['may_x'] - cx) * Z + cx + cam['rung'][0], (y - cy) * Z + cy + cam['rung'][1]


def dem(img, cam, t):
    """Biến chiều tà thành đêm Noel: tối xanh, quầng đèn ấm quanh vớ."""
    f = img.astype(np.float32) * np.float32([0.74, 0.55, 0.48]) + np.float32([18, 6, 0])
    x, y = proj(cam, NX + 60, NY + 180)
    yy, xx = np.mgrid[0:1920:8, 0:1080:8].astype(np.float32)
    q = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * (380 * max(1, cam['zoom'] * 0.8)) ** 2))
    q = cv2.resize(q, (1080, 1920))[..., None]
    f = f * (1 + 0.6 * q) + q * np.float32([0, 22, 48])
    return np.clip(f, 0, 255).astype(np.uint8)


def bong_thoai(c, text, x, y, dx, dy):
    from core import rrect, ghi_hop_chu
    c.select_font_face('Montserrat', 0, 1); c.set_font_size(54)
    ls = text.split('\n'); w = max(c.text_extents(l)[4] for l in ls) + 70; h = 68 * len(ls) + 40
    c.move_to(x + 10, y + h / 2 - 6); c.line_to(dx, dy); c.line_to(x + 80, y + h / 2 - 6); c.close_path()
    c.set_source_rgba(1, 0.99, 0.95, 1); c.fill()
    rrect(c, x - w / 2, y - h / 2, w, h, 34); c.set_source_rgba(1, 0.99, 0.95, 1); c.fill_preserve()
    c.set_source_rgba(0.42, 0.2, 0.06, 1); c.set_line_width(5); c.stroke()
    ghi_hop_chu(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, text, '#4a2f17', '#fffcf2', 'bong_thoai')
    for i, l in enumerate(ls):
        c.move_to(x - c.text_extents(l)[4] / 2, y - h / 2 + 74 + i * 68); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.show_text(l)




def _st(t):
    """Trạng thái mặc định (vớ treo, không hộp, không Hạt Nếp)."""
    g = dict(x=-300, y=GY, rot=0, sq=1, bc='vui', look=(1, 0), ta=(0, 0), tp=(0, 0), chan='dung', ndy=0, sup=0.0, mh=0, an=False)
    h = dict(x=0, y=1565, rot=0, hien=False, mo=0.0)
    v = dict(keo=0, phong=0, lac=0.02 * math.sin(t * 2), den=0, da=0)
    m = dict(gan=True, x=0, y=0, rot=0)
    return g, h, v, m


def tt_mo_dau(t):
    """Cảnh 2 (8 s): Hạt Nếp treo vớ, ước quà, đi ngủ → Hạt Gạo nảy ý, đội nón Noel, đẩy hộp quà ra."""
    g, h, v, m = _st(t)
    nep = None
    if t < 4.9:
        if t < 3.5:
            nep = dict(x=790, y=GY + 5, bc='thich' if t < 1.4 else ('vui' if t < 2.6 else 'to_mo'), look=(-1, -0.3), tp=(0, 0),
                       ta=(0.85, 0) if t < 1.2 else (0.4 * (1 + math.sin(t * 8)), 0) if t < 1.5 else (0, 0))
            if t < 1.3:
                v['lac'] += 0.12 * math.sin(t * 9) * (1.3 - t)
        else:
            p = (t - 3.5) / 1.4
            nep = dict(x=lerp(790, 1260, ease(p)), y=GY + 5 - 8 * abs(math.sin(t * 7)), bc='ngai', look=(1, 0), tp=(0, 0), ta=(0.9 * (t < 4.0), 0))
    if t > 3.9:              # Hạt Gạo rón rén ló ra từ bên trái
        p = min(1, (t - 3.9) / 0.9)
        g.update(x=lerp(-80, 230, ease(p)), y=GY - 8 * abs(math.sin(t * 9)) * (p < 1), bc='to_mo', look=(1, -0.2))
        if t > 5.3:
            g.update(bc='thich', ta=(0.9, 0), tp=(0.9, 0), y=GY - 40 * math.sin(min(1, (t - 5.3) / 0.35) * math.pi))
        m['gan'] = t > 6.55
        if not m['gan']:      # nón Noel rơi từ trên xuống
            q = min(1, max(0, (t - 5.9) / 0.65))
            m.update(x=g['x'], y=lerp(g['y'] - 900, g['y'] - 30, q * q), rot=0.6 * (1 - q))
        if 6.55 < t < 7.2:
            g.update(sup=1.0 if t < 6.95 else 1 - (t - 6.95) * 4, bc='ngai' if t < 6.95 else 'tu_hao', ta=(0, 0), tp=(1, 0) if t > 6.9 else (0, 0),
                     sq=1 - 0.15 * math.exp(-(t - 6.55) * 10))
        elif t >= 7.2:
            g.update(bc='tu_hao', ta=(-1, 0), tp=(-1, 0))
    if t > 7.3:              # hộp quà trượt vào từ trái, Hạt Gạo chạy về đứng sau hộp
        p = ease(min(1, (t - 7.3) / 0.7))
        h.update(hien=True, x=lerp(-120, 280, p)); g.update(x=lerp(230, 160, p), bc='thich', ta=(0.35, 0), tp=(0.35, 0))
    return g, h, v, m, nep


def tt_sang(t):
    """Cảnh 4 (12 s): sáng hôm sau. Hạt Nếp ra, thấy vớ đạp → kéo Hạt Gạo ra → mở quà → câu chốt → câu hỏi."""
    g, h, v, m = _st(t)
    h.update(x=750, hien=True)
    POP = 4.4
    if t < POP:
        g['an'] = True; m.update(gan=False, x=NX - 18, y=NY - 105, rot=1.9)
        v['lac'] += 0.05 * math.sin(t * 9)
        if t > 3.9:
            v['keo'] = 0.4 * ease((t - 3.9) / 0.5)
    else:
        p = min(1, (t - POP) / 0.6)
        v['keo'] = 0.4 * math.exp(-(t - POP) * 6) * math.cos((t - POP) * 25)
        if p < 1:
            g.update(x=lerp(NX, 400, p), y=lerp(NY + 40, GY + 18, p) - 200 * math.sin(math.pi * p), rot=math.pi * 0.95 * (1 - p),
                     bc='hoang', chan='bay', mh=2)
            m.update(gan=False, x=lerp(NX - 18, g['x'], p), y=lerp(NY - 105, g['y'] - 60, p) - 120 * math.sin(math.pi * p), rot=1.9 * (1 - p))
        else:
            k = t - POP - 0.6
            g.update(x=400, y=GY + 18, chan='ngoi', sq=1 - 0.22 * math.exp(-k * 9), bc='nham', look=(1, -0.2),
                     sup=0.75 if k < 0.9 else max(0, 0.75 - (k - 0.9) * 3), tp=(1, 0) if 0.8 < k < 1.2 else (0, 0))
            if t > 6.2:
                g.update(bc='tu_hao' if t < 7.3 else 'cuoi', ta=(0.5, 0) if t > 7.3 else (0, 0))
            if t > 8.6:       # đứng dậy vẫy chào
                g.update(chan='dung', y=GY - 10 * abs(math.sin(t * 6)), bc='cuoi', look=(0, 0.2), ta=(0.9 + 0.1 * math.sin(t * 10), 0), sq=1)
                if 10.2 < t < 11.0:   # nón Noel lại sụp che mắt
                    g.update(sup=min(1, (t - 10.2) * 5) if t < 10.7 else 1 - (t - 10.7) * 3, bc='nham', ta=(0, 0), tp=(1, 0))
    nx = lerp(1250, 870, ease(min(1, t / 1.6)))
    bc = 'ngai' if t < 1.9 else ('hoang' if t < 3.7 else ('to_mo' if t < 5.2 else ('thich' if t < 6.9 else 'cuoi')))
    ta = (0, 0)
    if 3.7 < t < 4.5:
        nx = lerp(870, 700, ease(min(1, (t - 3.7) / 0.35))) if t < 4.4 else 700; ta = (0.95, 0)
    elif 4.4 <= t < 5.0:
        nx = lerp(700, 870, ease((t - 4.4) / 0.6))
    if 5.0 < t < 5.6:
        ta = (0.7, 0); h['mo'] = ease(min(1, (t - 5.0) / 0.4))
    elif t >= 5.6:
        h['mo'] = 1.0
    if t > 8.6:
        ta = (0.9 + 0.1 * math.sin(t * 10 + 1), 0)
    nep = dict(x=nx, y=GY + 5 - 8 * abs(math.sin(t * 7)) * (t < 1.6), bc=bc, look=(-1, 0) if t < 8.6 else (0, 0.2), tp=(0, 0), ta=ta,
               rot=-0.25 * math.exp(-(t - 4.4) * 4) if t > 4.4 else 0)
    return g, h, v, m, nep


def ve(T, cam, st, chu, sang=False):
    g, h, v, m, nep = st
    chop = 1.0 if (T % 3.1) < 0.12 else 0.0

    def nv(c):
        coc_tre(c)
        vo(c, T, v['keo'], v['phong'], v['lac'], v['den'], v['da'])
        if g['an']:
            chan_kech(c, T, NX + 4, NY + 14 - 10 * v['phong'] + 40 * v['keo'], 165)
        c.save(); _el(c, NX - 6, NY, 7, 7); c.set_source_rgba(0.3, 0.3, 0.32, 1); c.fill(); c.restore()
        if h['hien']:
            if h.get('mo', 0) > 0:
                banh_tet(c, h['x'] + 20, h['y'] - 125 - 70 * h['mo'], 180, 70, min(1, h['mo'] * 1.4))
            hop_qua(c, h['x'], h['y'], 150, h['rot'], h.get('mo', 0))
        if nep:
            nep2(c, nep['x'], nep['y'], 100, nep['bc'], nep.get('look', (-1, 0)), chop, tay_t=nep['ta'], tay_p=nep['tp'], rot=nep.get('rot', 0), t=T)
        if not g['an'] and g['x'] > -250:
            gao2(c, g['x'], g['y'], 110, g['bc'], g['look'], chop, g['ta'], g['tp'], g['chan'], g['sq'], g['rot'], g['ndy'], t=T, mo_hoi=g['mh'])
        if m['gan'] and not g['an'] and g['x'] > -250:
            mu_noel(c, g['x'], g['y'] + g['ndy'] * 1.1, 110, g['rot'], g['sq'], g['sup'], T)
        elif not m['gan']:
            mu_noel(c, m['x'], m['y'], 110, m['rot'], 1, 0, T, bay=0.3)
        if not sang:
            bot(c, NX + 10, NY + 30, T, 16.55, n=40, luc=1.2, seed=8, mau=(1, 0.95, 0.9))
            bot(c, 790, 1565, T, 13.75, n=24, luc=0.8, seed=4, mau=(0.75, 0.6, 0.42))
        else:
            bot(c, NX + 10, NY + 60, T, 22.4, n=50, luc=1.3, seed=9, mau=(1, 0.95, 0.9))
            bot(c, 400, 1580, T, 23.0, n=26, luc=0.8, seed=5, mau=(0.75, 0.6, 0.42))
    bong = [(g['x'], 1562, 44, 10, 0.4)] if (not g['an'] and g['y'] > GY - 40 and g['x'] > -250) else []
    if h['hien']:
        bong.append((h['x'], 1568, 80, 12, 0.45))
    if nep:
        bong.append((nep['x'], 1562, 40, 10, 0.4))
    if sang:
        img = BC.lay('san_vuon').ve(T, ve_nhan_vat=nv, bong=bong, huong_nang=BC.THONG_TIN['san_vuon']['huong_nang'], co_nv=1.2, **cam)
        img = hau_ky(img, (700, 300), T, tia=0.12)
    else:
        img = BC.lay('san_vuon_chieu').ve(T, ve_nhan_vat=nv, bong=bong, huong_nang=HN, co_nv=1.2, **cam)
        img = dem(hau_ky(img, (230, 820), T, tia=0.12), cam, T)
    return ve_chu_len(img, lambda c: chu(c, cam, st))


MOC_MO = [(0, (680, 1360), (540, 1150), 2.3), (2.6, (690, 1360), (540, 1150), 2.2), (3.7, (650, 1370), (540, 1150), 1.9),
          (4.6, (250, 1420), (540, 1180), 2.0), (5.4, (230, 1430), (540, 1200), 2.6), (6.2, (230, 1400), (540, 1150), 2.3),
          (7.2, (260, 1410), (540, 1150), 2.0), (8.0, (330, 1400), (540, 1150), 2.0)]
MOC_SANG = [(0, (760, 1380), (540, 1150), 1.6), (1.8, (720, 1360), (540, 1150), 1.9), (3.6, (680, 1360), (540, 1150), 1.9),
            (4.3, (620, 1360), (540, 1150), 1.5), (5.2, (640, 1400), (540, 1170), 1.6), (6.6, (640, 1410), (540, 1170), 1.62),
            (8.4, (640, 1400), (540, 1160), 1.6), (12.0, (640, 1400), (540, 1150), 1.65)]


def scene_mo(c, t, dur):      # 1 s chớp trước: vớ đạp loạn, HẢ?! rồi TUA LẠI
    def chu(c, cam, st):
        pop_text(c, 'HẢ?!', 330, 640, t, 0.0, 0.45, 110, stroke='#6b3410', bg='#ff6b6b')
        if t > 0.5:
            pop_text(c, 'TUA LẠI…', 420, 470, t, 0.5, 0.6, 86, stroke='#2c3e50', bg='#dfe6e9')
            c.set_source_rgba(1, 1, 1, 0.25)
            for i in range(9):
                yy = (i * 230 + t * 2600) % 1920; c.rectangle(0, yy, 1080, 6); c.fill()
    st = tt(8.6 + 0.2 * t)
    cam = BC.may(t, [(0, (590, 1330), (540, 1080), 2.2 - 0.2 * t)])
    return ve(t, cam, st, chu)


def scene_dau(c, t, dur):     # 8 s: vì sao Hạt Gạo làm ông già Noel
    st = tt_mo_dau(t); T = 1.0 + t
    cam = BC.may(t, MOC_MO, rung=BC.rung(t, 6.55, 8))

    def chu(c, cam, st):
        nep = st[4]
        caption_pop(c, 'Đêm Noel, Hạt Nếp treo vớ\nchờ ông già Noel', t, 0.15, 3.9, size=52)
        if nep and 1.4 < t < 3.5:
            hx, hy = proj(cam, nep['x'] - 20, nep['y'] - 75)
            bong_thoai(c, 'Ông già Noel ơi…\ncho con quà nha!', 560, 790, hx, hy)
        pop_text(c, 'Ý HAY!', 560, 800, t, 5.3, 0.9, 100, stroke='#6b3410', bg='#ffd35a')
        caption_pop(c, 'Hạt Gạo quyết làm\nông già Noel bí mật!', t, 4.6, 8.0, size=52)
    return ve(T, cam, st, chu)


def scene_gag(c, t, dur):     # 9 s: hộp to hơn vớ, 3 lần nhét → kẹt
    st = tt(t); T = 9.0 + t
    cam = BC.may(t, MOC, rung=BC.rung(t, 7.5, 20) if t > 7 else (BC.rung(t, 4.75, 10) if t > 4.5 else BC.rung(t, 2.7, 7)))

    def chu(c, cam, st):
        caption_pop(c, 'Nhưng hộp quà…\nto hơn cái vớ!', t, 0.1, 2.6, size=52)
        pop_text(c, 'LẦN 1', 300, 690, t, 2.2, 0.7, 84, stroke='#6b3410', bg='#9ad0ff')
        pop_text(c, 'BỊCH!', 790, 900, t, 2.75, 0.7, 92, stroke='#6b3410', bg='#ffd35a')
        pop_text(c, 'LẦN 2', 300, 690, t, 3.6, 0.6, 84, stroke='#6b3410', bg='#9ad0ff')
        pop_text(c, 'BOING!', 740, 1230, t, 4.22, 0.8, 100, stroke='#6b3410', bg='#ff9f43')
        pop_text(c, 'LẦN 3!', 620, 760, t, 5.6, 0.9, 92, stroke='#6b3410', bg='#ff6b6b')
        pop_text(c, 'KẸT!', 380, 640, t, 7.62, 0.9, 120, stroke='#6b3410', bg='#ff6b6b')
    return ve(T, cam, st, chu)


def scene_sang(c, t, dur):    # 12 s: sáng hôm sau, kết và câu hỏi
    st = tt_sang(t); T = 18.0 + t
    cam = BC.may(t, MOC_SANG, rung=BC.rung(t, 4.45, 14) if t > 4.3 else (0, 0))

    def chu(c, cam, st):
        nep = st[4]
        caption_pop(c, 'Sáng hôm sau…', t, 0.1, 2.0, size=60)
        if 2.0 < t < 3.9:
            hx, hy = proj(cam, nep['x'] + 5, nep['y'] - 60)
            bong_thoai(c, 'Quà…\nbiết đạp?!', 720, 800, hx, hy)
        pop_text(c, 'PỐC!', 690, 800, t, 4.4, 0.8, 110, stroke='#6b3410', bg='#ffd35a')
        if 5.4 < t < 7.4:
            hx, hy = proj(cam, nep['x'] + 5, nep['y'] - 60)
            bong_thoai(c, 'Ông già Noel…\nlà cậu hả?!', 660, 800, hx, hy)
        caption_pop(c, 'Người tặng quà…\nlại thành món quà!', t, 7.2, 9.3, size=54)
        caption_pop(c, 'Ai làm ông già Noel cho bạn?\nTheo dõi để xem tập sau!', t, 9.4, 11.9, size=46)
    return ve(T, cam, st, chu, sang=True)


SCENES = [(scene_mo, 1.0), (scene_dau, 8.0), (scene_gag, 9.0), (scene_sang, 12.0)]
MOOD = 'vui'
SU_KIEN = [(0.06, 'hoang@gao'), (0.55, 'vut', 0.8),
           (1.15, 'go', 0.4), (1.45, 'go', 0.3), (2.6, 'e@nep', 0.8), (4.6, 'hayza@nep', 0.7), (5.4, 'go', 0.25), (5.75, 'go', 0.25),
           (6.3, 'ting', 0.8), (6.35, 'oa@gao'), (7.55, 'pop', 0.8), (7.9, 'hihi@gao', 0.6), (8.4, 'vut', 0.6),
           (9.6, 'go', 0.3), (10.1, 'go', 0.3), (10.6, 'go', 0.3), (11.3, 'vut', 0.6), (11.75, 'pop', 0.6), (12.15, 'e@gao'),
           (12.65, 'vut'), (13.27, 'pop', 0.9), (13.4, 'hoang@gao'), (13.8, 'bom', 0.5), (14.6, 'hayza@gao'),
           (15.7, 'go', 0.5), (15.9, 'go', 0.6), (16.05, 'vut', 1.0),
           (18.4, 'oa@nep', 0.6), (20.1, 'hoang@nep', 0.8), (21.9, 'vut', 0.6), (22.42, 'pop', 1.0), (22.5, 'oa@gao'),
           (23.05, 'bom', 0.5), (23.1, 'pop', 0.7), (23.5, 'ting', 0.7), (23.7, 'e@nep'), (24.6, 'hihi@gao', 0.7),
           (25.3, 'haha@nep'), (26.7, 'ting', 0.6), (29.6, 'ting', 0.4)]
AO_NHAC = 'noel'
NHAC_CHU_DE = [(0.0, 'nhan'), (1.0, 'chu_ky'), (2.9, 'nen', 15.6), (15.6, 'chu_ky_hut'), (17.4, 'nen', 27.4), (27.4, 'ket')]
NHAC, NEN, LANG, NEN_KIEU = 0.55, 0.6, [], None
