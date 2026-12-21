"""Hạt Gạo hái xoài, bản 30 giây (Duet 21/12, đội dựng lại bằng code theo khung Tập 8 + bài học mẫu Gemini, Sổ tay 37–38).
Móc câu: Hạt Gạo ngồi choáng, Hạt Nếp trong võng cắn xoài → TUA LẠI → cận trái xoài, Hạt Gạo thèm → LẦN 1 nhảy hụt →
LẦN 2 chồng rổ, nón chạm trái nhưng đổ → LẦN 3 nhờ Chú Trâu húc cây: xoài rơi trúng nón Hạt Gạo, nảy sang võng, Hạt Nếp
đang ngủ chụp được → cú đuôi: húc lần nữa, Trâu ngửa cổ đớp mất trái cuối."""
import math
from core import ease, lerp
from fx import pop_text, caption_pop, zzz
from dao_cu import trau, cay_xoai, trai_xoai, vi_tri_trai_xoai, la_roi, ro_tre, vong, sao_choang
from nang_cap import gao2, nep2, bot, hau_ky, ve_chu_len
import boi_canh as BC

GOC, CAO = (430, 1560), 700                 # gốc cây xoài
GX, GY, GS = 625, 1434, 175                 # Hạt Gạo đứng dưới trái xoài 0
GY2 = 1560 - 3 * 69 - 126                   # tâm Hạt Gạo khi đứng trên chồng 3 rổ
VX0, VX1, VY = 820, 1250, 1290              # võng
NX, NY, NS = 1035, 1290, 140                # Hạt Nếp ngồi trong võng
TS, TX = 120, 195                           # Chú Trâu: cỡ, vị trí lúc húc trúng cây
H1, H2 = 13.75, 25.15                       # hai cú húc
RO0 = 230                                   # chồng rổ để sẵn ở góc sân


def _nhay(T, t0, x0, x1, y0, y1, cao, bay=0.5):
    j = BC.nhay(T, t0, cao=cao, bay=bay); p = min(1, max(0, (T - t0 - 0.25) / bay))
    return lerp(x0, x1, ease(p)), lerp(y0, y1, ease(p)) + j['dy'], j


