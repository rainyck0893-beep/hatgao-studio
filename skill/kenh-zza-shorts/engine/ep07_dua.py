"""Tập 7 "Trái Dừa thành kẹo" (Duet 22/12, 30 giây, khung Tập 8 + hái xoài).
Móc câu: Hạt Gạo kẹt trong khay kẹo dừa, Hạt Nếp giơ cây cán → TUA LẠI → Hạt Gạo muốn tự làm kẹo dừa Bến Tre →
LẦN 1 húc đầu vào trái dừa (CỐC!) → LẦN 2 bê dừa ném xuống, dừa nảy rơi trúng đầu (BẸP!) → LẦN 3 đứng trên dừa nện chày:
dừa nứt, nước dừa phun thành vòi hất Hạt Gạo lên trời, rơi trúng khay kẹo của Hạt Nếp (người làm kẹo thành kẹo) →
câu chốt + cách làm kẹo dừa → cú đuôi: cắn kẹo dính răng, sợi kẹo giật Hạt Gạo ngã lại vào khay như khung đầu."""
import math, random
import cairocffi as cairo
from core import ease, lerp
from fx import pop_text, caption_pop
from dao_cu import sao_choang
from core import coconut
from nang_cap import gao2, nep2, bot, hau_ky, ve_chu_len
import boi_canh as BC

GX, GY, GS = 650, 1434, 175            # Hạt Gạo đứng
DX, DY, DR = 470, 1490, 72             # trái dừa nằm dưới đất (tâm, bán kính)
TREN = DY - DR - 126 + 10              # tâm Hạt Gạo khi đứng trên trái dừa
KX, KW = 900, 270                      # khay kẹo dừa (tâm x, rộng), mặt kẹo y = 1478
NX, NY, NS = 1100, 1455, 150           # Hạt Nếp
KET_Y = 1428                           # tâm Hạt Gạo khi kẹt trong khay
CX0 = 330                              # cây chày nằm sẵn dưới gốc dừa
G1, G2, G3 = 5.45, 9.4, 13.75          # ba cú: húc, dừa rơi trúng đầu, nện chày