def S(T):
    g = dict(x=GX, y=GY, bc='vui', look=(0, 0), ta=(0, 0), tp=(0, 0), chan='dung', sq=1.0, rot=0.0, ndy=0.0, ntilt=0.0, mh=0, sao=False)
    n = dict(bc='ngai', look=(0, 0), ta=(0, 0), tp=(0, 0), ngu=True, xoai=False, can=0.0, sq=1.0)
    tr = dict(x=-500, quay=0.0, bc='vui', y=0)
    lac = 0.03 * math.sin(T * 1.1)
    for h, m in ((H1, 0.13), (H2, 0.1)):
        if h < T < h + 1.8:
            lac += m * math.exp(-(T - h) * 2.4) * math.sin((T - h) * 21)
    if 8.9 < T < 9.6:
        lac += 0.02 * math.sin((T - 8.9) * 30)
    cay = dict(lac=lac, con=[T < 14.6, T < 25.5])
    xo = []
    ro = [(RO0, 1560 - 69 * i, 0.0) for i in range(3)]
    # ---------------- Hạt Gạo
    if T < 1.6:
        g.update(bc='to_mo', look=(-0.1, -1))
    elif T < 4.3:
        w = 0.35 + 0.25 * math.sin(T * 13)
        g.update(bc='thich', look=(-0.1, -1), ta=(w, 0), tp=(w, 0), y=GY - 12 * abs(math.sin(T * 6)))
    elif T < 5.0:
        g.update(bc='tu_hao', look=(0, -1))
    elif T < 6.6:          # LẦN 1: nhảy hụt
        j = BC.nhay(T, 5.0, cao=110, bay=0.6)
        g.update(y=GY + j['dy'], sq=j['squash'], ndy=j['non_dy'], bc='tu_hao' if j['bay'] else ('ngai' if T > 5.85 else 'tu_hao'),
                 chan='bay' if j['bay'] else 'dung', look=(0, -1))
        if j['bay']:
            g.update(ta=(1, 0), tp=(1, 0))
    elif T < 7.0:          # chạy đi lấy rổ
        g.update(x=lerp(GX, RO0 + 60, ease((T - 6.6) / 0.4)), y=GY - 14 * abs(math.sin(T * 16)), bc='thich', look=(-1, 0))
    elif T < 7.6:          # bê chồng rổ về
        p = ease((T - 7.0) / 0.6); x = lerp(RO0 + 60, GX - 10, p)
        g.update(x=x, y=GY - 14 * abs(math.sin(T * 16)), bc='tu_hao', ta=(1, 0), tp=(1, 0), look=(1, -0.3))
        ro = [(x, GY - 150 - 69 * i, 0.0) for i in range(3)]
    elif T < 7.8:
        g.update(x=GX - 105, bc='tu_hao', look=(1, -0.5))
        ro = [(GX, 1560 - 69 * i, 0.0) for i in range(3)]
    elif T < 9.4:          # LẦN 2: leo lên chồng rổ, chênh vênh, nón chạm trái xoài
        ro = []
        if T < 8.55:
            x, y, j = _nhay(T, 7.8, GX - 105, GX, GY, GY2, 190)
            g.update(x=x, y=y, sq=j['squash'], ndy=j['non_dy'], chan='bay' if j['bay'] else 'dung', bc='tu_hao', look=(0, -1))
            r = 0.0
        else:
            k = T - 8.55; r = 0.05 * math.sin(k * 9) * min(1.6, 0.4 + k * 1.6)
            g.update(x=GX + 207 * math.sin(r), y=GY2 + 3 * math.sin(T * 30), rot=r * 1.4, bc='thich' if T < 9.1 else 'hoang',
                     ta=(1, 0), tp=(1, 0), look=(0, -1), mo_hoi=1)
            g['mh'] = 1 if T > 9.0 else 0
        ro = [(GX + 69 * i * math.sin(r), 1560 - 69 * i * math.cos(r), r) for i in range(3)]
    elif T < 9.95:         # đổ! 3 rổ văng 3 hướng, Hạt Gạo rơi
        p = (T - 9.4) / 0.55
        g.update(x=lerp(GX, GX - 30, p), y=lerp(GY2 - 20, GY + 18, p * p) - 60 * math.sin(math.pi * p), rot=-1.4 * p,
                 bc='hoang', chan='bay', look=(0, -0.5))
        dich = [(GX - 330, 1560, -2.2, 180), (GX + 330, 1560, 2.6, 260), (GX - 170, 1560, 3.4, 340)]
        ro = [(lerp(GX, dx, p), lerp(1560 - 69 * i, dy, p) - h * math.sin(math.pi * p), w * p) for i, (dx, dy, w, h) in enumerate(dich)]
    else:
        ro = [(GX - 330, 1560, -2.2 + math.pi), (GX + 330, 1560, 0.15), (GX - 170, 1560, -0.2)] if T < 22.0 else []
        if T < 10.6:       # ngồi bệt, cau có
            k = T - 9.95; g.update(x=GX - 30, y=GY + 18, chan='ngoi', sq=1 - 0.22 * math.exp(-k * 9), bc='nham', look=(0, -0.6), ndy=0)
        elif T < 13.75:
            g.update(x=lerp(GX - 30, GX, ease(min(1, (T - 10.6) / 0.4))), bc='to_mo' if T < 11.6 else 'thich', look=(-1, -0.2))
            if 11.6 < T < 13.0:
                g.update(ta=(0.95, 0), look=(-1, -0.4))
            elif T > 13.0:
                g.update(ta=(0.6, 0), tp=(0.6, 0), look=(-1, 0), bc='to_mo')
        elif T < 15.0:     # RẦM! rồi ngửa mặt dang tay chờ xoài
            g.update(bc='hoang' if T < 14.0 else 'thich', look=(0, -1), ta=(1, 0), tp=(1, 0), y=GY - (6 * math.sin(T * 40) if T < 14.0 else 0))
        elif T < 22.4:     # trúng đầu, ngồi choáng
            k = T - 15.0
            if k < 0.35:
                g.update(chan='bay', y=lerp(GY, GY + 18, k / 0.35), sq=0.72 + 0.28 * k / 0.35, bc='hoang', ndy=18)
            else:
                g.update(chan='ngoi', y=GY + 18, bc='hoang' if (k < 1.2 or 19.3 < T < 19.95) else 'nham', ntilt=0.32,
                         look=(math.cos(T * 6), math.sin(T * 6)) if T < 19.3 else (1, 0), sao=T < 19.3, ndy=4)
        elif T < 28.6:
            g.update(bc='tu_hao', look=(0, -1), x=lerp(GX, 575, ease(min(1, (T - 22.4) / 0.4))) if T < 27.45 else lerp(575, GX, ease(min(1, (T - 27.45) / 0.9))))
            if T < 22.8:
                g.update(chan='dung', bc='tu_hao', look=(-0.5, -0.8))
            elif T < 24.3:
                g.update(ta=(0.7, 0), tp=(0.7, 0), bc='thich', look=(0, -1))
            elif T < H2:
                g.update(bc='to_mo', look=(-1, 0), ta=(0.5, 0), tp=(0.5, 0))
            elif T < 25.95:
                g.update(bc='hoang' if T < 25.35 else 'thich', look=(0, -1), ta=(1, 0), tp=(1, 0))
            elif T < 26.75:
                g.update(bc='to_mo', look=(-1, 0), ta=(0.4, 0), tp=(0.4, 0))
            elif T < 27.45:
                g.update(bc='hoang', look=(0, 0), mh=2)
            else:
                g.update(bc='nham', look=(0, 0.2), y=GY - 6 * abs(math.sin(T * 9)))
        else:              # lại ngồi phịch xuống, choáng như khung đầu
            k = T - 28.6
            g.update(chan='ngoi', y=GY + 18, sq=1 - 0.2 * math.exp(-k * 9), bc='hoang' if k < 0.8 else 'nham', ntilt=0.32,
                     look=(math.cos(T * 6), math.sin(T * 6)), sao=k > 0.2, ndy=4)
    # ---------------- trái xoài rơi
    if 14.6 <= T < 15.0:
        p = (T - 14.6) / 0.4; xo.append((620, lerp(1091, 1216, p * p), 0.0, 0.0))
    elif 15.0 <= T < 16.3:
        p = (T - 15.0) / 1.3
        xo.append((lerp(620, NX + 57, p), lerp(1216, NY + 8, p) - 330 * math.sin(math.pi * p), 9 * p, 0.0))
    if 25.5 <= T < 25.9:      # rơi thẳng vào miệng Trâu đang ngửa cổ
        p = (T - 25.5) / 0.4; xo.append((lerp(370, 340, p), lerp(1111, 1418, p * p), 1.5 * p, 0.0))
    elif 25.9 <= T < 26.25:   # Trâu ngậm trái xoài
        xo.append((340, 1418 + 4 * math.sin(T * 30), 1.5, 0.0))
    # ---------------- Hạt Nếp
    if T >= 16.0:
        n['ta'] = n['tp'] = (0.7, 0)
    if T >= 16.3:
        k = T - 16.3
        n.update(xoai=True, sq=1 - 0.15 * math.exp(-k * 9), ta=(0.55, 0), tp=(0.55, 0), ngu=T < 16.6)
        n['bc'] = 'to_mo' if T < 17.2 else ('thich' if T < 17.6 else ('cuoi' if T < 19.0 else 'vui'))
        n['look'] = (0, 0.5) if T < 17.6 else (-1, 0)
        n['can'] = min(1, max(0, (T - 17.6) / 0.15))
        if T > 25.95:
            n.update(bc='cuoi', look=(-1, 0))
    # ---------------- Chú Trâu (quay mặt sang phải)
    if T < 10.6:
        pass
    elif T < 12.2:
        tr.update(x=lerp(-320, 240, ease((T - 10.6) / 1.6)), y=-6 * abs(math.sin(T * 7)))
    elif T < H1:
        if T < 12.4:
            tr.update(x=240)
        elif T < 13.4:
            p = min(1, (T - 12.4) / 0.6)
            tr.update(x=lerp(240, 120, ease(min(1, (T - 12.6) / 0.5))) if T > 12.6 else 240, quay=p, bc='tu_hao')
        else:
            p = (T - 13.4) / (H1 - 13.4); tr.update(x=lerp(120, TX, p * p), quay=1.0, bc='tu_hao')
    elif T < 14.6:
        k = T - H1; tr.update(x=TX - 25 * math.sin(min(1, k / 0.3) * math.pi / 2), quay=max(0.0, 1 - k * 1.5), bc='hoang')
    elif T < 24.3:
        tr.update(x=170, bc='vui')
    elif T < H2:
        if T < 24.9:
            tr.update(x=lerp(170, 110, ease((T - 24.3) / 0.5)), quay=min(1, (T - 24.3) / 0.4), bc='tu_hao')
        else:
            p = (T - 24.9) / (H2 - 24.9); tr.update(x=lerp(110, TX, p * p), quay=1.0, bc='tu_hao')
    elif T < 25.95:
        k = T - H2; tr.update(x=TX - 20 * math.sin(min(1, k / 0.3) * math.pi / 2), quay=lerp(1, -1.0, ease(min(1, k / 0.35))), bc='thich')
    elif T < 26.25:
        tr.update(x=175, quay=-1.0, bc='thich')
    else:
        k = T - 26.25; tr.update(x=175, quay=-1.0 * max(0, 1 - k * 2.5), bc='vui', y=-4 * abs(math.sin(T * 9)) * (k < 1))
    return dict(g=g, n=n, tr=tr, cay=cay, xo=xo, ro=ro)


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


def ve_trau(c, d, T, chop):
    c.save(); c.translate(2 * d['x'], 0); c.scale(-1, 1)
    trau(c, d['x'], 1560 + d['y'], TS, T, bieu_cam=d['bc'], chop=chop, quay=d['quay'], nhai=True)
    c.restore()


def ve(T, cam, st, chu):
    g, n, tr, cay = st['g'], st['n'], st['tr'], st['cay']
    chop = 1.0 if (T % 3.1) < 0.12 else 0.0
    lac_v = 0.12 * math.sin(T * 1.4) if n['ngu'] else 0.04 * math.sin(T * 2)

    def nv(c):
        vong(c, VX0, VX1, VY, 120, 'sau', lac_v)
        cay_xoai(c, GOC[0], GOC[1], T, cay['lac'], cay['con'], CAO)
        la_roi(c, T, H1, 160, 760, 760, n=16, seed=8); la_roi(c, T, H2, 160, 760, 760, n=12, seed=9)
        for (x, y, r) in st['ro']:
            ro_tre(c, x, y, 150, r)
        if tr['x'] > -480:
            ve_trau(c, tr, T, chop)
        if g['x'] > -250:
            gao2(c, g['x'], g['y'], GS, g['bc'], g['look'], chop, g['ta'], g['tp'], g['chan'], g['sq'], g['rot'], g['ndy'],
                 non_tilt=g['ntilt'], t=T, mo_hoi=g['mh'])
            if g['sao']:
                sao_choang(c, g['x'], g['y'] - 175, T)
        nx = NX + 20 * lac_v
        nep2(c, nx, NY, NS, n['bc'], n['look'], 1.0 if n['ngu'] else chop, n['ta'], n['tp'], 'ngoi', n['sq'], -0.12, t=T)
        if n['xoai']:
            trai_xoai(c, nx + 62, NY + 8, 0.8, 0.3, n['can'])
        vong(c, VX0, VX1, VY, 120, 'truoc', lac_v)
        if n['ngu']:
            zzz(c, nx + 40, NY - 130, T)
        for (x, y, r, cn) in st['xo']:
            trai_xoai(c, x, y, 1.0, r, cn)
        bot(c, GX, 1560, T, 5.85, n=18, luc=0.6, seed=2, mau=(0.75, 0.6, 0.42))
        bot(c, GX, 1560, T, 7.62, n=14, luc=0.5, seed=3, mau=(0.75, 0.6, 0.42))
        bot(c, GX - 30, 1560, T, 9.95, n=30, luc=0.9, seed=4, mau=(0.75, 0.6, 0.42))
        bot(c, 80, 1560, T, 12.8, n=12, luc=0.5, seed=5, mau=(0.75, 0.6, 0.42))
        bot(c, 395, 1420, T, H1, n=34, luc=1.1, seed=6, mau=(0.55, 0.4, 0.26))
        bot(c, 620, 1250, T, 15.0, n=26, luc=1.0, seed=7, mau=(1, 0.85, 0.4))
        bot(c, GX, 1560, T, 15.35, n=16, luc=0.6, seed=10, mau=(0.75, 0.6, 0.42))
        bot(c, 395, 1420, T, H2, n=28, luc=1.0, seed=11, mau=(0.55, 0.4, 0.26))
        bot(c, GX, 1560, T, 28.6, n=16, luc=0.6, seed=12, mau=(0.75, 0.6, 0.42))
    bong = [(GOC[0], 1566, 95, 14, 0.5), (NX, 1566, 110, 12, 0.3)]
    if g['y'] > GY - 40:
        bong.append((g['x'], 1564, 70, 13, 0.42))
    if tr['x'] > -480:
        bong.append((tr['x'], 1568, 150, 16, 0.45))
    for (x, y, r) in st['ro']:
        if y > 1540:
            bong.append((x, 1564, 80, 11, 0.35))
    img = BC.lay('vuon_xoai').ve(T, ve_nhan_vat=nv, bong=bong, huong_nang=BC.THONG_TIN['san_vuon']['huong_nang'], co_nv=1.2, **cam)
    img = hau_ky(img, (700, 300), T, tia=0.12)
    return ve_chu_len(img, lambda c: chu(c, cam, st))