def _el(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def trai_dua(c, x, y, r, rot=0.0, nut=0.0):
    """Trái dừa xiêm xanh. nut 0..1: vết nứt lan; ≥ 1: nắp bật, lộ cơm dừa trắng."""
    c.save(); c.translate(x, y); c.rotate(rot)
    _el(c, 0, 0, r, r * 0.93)
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, 4, 0, 0, r * 1.1)
    g.add_color_stop_rgba(0, 0.86, 0.9, 0.45, 1); g.add_color_stop_rgba(0.55, 0.6, 0.72, 0.25, 1); g.add_color_stop_rgba(1, 0.42, 0.52, 0.16, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(4); c.stroke()
    _el(c, -r * 0.38, -r * 0.42, r * 0.18, r * 0.12); c.set_source_rgba(1, 1, 1, 0.45); c.fill()
    if nut < 1:                                 # núm nâu ba cánh + cuống trên đỉnh
        for k in range(3):
            a = -math.pi / 2 + (k - 1) * 0.9
            _el(c, 14 * math.cos(a), -r * 0.86 + 6 * math.sin(a), 12, 7); c.set_source_rgba(0.5, 0.34, 0.16, 1); c.fill()
        c.move_to(0, -r * 0.9); c.line_to(5, -r * 0.9 - 22); c.set_source_rgba(0.42, 0.3, 0.14, 1); c.set_line_width(7); c.stroke()
    if 0 < nut < 1:
        n = int(2 + 6 * nut); c.move_to(-4, -r * 0.85)
        for i in range(n):
            c.line_to((14 if i % 2 else -10) + i * 3, -r * 0.85 + (i + 1) * r * 0.2)
        c.set_source_rgba(0.15, 0.1, 0.05, 1); c.set_line_width(4); c.stroke()
    if nut >= 1:
        _el(c, 0, -r * 0.62, r * 0.62, r * 0.2); c.set_source_rgba(1, 0.99, 0.94, 1); c.fill_preserve()
        c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(3); c.stroke()
        _el(c, 0, -r * 0.62, r * 0.4, r * 0.11); c.set_source_rgba(0.75, 0.9, 1, 0.9); c.fill()
    c.restore()


def chay(c, x, y, ang, L=230):
    """Chày gỗ giã (x, y) = đầu cầm, ang = góc từ đầu cầm tới đầu nện."""
    c.save(); c.translate(x, y); c.rotate(ang)
    c.move_to(0, -11); c.line_to(L * 0.55, -13); c.line_to(L, -24); c.line_to(L, 24); c.line_to(L * 0.55, 13); c.line_to(0, 11)
    c.close_path()
    g = cairo.LinearGradient(0, -24, 0, 24); g.add_color_stop_rgba(0, 0.82, 0.62, 0.4, 1); g.add_color_stop_rgba(1, 0.55, 0.37, 0.2, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(3.5); c.stroke()
    c.restore()


def khay(c, phan, lom=0.0, cat=0.0):
    """Khay kẹo dừa đang trải cho nguội. phan 'sau' = lòng khay + mặt kẹo, 'truoc' = vành trước (che phần chìm)."""
    x0, x1, yt, yb = KX - KW / 2, KX + KW / 2, 1478, 1560
    if phan == 'sau':
        c.rectangle(x0 + 10, yt - 26, KW - 20, 40); c.set_source_rgba(0.62, 0.4, 0.2, 1); c.fill()
        c.rectangle(x0 + 10, yt - 26, KW - 20, 9); c.set_source_rgba(0.8, 0.58, 0.32, 0.9); c.fill()
        for i in range(1, 5):
            if cat * 5 > i:
                xx = x0 + 10 + i * (KW - 20) / 5
                c.move_to(xx, yt - 26); c.line_to(xx, yt + 12); c.set_source_rgba(0.38, 0.22, 0.1, 0.9); c.set_line_width(3); c.stroke()
        return
    c.move_to(x0, yt); c.line_to(x1, yt); c.line_to(x1 - 16, yb); c.line_to(x0 + 16, yb); c.close_path()
    g = cairo.LinearGradient(0, yt, 0, yb); g.add_color_stop_rgba(0, 0.78, 0.56, 0.3, 1); g.add_color_stop_rgba(1, 0.56, 0.37, 0.18, 1)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(4); c.stroke()
    for k in range(3):
        c.move_to(x0 + 14, yt + 20 + k * 20); c.line_to(x1 - 14, yt + 20 + k * 20)
        c.set_source_rgba(0.42, 0.27, 0.12, 0.35); c.set_line_width(3); c.stroke()
    if lom > 0:                                  # kẹo trào quanh chỗ Hạt Gạo chìm
        for dx, rr in ((-58, 26), (-22, 32), (22, 30), (58, 24)):
            _el(c, KX + dx, yt - 4, rr * lom, 14 * lom); c.set_source_rgba(0.62, 0.4, 0.2, 1); c.fill()
        _el(c, KX - 30, yt - 10, 14 * lom, 4 * lom); c.set_source_rgba(0.95, 0.8, 0.55, 0.8); c.fill()


def keo_vien(c, x, y, s=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    for sd in (-1, 1):
        c.move_to(sd * 22, 0); c.line_to(sd * 42, -14); c.line_to(sd * 42, 14); c.close_path()
        c.set_source_rgba(0.98, 0.97, 0.92, 1); c.fill_preserve(); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(2.5); c.stroke()
    c.rectangle(-24, -15, 48, 30); c.set_source_rgba(0.98, 0.97, 0.92, 1); c.fill_preserve(); c.stroke()
    c.rectangle(-16, -10, 32, 20); c.set_source_rgba(0.62, 0.4, 0.2, 1); c.fill()
    c.restore()


def cay_can(c, x, y, ang):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.rectangle(-70, -13, 140, 26); c.set_source_rgba(0.93, 0.8, 0.58, 1); c.fill_preserve()
    c.set_source_rgba(0.29, 0.18, 0.09, 1); c.set_line_width(3); c.stroke()
    for sd in (-1, 1):
        c.rectangle(sd * 70 + (0 if sd > 0 else -26), -6, 26, 12); c.set_source_rgba(0.75, 0.55, 0.32, 1); c.fill_preserve(); c.stroke()
    c.restore()


def voi_nuoc(c, x, y0, y1, t, a=1.0):
    """Vòi nước dừa phun thẳng lên từ y0 (miệng dừa) tới y1 (đỉnh)."""
    if y0 - y1 < 10:
        return
    h = y0 - y1; c.move_to(x - 18, y0)
    for k in range(9):
        q = k / 8; c.line_to(x - 18 - 42 * q + 6 * math.sin(t * 30 + k), y0 - h * q)
    for k in range(8, -1, -1):
        q = k / 8; c.line_to(x + 18 + 42 * q + 6 * math.sin(t * 27 + k * 1.7), y0 - h * q)
    c.close_path()
    g = cairo.LinearGradient(x - 60, 0, x + 60, 0)
    g.add_color_stop_rgba(0, 0.62, 0.85, 1, 0.85 * a); g.add_color_stop_rgba(0.5, 0.97, 1, 1, 0.95 * a); g.add_color_stop_rgba(1, 0.6, 0.82, 0.98, 0.85 * a)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(0.25, 0.45, 0.65, 0.8 * a); c.set_line_width(3); c.stroke()
    rng = random.Random(3)
    for i in range(16):                           # vương miện giọt nước ở đỉnh
        an = rng.uniform(math.pi * 1.05, math.pi * 1.95); d = 40 + 70 * ((t * 2.2 + i * 0.13) % 1)
        _el(c, x + d * math.cos(an) * 1.4, y1 + 20 + d * math.sin(an) * 0.6 + 40 * ((t * 2.2 + i * 0.13) % 1) ** 2, 8, 11)
        c.set_source_rgba(0.75, 0.92, 1, 0.9 * a); c.fill()


def _nhay(T, t0, x0, x1, y0, y1, cao, bay=0.5):
    j = BC.nhay(T, t0, cao=cao, bay=bay); p = min(1, max(0, (T - t0 - 0.25) / bay))
    return lerp(x0, x1, ease(p)), lerp(y0, y1, ease(p)) + j['dy'], j


def S(T):
    g = dict(x=GX, y=GY, bc='vui', look=(0, 0), ta=(0, 0), tp=(0, 0), chan='dung', sq=1.0, rot=0.0, ndy=0.0, ntilt=0.0, mh=0, sao=False,
             bun=0.0, ket=False, an=None)
    n = dict(x=NX, bc='vui', look=(-1, 0), ta=(0.35, 0), tp=(0.35, 0), can=None, sq=1.0)
    d = dict(x=DX, y=DY, rot=0.0, nut=0.0)
    ch = dict(x=CX0, y=1548, ang=math.pi + 0.05)          # chày: đầu cầm (x, y), góc
    voi, keo = None, None
    tay_g = None
    # ---------------- Hạt Gạo + trái dừa + chày
    if T < 2.4:
        g.update(bc='to_mo', look=(-1, 0.3))
    elif T < 4.35:
        w = 0.4 + 0.3 * math.sin(T * 12)
        g.update(bc='thich', look=(-0.3, -0.2), ta=(w, 0), tp=(w, 0), y=GY - 14 * abs(math.sin(T * 6)))
    elif T < 5.0:
        g.update(bc='tu_hao', look=(-1, 0), ta=(-1, 0), tp=(-1, 0))
    elif T < G1:            # LẦN 1: lao đầu vào trái dừa
        p = ease((T - 5.0) / (G1 - 5.0)); g.update(x=lerp(GX, DX + DR + 52, p), rot=-0.35 * p, bc='tu_hao', look=(-1, 0),
                                                    y=GY - 10 * abs(math.sin(T * 18)))
    elif T < 6.0:           # bật ngược, ngã ngồi
        p = (T - G1) / 0.55; g.update(x=lerp(DX + DR + 52, GX + 20, p), y=lerp(GY, GY + 18, p) - 90 * math.sin(math.pi * p),
                                      rot=0.5 * math.sin(math.pi * p), bc='hoang', chan='bay')
        d['rot'] = 0.12 * math.sin((T - G1) * 25) * math.exp(-(T - G1) * 4)
    elif T < 6.9:
        g.update(x=GX + 20, y=GY + 18, chan='ngoi', bc='nham', sao=True, ntilt=0.25, look=(math.cos(T * 7), math.sin(T * 7)))
    elif T < 7.6:           # bê trái dừa lên đầu
        p = ease((T - 6.9) / 0.7); g.update(x=lerp(GX + 20, DX + 60, p), bc='tu_hao', look=(-1, 0), y=GY - 10 * abs(math.sin(T * 16)))
        if T > 7.35:
            g.update(ta=(1, 0), tp=(1, 0), mh=1); d.update(x=g['x'], y=lerp(DY, g['y'] - 175, ease((T - 7.35) / 0.25)))
    elif T < 8.3:           # LẦN 2: giơ trái dừa, run run
        g.update(x=DX + 60 + 4 * math.sin(T * 40), bc='nham', ta=(1, 0), tp=(1, 0), mh=2, look=(0, -1), sq=0.94)
        d.update(x=g['x'], y=g['y'] - 175, rot=0.05 * math.sin(T * 30))
    elif T < 8.55:          # ném xuống đất
        p = (T - 8.3) / 0.25; g.update(x=DX + 60, bc='tu_hao', ta=(0.3, 0), tp=(0.3, 0), look=(0, 0.6))
        d.update(x=DX + 60, y=lerp(GY - 175, DY, p * p))
    elif T < G2:            # dừa nảy cao rồi rơi xuống… ngay đầu
        p = (T - 8.55) / (G2 - 8.55); g.update(x=DX + 60, bc='to_mo' if p < 0.55 else 'hoang', look=(0, -1), ta=(0.2, 0), tp=(0.2, 0))
        yy = DY - 760 * math.sin(math.pi * p) if p < 0.5 else lerp(DY - 760, GY - 150, ((p - 0.5) * 2) ** 2)
        d.update(x=DX + 60, y=yy, rot=6 * p)
    elif T < 10.55:         # BẸP: Hạt Gạo dẹp lép dưới trái dừa
        k = T - G2; sq = 0.3 + 0.05 * math.sin(k * 20) * math.exp(-k * 5)
        g.update(x=DX + 60, sq=sq, y=1560 - 72 * 1.75 * sq, bc='nham', ndy=10)
        d.update(x=DX + 60, y=1560 - 126 * sq - 40 - DR * 0.75)
        if T > 10.2:
            p = ease((T - 10.2) / 0.35); d.update(x=lerp(DX + 60, DX, p), y=lerp(d['y'], DY, p), rot=-2 * p)
    elif T < 11.0:          # bung lại hình
        k = (T - 10.55) / 0.45; sq = 1 + (0.3 - 1) * math.exp(-k * 5) * math.cos(k * 9)
        g.update(x=DX + 60, sq=sq, y=1560 - 72 * 1.75 * min(1.2, sq), bc='nham', look=(0, 0))
    elif T < 11.6:          # chạy đi lấy chày
        p = ease((T - 11.0) / 0.6); g.update(x=lerp(DX + 60, CX0 - 60, p), bc='thich', look=(-1, 0), y=GY - 12 * abs(math.sin(T * 16)))
    elif T < 12.2:          # vác chày về, leo lên trái dừa
        p = ease((T - 11.6) / 0.6); g.update(x=lerp(CX0 - 60, DX + 20, p), bc='tu_hao', look=(1, -0.3), y=GY - 12 * abs(math.sin(T * 16)),
                                             ta=(0.6, 0), tp=(0.6, 0))
        tay_g = 'vac'
    elif T < 12.75:
        x, y, j = _nhay(T, 12.2, DX + 20, DX, GY, TREN, 140, bay=0.45)
        g.update(x=x, y=y, sq=j['squash'], ndy=j['non_dy'], chan='bay' if j['bay'] else 'dung', bc='tu_hao', ta=(0.6, 0), tp=(0.6, 0))
        tay_g = 'vac'
    elif T < 13.55:         # LẦN 3: giơ chày cao, khoảng lặng nhìn thẳng máy quay
        g.update(x=DX, y=TREN, bc='tu_hao' if T < 13.1 else 'thich', ta=(1, 0), tp=(1, 0), look=(0, 0.1), sq=1.03)
        tay_g = 'gio'
    elif T < G3:
        g.update(x=DX, y=TREN + 6, bc='tu_hao', ta=(0.1, 0), tp=(0.1, 0), look=(0, 1), sq=0.95)
        tay_g = 'nen'
    elif T < 15.75:         # BỐP → nước dừa phun, Hạt Gạo bay lên rồi rơi vào khay kẹo
        k = T - G3
        d.update(nut=min(1.0, k / 0.18) if k < 0.2 else 1.0)
        if k < 0.2:
            g.update(x=DX, y=TREN + 4, bc='hoang', look=(0, 1), sq=0.9); tay_g = 'nen'
        elif k < 0.9:       # vòi nước đẩy thẳng lên
            p = (k - 0.2) / 0.7; yy = lerp(TREN, 640, 1 - (1 - p) ** 2)
            g.update(x=DX + 6 * math.sin(T * 30), y=yy, bc='hoang', chan='bay', ta=(1, 0), tp=(1, 0), look=(0, 0), ndy=-30 * p)
            voi = (DX, DY - DR * 0.6, yy + 110)
        else:               # vòng cung sang khay kẹo
            p = (k - 0.9) / (15.75 - G3 - 0.9)
            g.update(x=lerp(DX, KX, ease(p)), y=lerp(640, KET_Y, p * p) - 160 * math.sin(math.pi * p), rot=4.4 * p,
                     bc='hoang', chan='bay', ta=(1, 0), tp=(1, 0))
            voi = (DX, DY - DR * 0.6, lerp(750, DY - DR * 0.6, min(1, p * 1.4)))
    elif T < 20.5:          # kẹt trong khay kẹo
        k = T - 15.75
        g.update(x=KX, y=KET_Y + 20 * math.exp(-k * 6) * math.cos(k * 14), ket=True, bun=min(0.85, k * 3), chan='bay',
                 bc='hoang' if k < 0.9 else ('nham' if T < 18.3 else ('hoang' if T > 19.2 else 'to_mo')),
                 look=(1, -0.2) if T < 19.2 else (1, -0.6), ta=(0.9 + 0.1 * math.sin(T * 20), 0), tp=(0.9, 0), mh=1 if T > 18.5 else 0)
        if T > 20.0:        # Hạt Nếp nhổ ra: PỐC
            p = (T - 20.0) / 0.5; g.update(ket=p < 0.35, y=lerp(KET_Y, KET_Y - 260, math.sin(math.pi * min(1, p) * 0.9)),
                                           x=lerp(KX, KX - 140, p), bc='hoang', chan='bay', bun=0.95, rot=-0.6 * p)
    elif T < 27.15:
        bx = KX - 230
        g.update(x=bx, bun=1.0)
        if T < 20.85:
            p = (T - 20.5) / 0.35; g.update(y=lerp(GY - 140, GY, p * p), chan='bay', rot=-0.6 * (1 - p), bc='hoang')
        elif T < 22.6:
            g.update(bc='thich' if T > 21.2 else 'to_mo', ta=(0.8, 0), look=(-0.3, -0.5), tp=(0.1, 0))
        elif T < 24.4:
            g.update(bc='to_mo', look=(1, 0.3))
        elif T < 25.0:
            g.update(bc='thich', look=(1, 0), tp=(0.6, 0)); keo = (bx + 60, GY + 10, 0.0)
        elif T < 26.6:      # cắn kẹo → dính răng, kéo dài sợi kẹo
            k = T - 25.0; L = min(1, k / 1.2)
            g.update(bc='nham' if k > 0.4 else 'thich', mh=2 if k > 0.6 else 0, tp=(0.4, 0), look=(1, 0),
                     x=bx - 10 * L, y=GY + 3 * math.sin(T * 35) * (k > 0.6))
            keo = (bx + 70 + 190 * L, GY + 15 - 10 * L, 0.2 * L); g['an'] = keo
        else:               # sợi kẹo co giật, kéo Hạt Gạo lao về khay
            p = (T - 26.6) / 0.55; xx = lerp(bx - 10, KX, ease(min(1, p)))
            g.update(x=xx, y=lerp(GY, KET_Y, min(1, p) ** 2) - 130 * math.sin(math.pi * min(1, p)), rot=1.2 * p, bc='hoang', chan='bay',
                     ta=(1, 0), tp=(1, 0))
            if p > 0.95:
                g.update(ket=True, rot=0.0, y=KET_Y)
    else:                   # lại kẹt trong khay như khung đầu
        k = T - 27.15
        g.update(x=KX, y=KET_Y + 18 * math.exp(-k * 6) * math.cos(k * 14), ket=True, bun=1.0, chan='bay',
                 bc='hoang' if (k < 0.8 or T > 29.3) else 'nham', look=(1, -0.4), ta=(0.9 + 0.1 * math.sin(T * 20), 0), tp=(0.9, 0))
    # chày đi theo tay
    if tay_g == 'vac':
        ch.update(x=g['x'] - 40, y=g['y'] - 30, ang=-0.25)
    elif tay_g == 'gio':
        ch.update(x=g['x'] + 10, y=g['y'] - 60, ang=-1.45 - 0.1 * math.sin(T * 6))
    elif tay_g == 'nen':
        ch.update(x=g['x'] + 30, y=g['y'] + 10, ang=1.25)
    elif T >= 11.6 and T < 12.2:
        pass
    elif T >= G3 + 0.2:
        k = T - G3 - 0.2
        if k < 1.9:         # chày văng riêng, rơi xuống cạnh dừa
            p = k / 1.9; ch.update(x=lerp(DX - 60, DX - 250, p), y=lerp(TREN, 1548, p * p) - 300 * math.sin(math.pi * p), ang=1.25 + 9 * p)
        else:
            ch.update(x=DX - 250, y=1548, ang=1.25 + 9)
    elif T >= 11.6:
        ch.update(x=CX0 - 100, y=g['y'] - 30, ang=-0.25)
    if T >= G3 + 0.18:
        d['nut'] = 1.0
    # ---------------- Hạt Nếp
    if T < 2.4:
        n.update(bc='vui', look=(-1, 0.4), ta=(0.5 + 0.2 * math.sin(T * 8), 0))
    elif T < 15.75:
        n.update(bc='to_mo' if 5.4 < T < 6.4 or 9.3 < T < 10.0 else 'vui', look=(-1, 0), ta=(0.5 + 0.2 * math.sin(T * 8), 0))
        if 14.0 < T < 15.75:
            n.update(bc='hoang', look=(-1, -1))
    elif T < 20.5:
        n.update(bc='hoang' if T < 16.5 else ('to_mo' if T < 18.3 else 'thich'), look=(-1, 0), x=NX - (40 if T > 18.3 else 0))
        if T > 18.3:
            n['can'] = (NX - 95, NY - 40, -0.35 + 0.15 * math.sin(T * 5)); n.update(ta=(0.8, 0), tp=(0.8, 0))
        if T > 20.0:
            n.update(can=None, bc='tu_hao', ta=(1, 0), tp=(1, 0), x=NX - 60, sq=0.95)
    elif T < 27.15:
        n.update(x=NX - 50, bc='cuoi' if T < 22.6 else ('vui' if T < 24.4 else 'cuoi'), look=(-1, 0))
        if 22.6 < T < 24.4:
            n.update(ta=(0.6 + 0.3 * math.sin(T * 14), 0), look=(-1, 0.5))
        if 24.0 < T < 24.6:
            keo = (lerp(NX - 110, KX - 100, ease((T - 24.0) / 0.6)), GY + 10, 0.0); n.update(ta=(0.7, 0))
    else:
        n.update(x=NX - 50, bc='cuoi' if T < 29.2 else 'hoang', look=(-1, 0))
        if T > 29.2:
            n['can'] = (NX - 140, NY - 40, -0.35); n.update(ta=(0.8, 0), tp=(0.8, 0), bc='tu_hao')
    cat = 0.0 if T < 22.8 else min(1.0, (T - 22.8) / 1.2)
    lom = 0.0 if T < 15.75 else 1.0
    return dict(g=g, n=n, d=d, ch=ch, voi=voi, keo=keo, cat=cat, lom=lom)


def proj(cam, x, y):
    Z, (cx, cy) = cam['zoom'], cam['tam_zoom']
    return (x - cam['may_x'] - cx) * Z + cx + cam['rung'][0], (y - cy) * Z + cy + cam['rung'][1]


def bong_thoai(c, text, x, y, dx, dy):
    from core import rrect, ghi_hop_chu
    c.select_font_face('Montserrat', 0, 1); c.set_font_size(54)
    ls = text.split('\n'); w = max(c.text_extents(l)[4] for l in ls) + 70; h = 68 * len(ls) + 40
    bx = max(x - w / 2 + 40, min(x + w / 2 - 120, dx - 40))
    c.move_to(bx, y + h / 2 - 6); c.line_to(dx, dy); c.line_to(bx + 70, y + h / 2 - 6); c.close_path()
    c.set_source_rgba(1, 0.99, 0.95, 1); c.fill()
    rrect(c, x - w / 2, y - h / 2, w, h, 34); c.set_source_rgba(1, 0.99, 0.95, 1); c.fill_preserve()
    c.set_source_rgba(0.42, 0.2, 0.06, 1); c.set_line_width(5); c.stroke()
    ghi_hop_chu(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, text, '#4a2f17', '#fffcf2', 'bong_thoai')
    for i, l in enumerate(ls):
        c.move_to(x - c.text_extents(l)[4] / 2, y - h / 2 + 74 + i * 68); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.show_text(l)


def ve(T, cam, st, chu):
    g, n, d, ch = st['g'], st['n'], st['d'], st['ch']
    chop = 1.0 if (T % 3.1) < 0.12 else 0.0

    def nv(c):
        coconut(c, 40, 1575, 900, 40)
        khay(c, 'sau', cat=st['cat'])
        ve_dua = lambda: trai_dua(c, d['x'], d['y'], DR, d['rot'], d['nut'])
        dua_truoc = d['y'] < g['y'] - 60          # dừa trên đầu Hạt Gạo thì vẽ sau thân
        if not dua_truoc:
            ve_dua()
        if st['voi']:
            voi_nuoc(c, *st['voi'], T)
        nep2(c, n['x'], NY, NS, n['bc'], n['look'], chop, n['ta'], n['tp'], 'dung', n['sq'], 0.0, t=T)
        if n['can']:
            cay_can(c, *n['can'])
        if g['an']:                               # sợi kẹo dừa dẻo từ miệng tới viên kẹo
            kx, ky, kr = g['an']; mx, my = g['x'] + 28, g['y'] + 24
            c.move_to(mx, my); c.curve_to((mx + kx) / 2, my + 30, (mx + kx) / 2, ky + 30, kx - 30, ky)
            c.set_source_rgba(0.62, 0.4, 0.2, 1); c.set_line_width(9); c.stroke()
        chay(c, ch['x'], ch['y'], ch['ang'])
        gao2(c, g['x'], g['y'], GS, g['bc'], g['look'], chop, g['ta'], g['tp'], g['chan'], g['sq'], g['rot'], g['ndy'],
             non_tilt=g['ntilt'], t=T, mo_hoi=g['mh'], bun=g['bun'])
        if g['sao']:
            sao_choang(c, g['x'], g['y'] - 175, T)
        if dua_truoc:
            ve_dua()
        if st['keo']:
            keo_vien(c, st['keo'][0], st['keo'][1], 1.0, st['keo'][2])
        khay(c, 'truoc', lom=st['lom'])
        bot(c, DX + DR, 1500, T, G1, n=18, luc=0.6, seed=2, mau=(0.75, 0.6, 0.42))
        bot(c, GX + 20, 1560, T, 6.0, n=14, luc=0.5, seed=3, mau=(0.75, 0.6, 0.42))
        bot(c, DX + 60, 1560, T, 8.55, n=18, luc=0.7, seed=4, mau=(0.75, 0.6, 0.42))
        bot(c, DX + 60, 1560, T, G2, n=30, luc=0.9, seed=5, mau=(0.75, 0.6, 0.42))
        bot(c, DX, DY - 60, T, G3, n=40, luc=1.3, seed=6, mau=(0.8, 0.93, 1.0))
        bot(c, DX, DY - 60, T, G3 + 0.5, n=30, luc=1.1, seed=7, mau=(0.8, 0.93, 1.0))
        bot(c, KX, 1470, T, 15.75, n=34, luc=1.0, seed=8, mau=(0.62, 0.4, 0.2))
        bot(c, KX, 1470, T, 27.15, n=24, luc=0.8, seed=9, mau=(0.62, 0.4, 0.2))
        bot(c, DX - 250, 1556, T, G3 + 2.1, n=12, luc=0.5, seed=10, mau=(0.75, 0.6, 0.42))
    bong = [(40, 1572, 90, 12, 0.4), (KX, 1566, 150, 12, 0.4), (n['x'], 1566, 70, 12, 0.4), (d['x'], 1566, 80, 12, 0.45 if d['y'] > 1400 else 0.25)]
    if g['y'] > GY - 60 and not g['ket']:
        bong.append((g['x'], 1564, 70, 13, 0.42))
    img = BC.lay('vuon_xoai').ve(T, ve_nhan_vat=nv, bong=bong, huong_nang=BC.THONG_TIN['san_vuon']['huong_nang'], co_nv=1.2, **cam)
    img = hau_ky(img, (700, 300), T, tia=0.12)
    return ve_chu_len(img, lambda c: chu(c, cam, st))


def may(T, moc, rung=(0.0, 0.0)):
    cam = BC.may(T, moc, rung=rung)
    cam['may_x'] += 7 * math.sin(T * 0.55); cam['zoom'] *= 1 + 0.012 * math.sin(T * 0.4)
    Z, (cx, cy) = cam['zoom'], cam['tam_zoom']
    hut = 1920 - ((1920 - cy) * Z + cy + cam['rung'][1])
    if hut > 0:
        cam['rung'] = (cam['rung'][0], cam['rung'][1] + hut + 2)
    phai = (1080 - cx - cam['rung'][0]) / Z + cam['may_x'] + cx - 1238
    trai = -150 - ((-cx - cam['rung'][0]) / Z + cam['may_x'] + cx)
    if phai > 0:
        cam['may_x'] -= phai
    elif trai > 0:
        cam['may_x'] += trai
    return cam


MOC_HAI = [(19.4, (960, 1400), (540, 1180), 1.55), (19.7, (960, 1400), (540, 1180), 1.6)]
MOC_DAU = [(1.0, (470, 1470), (540, 1100), 2.6), (1.7, (480, 1460), (540, 1100), 2.45), (2.5, (760, 1390), (540, 1180), 1.3),
           (4.3, (760, 1390), (540, 1180), 1.33), (5.0, (600, 1380), (540, 1150), 1.45), (5.6, (580, 1380), (540, 1150), 1.55),
           (6.9, (600, 1380), (540, 1150), 1.5), (8.2, (560, 1250), (540, 1100), 1.4), (8.9, (560, 1050), (540, 950), 1.2),
           (9.45, (560, 1330), (540, 1150), 1.5), (10.0, (560, 1400), (540, 1180), 1.6)]
MOC_GAG = [(10.0, (560, 1400), (540, 1180), 1.6), (11.0, (450, 1380), (540, 1150), 1.35), (12.2, (440, 1360), (540, 1150), 1.35),
           (12.8, (470, 1300), (540, 1100), 1.5), (13.5, (470, 1250), (540, 1000), 1.9), (13.75, (470, 1300), (540, 1050), 1.7),
           (14.1, (480, 1050), (540, 900), 1.35), (14.4, (480, 760), (540, 800), 2.3), (14.75, (480, 700), (540, 800), 2.4),
           (15.2, (680, 1000), (540, 900), 1.3), (15.75, (860, 1380), (540, 1150), 1.45), (16.5, (950, 1400), (540, 1150), 1.7),
           (18.2, (960, 1400), (540, 1170), 1.7), (19.4, (960, 1400), (540, 1180), 1.55), (20.0, (960, 1400), (540, 1180), 1.6)]
MOC_KET = [(20.0, (960, 1400), (540, 1180), 1.6), (20.9, (850, 1400), (540, 1180), 1.45), (22.6, (860, 1400), (540, 1180), 1.42),
           (24.4, (850, 1420), (540, 1180), 1.55), (25.2, (800, 1400), (540, 1150), 1.7), (26.4, (800, 1400), (540, 1150), 1.8),
           (27.2, (940, 1400), (540, 1180), 1.6), (30.0, (960, 1400), (540, 1180), 1.6)]


def scene_mo(c, t, dur):       # 1 s chớp trước: Hạt Gạo kẹt trong khay kẹo, Hạt Nếp giơ cây cán – HẢ?! rồi TUA LẠI
    T = 19.4 + 0.25 * t

    def chu(c, cam, st):
        pop_text(c, 'HẢ?!', 330, 760, t, 0.0, 0.45, 110, stroke='#6b3410', bg='#ff6b6b')
        if t > 0.5:
            pop_text(c, 'TUA LẠI…', 560, 470, t, 0.5, 0.6, 86, stroke='#2c3e50', bg='#dfe6e9')
            c.set_source_rgba(1, 1, 1, 0.25)
            for i in range(9):
                yy = (i * 230 + t * 2600) % 1920; c.rectangle(0, yy, 1080, 6); c.fill()
    return ve(T, may(T, MOC_HAI), S(T), chu)


def scene_dau(c, t, dur):      # 9 s: muốn làm kẹo dừa, LẦN 1 húc đầu, LẦN 2 dừa rơi trúng đầu
    T = 1.0 + t
    rg = BC.rung(T, G2, 14) if T > 9.0 else BC.rung(T, G1, 9)
    cam = may(T, MOC_DAU, rung=rg)

    def chu(c, cam, st):
        g = st['g']
        if 2.5 < T < 4.35:
            hx, hy = proj(cam, g['x'] - 30, g['y'] - 150)
            bong_thoai(c, 'Tớ sẽ tự làm\nkẹo dừa Bến Tre!', 540, 520, hx, hy)
        caption_pop(c, 'Nhưng trái dừa…\ncứng như đá!', T, 4.4, 6.4, y=330, size=54)
        pop_text(c, 'LẦN 1', 250, 760, T, 5.0, 0.7, 84, stroke='#6b3410', bg='#9ad0ff')
        pop_text(c, 'CỐC!', 300, 1000, T, G1, 0.7, 104, stroke='#6b3410', bg='#ffd35a')
        pop_text(c, 'LẦN 2', 640, 700, T, 7.6, 0.7, 84, stroke='#6b3410', bg='#9ad0ff')
        pop_text(c, 'BẸP!', 680, 1000, T, G2, 0.8, 110, stroke='#6b3410', bg='#ff9f43')
    return ve(T, cam, S(T), chu)


def scene_gag(c, t, dur):      # 10 s: nện chày → vòi nước dừa → rơi vào khay kẹo
    T = 10.0 + t
    rg = BC.rung(T, G3, 22, 0.6) if T < 15.5 else BC.rung(T, 15.75, 12)
    cam = may(T, MOC_GAG, rung=rg)

    def chu(c, cam, st):
        g = st['g']
        pop_text(c, 'LẦN 3!', 700, 540, T, 12.6, 0.6, 92, stroke='#6b3410', bg='#ff6b6b')
        pop_text(c, 'BỐP!', 680, 900, T, G3, 0.3, 124, stroke='#6b3410', bg='#ff6b6b')
        pop_text(c, 'PHỤT!', 640, 1250, T, 14.05, 0.6, 104, stroke='#2c3e50', bg='#9ad0ff')
        pop_text(c, 'BẸP!', 300, 900, T, 15.75, 0.7, 110, stroke='#6b3410', bg='#ff9f43')
        if 16.6 < T < 18.25:
            hx, hy = proj(cam, NX - 20, NY - 95)
            bong_thoai(c, 'Ủa… kẹo dừa\nnhân gạo hả?!', 560, 640, hx, hy)
        pop_text(c, 'HẢ?!', 330, 760, T, 19.4, 0.55, 110, stroke='#6b3410', bg='#ff6b6b')
    return ve(T, cam, S(T), chu)


def scene_ket(c, t, dur):      # 10 s: câu chốt, cách làm kẹo, cú đuôi dính răng, câu hỏi
    T = 20.0 + t
    cam = may(T, MOC_KET, rung=BC.rung(T, 27.15, 10))

    def chu(c, cam, st):
        pop_text(c, 'PỐC!', 660, 760, T, 20.45, 0.5, 100, stroke='#6b3410', bg='#ffd35a')
        caption_pop(c, 'Muốn làm kẹo dừa…\nai ngờ mình thành kẹo!', T, 20.7, 22.7, size=54)
        caption_pop(c, 'Nước cốt dừa + đường\nnấu sệt là ra kẹo dừa!', T, 22.8, 24.85, size=54)
        pop_text(c, 'ƯM ƯM!', 300, 800, T, 25.7, 0.8, 92, stroke='#6b3410', bg='#ff9f43')
        pop_text(c, 'BẸP!', 660, 800, T, 27.15, 0.5, 104, stroke='#6b3410', bg='#ff9f43')
        caption_pop(c, 'Kẹo dừa dẻo hay giòn?\nTheo dõi để xem tập sau!', T, 27.5, 29.9, size=50)
    return ve(T, cam, S(T), chu)


SCENES = [(scene_mo, 1.0), (scene_dau, 9.0), (scene_gag, 10.0), (scene_ket, 10.0)]
MOOD = 'vui'
SU_KIEN = [(0.06, 'hoang@gao'), (0.55, 'vut', 0.8),
           (2.0, 'pop', 0.4), (2.55, 'hihi@gao', 0.7), (3.7, 'e@gao', 0.5), (5.05, 'vut', 0.7), (5.47, 'go', 0.6), (5.5, 'bom', 0.5),
           (5.6, 'hoang@gao', 0.7), (6.02, 'bom', 0.5), (6.3, 'ting', 0.4), (7.0, 'hayza@gao', 0.6), (7.4, 'vut', 0.4),
           (7.9, 'e@gao', 0.6), (8.32, 'vut', 0.6), (8.57, 'go', 0.9), (8.6, 'vut', 0.8), (9.0, 'hoang@gao', 0.7),
           (9.42, 'bom', 1.0), (9.44, 'go', 0.7), (10.6, 'pop', 0.9), (10.75, 'hayza@gao', 0.6), (11.1, 'go', 0.3), (11.3, 'go', 0.3),
           (11.65, 'go', 0.5), (12.25, 'vut', 0.5), (12.72, 'go', 0.5), (13.2, 'hihi@gao', 0.6), (13.6, 'vut', 1.0),
           (13.77, 'go', 1.0), (13.78, 'bom', 1.0), (13.95, 'cheo', 1.0), (14.1, 'vut', 1.0), (14.85, 'hoang@gao', 1.0),
           (15.77, 'bom', 0.9), (15.8, 'pop', 0.8), (16.1, 'hoang@nep', 0.6), (16.7, 'e@nep', 0.7), (18.35, 'vut', 0.4),
           (18.6, 'hihi@nep', 0.6), (19.4, 'hoang@gao', 0.9),
           (20.45, 'pop', 1.0), (20.5, 'vut', 0.6), (20.87, 'bom', 0.5), (21.3, 'hihi@gao', 0.6), (22.0, 'haha@nep', 0.6),
           (23.0, 'pop', 0.4), (23.25, 'pop', 0.4), (23.5, 'pop', 0.4), (23.75, 'pop', 0.4), (24.1, 'vut', 0.4), (24.6, 'ting', 0.5),
           (25.05, 'pop', 0.6), (25.6, 'e@gao', 0.8), (26.0, 'hayza@gao', 0.6), (26.62, 'vut', 0.9), (27.17, 'bom', 0.8),
           (27.2, 'pop', 0.6), (28.3, 'haha@nep', 0.6), (29.3, 'hoang@gao', 0.7)]
NHAC_CHU_DE = [(0.0, 'nhan'), (1.0, 'chu_ky'), (2.9, 'nen', 13.0), (13.05, 'chu_ky_hut'), (14.9, 'truot', 15.75), (16.2, 'nen', 27.4),
               (27.4, 'ket')]
NHAC, NEN, LANG, NEN_KIEU = 0.55, 0.7, [], 'dong_que'