def may(T, moc, rung=(0.0, 0.0)):
    """BC.may + máy trôi chậm (bài 38: máy không bao giờ đứng yên)."""
    cam = BC.may(T, moc, rung=rung)
    cam['may_x'] += 7 * math.sin(T * 0.55); cam['zoom'] *= 1 + 0.012 * math.sin(T * 0.4)
    Z, (cx, cy) = cam['zoom'], cam['tam_zoom']
    hut = 1920 - ((1920 - cy) * Z + cy + cam['rung'][1])      # không để lộ mép dưới nền đất (y cảnh > 1920)
    if hut > 0:
        cam['rung'] = (cam['rung'][0], cam['rung'][1] + hut + 2)
    phai = (1080 - cx - cam['rung'][0]) / Z + cam['may_x'] + cx - 1238     # không lộ mép phải/trái nền (cảnh x −160..1250)
    trai = -150 - ((-cx - cam['rung'][0]) / Z + cam['may_x'] + cx)
    if phai > 0:
        cam['may_x'] -= phai
    elif trai > 0:
        cam['may_x'] += trai
    return cam


MOC_HAI = [(19.45, (860, 1390), (540, 1170), 1.4), (19.95, (860, 1390), (540, 1170), 1.45)]
MOC_DAU = [(1.0, (620, 1095), (540, 860), 2.6), (1.5, (620, 1100), (540, 860), 2.55), (2.4, (625, 1330), (540, 1250), 2.05),
           (4.2, (625, 1330), (540, 1250), 2.0), (5.0, (700, 1170), (540, 1050), 1.2), (5.6, (690, 1180), (540, 1050), 1.25),
           (6.3, (580, 1300), (540, 1100), 1.45), (7.0, (430, 1300), (540, 1100), 1.4), (7.6, (590, 1290), (540, 1100), 1.45),
           (8.5, (625, 1180), (540, 1050), 1.45), (9.1, (625, 1150), (540, 1000), 1.6), (9.5, (600, 1300), (540, 1100), 1.35),
           (10.0, (600, 1320), (540, 1100), 1.35)]
MOC_GAG = [(10.0, (600, 1320), (540, 1100), 1.35), (10.8, (420, 1330), (540, 1100), 1.15), (12.4, (400, 1330), (540, 1100), 1.2),
           (13.3, (390, 1330), (540, 1100), 1.25), (13.75, (420, 1310), (540, 1100), 1.3), (14.1, (625, 1300), (540, 1050), 2.5),
           (14.6, (625, 1260), (540, 1050), 2.3), (15.0, (625, 1250), (540, 1050), 2.2), (15.4, (760, 1170), (540, 1000), 1.9),
           (15.85, (900, 1170), (540, 1000), 1.9), (16.3, (965, 1300), (540, 1050), 1.9), (17.0, (985, 1290), (540, 1060), 2.1),
           (19.0, (975, 1300), (540, 1060), 2.0), (19.5, (860, 1390), (540, 1170), 1.42), (20.0, (860, 1390), (540, 1170), 1.45)]
MOC_KET = [(20.0, (860, 1390), (540, 1170), 1.45), (22.4, (850, 1385), (540, 1170), 1.52), (23.0, (470, 1330), (540, 1120), 1.25),
           (24.3, (470, 1330), (540, 1120), 1.27), (H2, (450, 1320), (540, 1100), 1.22), (25.6, (400, 1330), (540, 1080), 1.75),
           (26.55, (410, 1380), (540, 1100), 1.75), (26.85, (575, 1330), (540, 1060), 2.5), (27.25, (580, 1330), (540, 1060), 2.45),
           (27.85, (860, 1390), (540, 1170), 1.4), (30.0, (860, 1390), (540, 1170), 1.46)]


def scene_mo(c, t, dur):       # 1 s chớp trước: Hạt Gạo ngồi choáng, Hạt Nếp cắn xoài – HẢ?! rồi TUA LẠI
    T = 19.4 + 0.25 * t

    def chu(c, cam, st):
        pop_text(c, 'HẢ?!', 330, 860, t, 0.0, 0.45, 110, stroke='#6b3410', bg='#ff6b6b')
        if t > 0.5:
            pop_text(c, 'TUA LẠI…', 560, 520, t, 0.5, 0.6, 86, stroke='#2c3e50', bg='#dfe6e9')
            c.set_source_rgba(1, 1, 1, 0.25)
            for i in range(9):
                yy = (i * 230 + t * 2600) % 1920; c.rectangle(0, yy, 1080, 6); c.fill()
    return ve(T, may(T, MOC_HAI), S(T), chu)


def scene_dau(c, t, dur):      # 9 s: muốn xoài, LẦN 1 nhảy hụt, LẦN 2 chồng rổ đổ
    T = 1.0 + t
    rg = BC.rung(T, 9.95, 12) if T > 9.5 else BC.rung(T, 5.85, 7)
    cam = may(T, MOC_DAU, rung=rg)

    def chu(c, cam, st):
        g = st['g']
        if 2.5 < T < 4.3:
            hx, hy = proj(cam, g['x'] - 40, g['y'] - 150)
            bong_thoai(c, 'Xoài chín rồi!\nPhải hái cho được!', 540, 480, hx, hy)
        caption_pop(c, 'Nhưng cành xoài…\ncao quá trời!', T, 4.35, 6.3, y=330, size=54)
        pop_text(c, 'LẦN 1', 260, 820, T, 5.0, 0.7, 84, stroke='#6b3410', bg='#9ad0ff')
        pop_text(c, 'HỤT!', 790, 980, T, 5.88, 0.7, 96, stroke='#6b3410', bg='#ffd35a')
        pop_text(c, 'LẦN 2', 260, 700, T, 7.8, 0.7, 84, stroke='#6b3410', bg='#9ad0ff')
        pop_text(c, 'ÀO!', 790, 880, T, 9.95, 0.8, 110, stroke='#6b3410', bg='#ff9f43')
    return ve(T, cam, S(T), chu)


def scene_gag(c, t, dur):      # 10 s: nhờ Chú Trâu húc cây → xoài trúng nón, nảy sang võng
    T = 10.0 + t
    rg = BC.rung(T, H1, 22, 0.6) if T < 14.9 else BC.rung(T, 15.0, 10)
    cam = may(T, MOC_GAG, rung=rg)

    def chu(c, cam, st):
        g, n = st['g'], st['n']
        if 11.7 < T < 12.95:
            hx, hy = proj(cam, g['x'] - 20, g['y'] - 160)
            bong_thoai(c, 'Trâu ơi…\nhúc cây giùm!', 560, 700, hx, hy)
        pop_text(c, 'LẦN 3!', 300, 700, T, 12.95, 0.55, 92, stroke='#6b3410', bg='#ff6b6b')
        pop_text(c, 'RẦM!', 320, 900, T, H1, 0.12, 130, stroke='#6b3410', bg='#ff6b6b')
        pop_text(c, 'CỦA TỚ!', 240, 420, T, 14.2, 0.7, 82, stroke='#6b3410', bg='#ffd35a')
        pop_text(c, 'BOING!', 690, 720, T, 15.0, 0.75, 100, stroke='#6b3410', bg='#ff9f43')
        if 17.4 < T < 19.0:
            hx, hy = proj(cam, NX - 10, NY - 120)
            bong_thoai(c, 'Trời cho xoài…\nngọt ghê!', 540, 600, hx, hy)
        pop_text(c, 'HẢ?!', 330, 860, T, 19.4, 0.55, 110, stroke='#6b3410', bg='#ff6b6b')
    return ve(T, cam, S(T), chu)


def scene_ket(c, t, dur):      # 10 s: câu chốt, húc lần nữa → Trâu đớp trái cuối, câu hỏi
    T = 20.0 + t
    cam = may(T, MOC_KET, rung=BC.rung(T, H2, 16, 0.5) if T < 25.9 else BC.rung(T, 25.95, 8))

    def chu(c, cam, st):
        caption_pop(c, 'Người hái thì u đầu…\nngười nằm thì có xoài!', T, 20.2, 22.5, size=54)
        caption_pop(c, 'Còn một trái…\nnhờ Trâu húc lần nữa!', T, 22.65, 24.6, size=54)
        pop_text(c, 'RẦM!', 250, 700, T, H2, 0.35, 120, stroke='#6b3410', bg='#ff6b6b')
        pop_text(c, 'NHÓP!', 680, 880, T, 26.25, 0.45, 110, stroke='#6b3410', bg='#ffd35a')
        caption_pop(c, 'Bạn là người hái hay người ăn?\nTheo dõi để xem tập sau!', T, 27.3, 29.9, size=46)
    return ve(T, cam, S(T), chu)


SCENES = [(scene_mo, 1.0), (scene_dau, 9.0), (scene_gag, 10.0), (scene_ket, 10.0)]
MOOD = 'vui'
SU_KIEN = [(0.06, 'hoang@gao'), (0.55, 'vut', 0.8),
           (2.55, 'hihi@gao', 0.7), (3.6, 'e@gao', 0.5), (5.05, 'vut', 0.6), (5.9, 'bom', 0.6), (6.05, 'hayza@gao', 0.7),
           (6.65, 'vut', 0.4), (6.8, 'go', 0.3), (7.0, 'go', 0.3), (7.25, 'go', 0.3), (7.62, 'go', 0.8), (7.85, 'vut', 0.5),
           (8.57, 'go', 0.6), (8.8, 'e@gao', 0.5), (9.05, 'ting', 0.7), (9.4, 'hoang@gao'), (9.45, 'vut', 0.9), (9.97, 'bom', 0.9),
           (10.05, 'go', 0.6), (10.2, 'go', 0.5), (10.4, 'hayza@gao', 0.6), (11.2, 'oa@caphe', 0.8), (11.75, 'e@gao', 0.7),
           (12.8, 'go', 0.35), (13.05, 'go', 0.35), (13.45, 'vut', 1.0), (13.77, 'bom', 1.0), (13.8, 'rung_cay', 1.0),
           (14.12, 'hihi@gao', 0.8), (14.6, 'vut', 0.5), (15.02, 'bom', 0.8), (15.02, 'pop', 0.9), (15.2, 'vut', 0.8),
           (16.33, 'pop', 0.7), (16.65, 'e@nep', 0.6), (17.65, 'pop', 0.6), (17.75, 'hihi@nep', 0.8), (19.4, 'hoang@gao', 0.9),
           (21.0, 'hihi@nep', 0.5), (22.85, 'e@gao', 0.6), (24.35, 'go', 0.35), (24.6, 'go', 0.35), (24.92, 'vut', 1.0),
           (25.17, 'bom', 0.9), (25.2, 'rung_cay', 0.8), (25.5, 'vut', 0.5), (25.9, 'pop', 0.7), (26.25, 'pop', 1.0), (26.26, 'bom', 0.6),
           (26.5, 'oa@caphe', 0.6), (26.9, 'hoang@gao', 0.8), (28.4, 'hihi@nep', 0.6), (28.62, 'bom', 0.4)]
NHAC_CHU_DE = [(0.0, 'nhan'), (1.0, 'chu_ky'), (2.9, 'nen', 13.0), (14.05, 'chu_ky_hut'), (16.0, 'nen', 27.4), (27.4, 'ket')]
NHAC, NEN, LANG, NEN_KIEU = 0.55, 0.7, [], 'dong_que'
