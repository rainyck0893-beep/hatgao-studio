"""Tập 11 – Hạt Gạo học bơi (Duet 23/12, ca chiều). 32,1 giây, 112,5 BPM (1 phách = 16 khung); nhạc 'Trống Thép Lắc Lư': bai_hocboi.py.
Nối Tập 10 (Hạt Muối rủ đi BIỂN): Thầy Muối mở lớp dạy bơi → LẦN 1 Gạo nhảy xuống CHÌM lỉm, nón lá thì NỔI → LẦN 2 phao vịt thổi quá căng, XÌÌÌ bay mất,
rơi trúng Hạt Nếp đang ngủ (Nếp được phần) → LẦN 3 'chắc ăn nè' mà sóng lớn dựng sau lưng → ẦM, hoá ra THẦY MUỐI không biết bơi: xuống nước là TAN →
nón lá lật ngược thành THUYỀN THÚNG cứu cả hai → điệu CHÈO CHÈO LẮC LƯ → 'Không biết BƠI thì mình CHÈO!' → nắng làm Muối lớn lại, thúng lật (nối khung đầu)."""
import math
import numpy as np, cv2
from core import ease, lerp, rgb, rrect, ghi_hop_chu, W, H
from fx import pop_text, confetti, back, speed_lines, mo_hoi
import dieu_nhay as D, ruong_muoi as RM, boi_canh as BC, bien_bo as BB
from dao_cu import sao_choang, bong_bong
from nang_cap import ve_chu_len, hau_ky, cham, _el, bot, INK
from ep08_noel import proj
from ep_tiec_nhac import cap, thoai
from ep10_muoi import kep_may

PH = 16 / 30; cv2.setNumThreads(1); WL = BB.WL
SG, SN, SM = 195, 170, 170
DUR = 60.25 * PH                                                                 # 32,13 giây
B_AM, B_THUNG, B_NHAY, B_CHOT, B_HOI, B_LAT = 32, 36, 40, 48, 52, 57.5           # mốc theo phách


def _e(b, b0, k=3.2): return math.exp(-(b - b0) * k) if b >= b0 else 0.0
def _k(b, b0, b1): return ease((b - b0) / (b1 - b0))
def _u(b, b0, b1): return max(0.0, min(1.0, (b - b0) / (b1 - b0)))
def chop(T, k=0): return 1.0 if ((T + k) % 2.7) < .11 else 0.0
def chay(b, m=1.0):
    """Chạy lon ton: hai nhịp chân mỗi phách."""
    q = math.sin(2 * math.pi * b); return D.P(rot=.12 * m, dy=6 * abs(q), sq=1 - .05 * abs(math.cos(2 * math.pi * b)), chan=((-16 + 20 * q, -22 * max(0, math.cos(2 * math.pi * b))), (16 - 20 * q, -22 * max(0, -math.cos(2 * math.pi * b)))), tay=((-48, 8 + 22 * q), (48, 8 - 22 * q)), nrot=-.05 * q)
def quay(c, x, y, a, ve, k=1.0):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(k, k); ve(c); c.restore()
def quay_nv(c, loai, x, y, s, a, p, bc, look=(0, 0), pk=(), T=0.0):
    """Vẽ nhân vật xoay quanh tâm thân (x, y)."""
    quay(c, x, y, a, lambda c: (RM.muoi(c, 0, D.LOAI['muoi']['cao'] * s / 100, s, p, bc, look, 0, T) if loai == 'muoi' else D.ve(c, loai, 0, D.LOAI[loai]['cao'] * s / 100, s, p, bc, look, 0, pk, T)))
def vung(T, v=14, r=1.0):
    """Quẫy loạn: tay chân đập nước."""
    q, z = math.sin(T * v), math.sin(T * v * 1.13 + 1); return D.P(rot=.10 * math.sin(T * v * .5), sq=1 + .04 * z, tay=((-50 - 8 * z, -30 - 28 * q * r), (50 + 8 * q, -30 + 28 * q * r)), chan=((-20 + 14 * q, 4 * z), (20 + 14 * z, -4 * q)))


# ---------------------------------------------------------------- nhân vật dùng nhiều lần
def nep_phao(c, x, y, T, r=112, bc=None, ngu=True, p=None, rot=0.0):
    """Hạt Nếp ngủ khì trong phao vịt; (x, y): mặt nước hoặc mặt cát ngay dưới phao."""
    def v(c):
        BB.phao_vit(c, 0, 0, r, 'sau', T); q = p or D.P(sq=1 + .03 * math.sin(T * 3.2), tay=((-62, 4), (62, 4)), rot=.05 * math.sin(T * 1.6))
        D.ve(c, 'nep', 0, 58, SN, q, bc or 'tu_hao', (0, 0), 0, ('khan',), T)
        if ngu:
            u = (T * .55) % 1; R = 9 + 26 * math.sin(math.pi * min(1, u * 1.1)); x0, y0 = D.diem('nep', 0, 58, SN, q, (5, 13)); _el(c, x0 + R * .8, y0 - R * .2, R, R); c.set_source_rgba(.80, .95, 1, .55); c.fill_preserve(); c.set_source_rgba(.25, .55, .8, .9); c.set_line_width(3); c.stroke(); _el(c, x0 + R * .55, y0 - R * .55, R * .2, R * .26); c.set_source_rgba(1, 1, 1, .95); c.fill()
        BB.phao_vit(c, 0, 0, r, 'truoc', T)
    quay(c, x, y, rot, v)
def zzz(c, x, y, T):
    for i in range(3):
        u = (T * .5 + i / 3) % 1; c.save(); c.translate(x + 26 * u + 10 * math.sin(u * 6), y - 100 * u); c.rotate(.2); c.select_font_face('Montserrat', 0, 1); c.set_font_size(24 + 26 * u); c.move_to(0, 0); c.text_path('z'); c.set_source_rgba(.12, .30, .55, 1 - u); c.set_line_width(7); c.stroke_preserve(); c.set_source_rgba(1, 1, 1, 1 - u); c.fill(); c.restore()
def day_coi(c, x, y, s, p, tren_tay=0.0, keu=0.0, T=0.0):
    """Dây còi vòng cổ thầy Muối; tren_tay 0..1: đưa còi lên miệng."""
    a, b, m, n = (D.diem('muoi', x, y, s, p, q) for q in ((-24, 6), (24, 6), (9, 36), (6, 27))); w = (lerp(m[0], n[0], tren_tay), lerp(m[1], n[1], tren_tay)); c.move_to(*a); c.curve_to(a[0] + 4, w[1] - 4, w[0] - 14, w[1], *w); c.curve_to(w[0] + 14, w[1], b[0] - 4, w[1] - 6, *b); c.set_source_rgba(.12, .25, .55, 1); c.set_line_width(4.5); c.stroke(); BB.coi(c, w[0], w[1] + 3, s / 100 * .92, keu, T)
def tan(c, x, y, T, b, n=16, r=110):
    """Muối tan: hạt tinh thể nhỏ bay lơ lửng rồi mất."""
    for i in range(n):
        u = (T * .9 + i * .137) % 1; a = i * 2.4 + T * .6; RM.hat_kl(c, x + (40 + r * u) * math.cos(a), y - 30 * u + (30 + r * .8 * u) * math.sin(a), 9 * (1 - u) + 2, a + T * 2, min(1, 2.2 * (1 - u)))


# ---------------------------------------------------------------- cảnh 1: bãi biển (phách 4 → 32)
BO = lambda x: BB.san(x) + 8
def bien_do(b): return 1.0 if b < 27 else 1.0 + 1.6 * _k(b, 27, 31)
def rut(b):
    """Nước rút trước khi sóng dựng, rồi trào lên bờ."""
    if b < 28.6: return None
    a = -46 * _k(b, 28.6, 30.6) + 150 * _k(b, 31.2, 32); return lambda x: a
def phao_bay(b):
    """Đường phao bay: (x, y, góc). Phách 20 → 24."""
    if b < 22: u = (b - 20) / 2; return 250 + 520 * u + 130 * math.sin(2 * math.pi * u), 1040 - 560 * ease(u) - 150 * math.sin(math.pi * u * 2) * (1 - u), 4 * math.pi * u
    u = min(1, (b - 22) / 2); return lerp(770, -30, u), lerp(480, 1082, u * u) - 330 * math.sin(math.pi * u) * (1 - .4 * u) - 60 * math.sin(u * 14) * (1 - u), 4 * math.pi + 4 * math.pi * u
def canh_bo(T, b):
    bc_b = b; s = {}; bong = []; bd = bien_do(b); bu = rut(b); lon = b > 27.05
    hs = 640 * _k(b, 27.0, 31) + 60 * _u(b, 31, 32); xs = lerp(1240, 640, _k(b, 27.0, 31)) - 420 * _u(b, 31, 32) ** 2          # sóng lớn: cao, chân trước
    def sau(c):
        BB.nuoc_sau(c, T, 'bo', bd, bu)
    def nv(c):
        sau(c)
        if lon and b < 31.85:                                                    # sóng sau lưng nhân vật, không đè lên cát
            c.save(); c.move_to(-400, -600); c.line_to(1500, -600); c.line_to(1500, 1700)
            for q in range(85): X = 1300 - 18 * q; c.line_to(X, BB.san(X) + 2 if X < 760 else 1700)
            c.line_to(-400, 1100); c.close_path(); c.clip(); BB.song_lon(c, xs, hs, T); c.restore()
        # Hạt Nếp ngủ dưới dù
        xn = -42 if b < 16 else -78
        if b < 24: D.ve(c, 'nep', xn, 1146, SN, D.P(sq=.95 + .025 * math.sin(T * 3.2), dy=8, tay=((-46, 34), (46, 34)), chan=((-26, 0), (26, 0)), rot=-.06), 'tu_hao', (0, 0), 0, ('khan',), T); zzz(c, xn + 62, 985, T)
        elif not lon: q = _e(b, 24, 2.4); nep_phao(c, -30, 1110, T, 112, ('hoang' if b < 24.5 else ('to_mo' if b < 25 else 'cuoi')) if b < 26.7 else None, b > 26.7, D.P(sq=1 - .22 * q * math.cos((b - 24) * 12), tay=((-62, -10 - 20 * abs(math.sin(math.pi * b)) * (b > 25)), (62, -10 - 20 * abs(math.sin(math.pi * b)) * (b > 25)))) if b < 26.7 else None)
        elif b < 31.85:                                                          # Nếp vẫn ngủ, trôi ra rồi cưỡi trên đỉnh sóng
            k = _k(b, 27.0, 29.0); X, Y = BB.dinh_song(xs, hs); nep_phao(c, lerp(980, X + 10, k), lerp(BB.eta(980, T) + 0, Y - 44, k), T, 104, None, True, None, -.18 * k + .06 * math.sin(T * 4))
        # Thầy Muối
        ym = BO(385); xm = 385
        if b < 10: p = D.nhun(b, .8); bcm = 'vui'; tt = 0; keu = 0
        else: p = D.nhun(b, .8); bcm = 'cuoi'; tt = 0; keu = 0
        if 4 <= b < 7: bcm, lk = ('vui' if b < 5.5 else 'tu_hao'), (-1, 0); p = D.nhun(b, .7)
        elif b < 9.4 and b >= 7: bcm, lk = ('thich' if b < 8 else 'cuoi'), (-.4, 0); p = D.tron(D.nhun(b), D.tao_dang(1, b, 1), .8 * _k(b, 7, 7.4))
        elif b < 12: tt = _k(b, 9.3, 9.6); keu = 1.0 if (9.6 < b < 10.5) else 0; bcm, lk = ('nham' if keu else 'tu_hao'), (1, 0); p = D.nhun(b, .6); p['tay'] = ((-46, 20), (20, 24)) if b < 10.7 else ((-46, 20), (58, -20))
        elif b < 16: bcm, lk = ('to_mo' if b < 13.6 else ('ngai' if b < 14.6 else 'to_mo')), (1, .6); p = D.nhun(b, .5)
        elif b < 20:                                                             # thổi phao: mỗi phách một hơi
            f = b % 1; bcm, lk = ('nham' if b >= 17 and f < .55 else 'to_mo'), (-1, .1); p = D.P(sq=1 - .10 * math.exp(-f * 5) * (b >= 17) + .06 * ease((f - .55) / .4), rot=-.14 - .05 * math.exp(-f * 4), tay=((-52, 2), (30, 24)), dx=-6)
        elif b < 27: bcm, lk = ('hoang' if b < 21 else 'to_mo'), ((.7, -1) if b < 23 else (-1, 0)); p = D.P(rot=.10, dy=4, tay=((-52, -20), (52, -34))) if b < 21 else D.nhun(b, .5)
        elif b < 29.2: bcm, lk = ('tu_hao' if b < 28.6 else 'to_mo'), (.6, -.2); p = D.nhun(b, .7)
        else: bcm, lk = 'hoang', (1, -1); q = min(1, (b - 29.2) * 1.2); p = D.P(sq=1 - .06 * q, rot=-.12 * q, dx=-8 * q + 2.5 * math.sin(T * 50), tay=((-54, -38), (54, -44)), chan=((-24, 0), (10, 0)))
        if b >= 16: xm = 470 if b < 20.2 else 440; xm = 390 if b >= 24 else xm; ym = BO(min(xm, 410)) + (6 if xm > 430 else 0)
        RM.muoi(c, xm, ym, SM, p, bcm, lk, chop(T, 1.5), T); day_coi(c, xm, ym, SM, p, tt, keu, T); bong.append((xm + p['dx'], ym + 2, 78, 13, .6))
        if 20 <= b < 24:                                                         # vệt hơi xì
            for i in range(12):
                q = b - .07 * i
                if q > 20: x, y, a = phao_bay(q); r_ = 20 + 7 * i; _el(c, x - 60 * math.cos(a * .5), y + 40, r_, r_ * .8); c.set_source_rgba(1, 1, 1, .75 * (1 - i / 12)); c.fill()
        # Hạt Gạo
        if b < 10:
            x = 162; p = D.nhun(b, 1.1) if b < 7 else D.vo_tay(b); D.ve(c, 'gao', x, BO(x), SG, p, 'thich' if b < 5.2 else ('cuoi' if b < 7 else ('vui' if b < 8.5 else 'thich')), (1, 0) if b > 5 else (.5, 0), chop(T), ('non',), T); bong.append((x + p['dx'], BO(x) + 2, 74, 13, .6))
        elif b < 11.1:
            u = _u(b, 10, 11.1); x = lerp(162, 390, u ** 1.3); D.ve(c, 'gao', x, BO(x) + 14, SG, chay(b * 1.5, 1.4), 'cuoi', (1, 0), 0, ('non',), T); bong.append((x, BO(x) + 4, 74, 13, .5))
        elif b < 12:
            u = _u(b, 11.1, 12); x = lerp(390, 790, u); y = lerp(1020, 1220, u) - 330 * math.sin(math.pi * u) * (1 - .15 * u); quay_nv(c, 'gao', x, y, SG, lerp(-.2, 2.3, u * u), D.P(tay=((-52, -40), (52, -40)), chan=((-30, -12), (30, 6)), ndy=-10 * u), 'thich' if u < .7 else 'hoang', (1, 0), ('non',), T); speed_lines(c, x, y, .4 + u, 5, 120, 130, T, .7)
        elif b < 16:
            u = _u(b, 12, 13.1); x = lerp(790, 750, u); x = lerp(750, 625, _k(b, 14.75, 16)); yy = BO(x); D_ = D.LOAI['gao']['cao'] * SG / 100
            if b < 13.1: quay_nv(c, 'gao', x + 40 * (1 - u), lerp(1230, yy - D_, ease(u)), SG, lerp(2.3, 2 * math.pi, ease(u)), D.P(tay=((-54, -30 + 10 * math.sin(T * 9)), (54, -30 - 10 * math.sin(T * 9))), chan=((-22, -6), (22, 2))), 'hoang', (0, -1), (), T)
            else:
                p = D.P(sq=1 - .2 * _e(b, 13.1) * math.cos((b - 13.1) * 9), tay=((-50, 22 + 6 * math.sin(T * 3)), (50, 22 - 6 * math.sin(T * 3)))) if b < 14.75 else chay(-(b - 14.75) * 1.6, -.6); D.ve(c, 'gao', x, yy, SG, p, 'to_mo' if b < 13.8 else 'ngai', (0, -1) if b < 14.75 else (-1, -.3), chop(T), (), T); bong_bong(c, x + 20, yy - 200, T, 1, 6, 40)
        elif b < 20:                                                             # LẦN 2: đứng trong phao, phao to dần
            r = 96 + sum(30 * back((b - q) / .5, 2.4) for q in (17, 18, 19) if b >= q) + (7 * math.sin(T * 55) if b > 19.4 else 0); x = 222; y = BO(x); p = D.nhun(b, .5) if b < 17 else D.P(h=26 * _u(b, 17, 19.4) + 4 * math.sin(T * 5), tay=((-58, -6), (58, -6)), sq=1 + .05 * _e(b % 1, 0, 5)); fy = y - 62 - p['h'] * 1.95
            BB.phao_vit(c, x, fy, r, 'sau', T); D.ve(c, 'gao', x, y, SG, p, 'thich' if b < 18 else ('to_mo' if b < 19.2 else 'hoang'), (.9, -.1), chop(T), ('non',), T); BB.phao_vit(c, x, fy, r, 'truoc', T); bong.append((x, y + 2, r, 16, .55))
            c.move_to(x + r * .9, fy + 6); c.curve_to(x + r * .9 + 20, fy + 24, xm - 74, ym - 110, *D.diem('muoi', xm, ym, SM, p, (-4, 30))) if False else c.new_path()
        elif b < 22:
            x, y, a = phao_bay(b); r = lerp(186, 130, _u(b, 20, 22))
            quay(c, x, y, a, lambda c: (BB.phao_vit(c, 0, 0, r, 'sau', T), D.ve(c, 'gao', 0, 70, SG, D.P(tay=((-52, -46), (52, -46)), chan=((-26, -10 + 8 * math.sin(T * 30)), (26, -10 - 8 * math.sin(T * 30)))), 'hoang', (0, 0), 0, ('non',), T), BB.phao_vit(c, 0, 0, r, 'truoc', T)))
        elif b < 24:
            u = _u(b, 22, 23); dd = D.LOAI['gao']['cao'] * SG / 100
            if u < 1: quay_nv(c, 'gao', lerp(770, 862, u), lerp(480, 1230, u ** 1.8), SG, 4 * math.pi + lerp(0, math.pi, u), D.P(tay=((-54, -40), (54, -40)), chan=((-24, -8 + 10 * math.sin(T * 30)), (24, -8 - 10 * math.sin(T * 30)))), 'hoang', (0, 0), (), T)
            else: v = _k(b, 23, 23.6); quay_nv(c, 'gao', 862, lerp(1230, BB.san(862) - 62, v), SG, math.pi + .08 * math.sin(T * 9), D.P(chan=((-20 + 12 * math.sin(T * 15), -6), (20 + 12 * math.sin(T * 15 + 1), 4))), 'nham', (0, 0), (), T); N_cat(c, 862, BB.san(862), _u(b, 23.42, 23.6))
        elif b < 32 and b > 26.7:                                                # LẦN 3
            x = 172; p = D.tao_dang(1, b, 0) if b < 29.4 else D.P(rot=.0, tay=((-46, 16), (46, 16)))
            if b < 27: p = D.nhun(b)
            if 27 <= b < 29.4: p['tay'] = ((-44, -44 - 6 * math.sin(T * 12)), (56, 6)); p['rot'] = -.05 + .05 * D.ben(b); p['dy'] = 9 * D.dap(b)
            bcg = 'tu_hao' if b < 28.4 else ('cuoi' if b < 29.6 else ('to_mo' if b < 30.7 else 'hoang')); lk = (0, 0) if b < 29.6 else (1, -.9)
            if b > 30.7: p = D.P(sq=1 + .05 * math.sin(T * 40), tay=((-52, -44), (52, -44)), dx=2.5 * math.sin(T * 55))
            D.ve(c, 'gao', x, BO(x), SG, p, bcg, lk, chop(T), ('non',), T); bong.append((x + p['dx'], BO(x) + 2, 74, 13, .6))
            if 30.1 < b < 31.4: X, Y = D.diem('gao', x, BO(x), SG, p, (44, -30 + 26 * ((T * 1.4) % 1))); mo_hoi(c, X, Y, 13, 1)
    def tr(c):
        BB.nuoc_truoc(c, T, 'bo', bd, bu)
        if 12.6 < b < 16:                                                        # nón nổi, trôi theo Gạo
            x = lerp(760, 750, _u(b, 12.6, 13.4)); x = lerp(750, 625, _k(b, 14.75, 16)); y = BB.eta(x, T); u = back((b - 12.6) / .5, 2); quay(c, x, y + 20 - 24 * u, .13 * math.sin(T * 4.5), lambda c: (c.translate(0, 46), D.ve_non(c)), 1.95 * (SG / 195))
        if 22 <= b < 24.0: x, y, a = phao_bay(b); r = 112; quay(c, x, y, a, lambda c: (BB.phao_vit(c, 0, 0, r, 'sau', T), BB.phao_vit(c, 0, 0, r, 'truoc', T)))
        if 22 <= b < 25: u = b - 22; x, y = lerp(770, 640, min(1, u / 1.8)), min(480 + 260 * u * u - 120 * u, BB.eta(660, T) - 4); quay(c, x, y, u * 5 if y < 1150 else .12 * math.sin(T * 4), lambda c: (c.translate(0, 46), D.ve_non(c)), 1.95)
        for b0, x, l in ((12, 790, 1.9), (23, 862, 1.9)): bot(c, x, BB.eta(x, T), T, b0 * PH, n=80, luc=l, seed=int(b0), rong=1.5, dur=1.05)
        if 10.1 < b < 11.3:
            for i in range(6): q = (T * 3.2 + i / 6) % 1; x = lerp(162, 390, _u(b, 10, 11.1) ** 1.3) - 60 - 110 * q; _el(c, x, BO(x) - 40 * q * (1 + i % 3 * .4), 26 * (1 - .5 * q), 20 * (1 - .5 * q)); c.set_source_rgba(1, .88, .64, .8 * (1 - q)); c.fill()
        if b >= 31.85: BB.song_lon(c, xs, hs, T)
        if b >= 31.85: X, Y = BB.dinh_song(xs, hs); nep_phao(c, X + 10, Y - 44, T, 104, None, True, None, -.18)
    return nv, tr, bong
def N_cat(c, x, y, k):
    """Đụn cát tung nhẹ nơi Gạo cắm đầu, ôm theo đáy."""
    if k <= 0: return
    c.move_to(x - 105, BB.san(x - 105) + 3); c.curve_to(x - 60, y - 6, x - 44, y - 34 * k, x, y - 34 * k); c.curve_to(x + 44, y - 34 * k, x + 60, y - 6, x + 105, BB.san(x + 105) + 3); c.close_path(); c.set_source_rgba(*rgb('#e9b877')); c.fill()
    for i in range(7): q = i / 6 * math.pi; _el(c, x - 80 * math.cos(q), y - 20 - 42 * math.sin(q) * math.sin(math.pi * min(1, k)), 5, 5); c.set_source_rgba(*rgb('#f5d59c')); c.fill()


# ---------------------------------------------------------------- cảnh 2: ngoài khơi (phách 32 → 60,25 và lặp về đầu)
R_T = 262                                                                        # bán kính miệng thúng
def lac_thung(b):
    """Góc lắc của thúng: chạm biên đúng phách; đoạn hỏi thì nghiêng dần theo Muối."""
    if b < 38: return .16 * math.sin((b - 36) * 5) * math.exp(-(b - 36) * 1.1)
    a = .085 * D.ben(b)
    if B_NHAY <= b < B_CHOT and (b - B_NHAY) % 4 >= 2: a = .17 * D.ben(b)
    if b > 52.8: a = .05 * D.ben(b) + .30 * _k(b, 52.8, 57.2) ** 1.3
    return a
def co_muoi(b):
    """Cỡ Thầy Muối: tan dần theo phách 33–35, lớn lại khi nắng làm khô 53–56."""
    s = 1.0
    if b >= 57.5: return 1.0
    for q, v in ((33, .84), (34, .70), (35, .64), (53, .73), (54, .82), (55, .91), (56, 1.0)):
        if b >= q: s = lerp(s, v, back((b - q) / .35, 3))
    return s
def tan_sang(c, x, y, r, T, a=1.0):
    for i in range(12):
        q = i * math.pi / 6 + T * .5; c.move_to(x + r * math.cos(q), y + r * math.sin(q)); c.line_to(x + r * 1.7 * math.cos(q + .1), y + r * 1.7 * math.sin(q + .1)); c.line_to(x + r * math.cos(q + .2), y + r * math.sin(q + .2)); c.close_path(); c.set_source_rgba(1, .93, .5, .55 * a); c.fill()
def canh_khoi(T, b):
    bong = []; bd = 1.0 + 1.3 * _e(b, 32, .5) * (b < 40) + .9 * (b >= 57.3); cm = co_muoi(b); sm = SM * cm; q36 = _u(b, 36, 37)
    yT = lerp(BB.eta(540, T), BB.eta(540, T) - 74, 1) - (110 * math.sin(math.pi * _u(b, 36, 37.1)) if b < 37.1 else 0) - 10 * (1 - D.dap(b)); aT = lac_thung(b); lat = _k(b, 57.0, 57.5)
    def nv(c):
        BB.nuoc_sau(c, T, 'khoi', bd)
        x = (828 if B_THUNG <= b < B_LAT else 806) + 14 * math.sin(T * .8); xn = x if b > 32 else 850
        if b >= 32: nep_phao(c, xn, BB.eta(xn, T, bd) - 26, T, 100, 'cuoi' if B_NHAY <= b < B_CHOT and b % 4 >= 2 else None, not (B_NHAY <= b < B_CHOT and b % 4 >= 2), None, .10 * math.sin(T * 2.3))
        if B_NHAY - .5 <= b < B_HOI:                                             # dàn cá múa theo phách dưới thúng
            a = min(1, (b - B_NHAY + .5) / .8) * min(1, (B_HOI - b) / .6); lac = b < B_CHOT and (b - B_NHAY) % 4 >= 2
            for i, m in enumerate(('#ff6f7d', '#ffb03a', '#ffe06a', '#7ee081', '#b58cff')):
                sd = 1 if D.ben(b, .04 * i) > 0 else -1; X = 590 + (i - 2) * 142 + 34 * D.ben(b, .04 * i); Y = 1545 + 26 * abs(i - 2) - (46 if lac else 20) * abs(math.sin(math.pi * (b - .04 * i))) + 260 * (1 - a); c.save(); c.translate(X, Y); c.rotate(-.35 * sd * (1 if lac else .4)); BB.ca(c, 0, 0, 2.5 * sd, m, T * 1.4 + i); c.restore()
        for b0 in (43, 47):                                                      # cá heo nhỏ phóng vòng cầu sau lưng thúng
            for i in range(3):
                u = _u(b, b0 - .1 + .22 * i, b0 + 1.0 + .22 * i)
                if 0 < u < 1: d = 1 if b0 == 43 else -1; X = 480 - d * lerp(250, -250, u); Y = lerp(WL + 20, WL + 20, u) - 560 * 4 * u * (1 - u) * (1 - .12 * i); c.save(); c.translate(X, Y); c.rotate(d * lerp(-1.15, 1.15, u)); BB.ca(c, 0, 0, 2.7 * d, ('#ff6f7d', '#ffb03a', '#7ee081')[i], T * 2 + i); c.restore()
        if b < B_THUNG or b >= B_LAT:                                            # cả hai dưới nước: thầy quẫy, trò chìm
            k = b - 32 if b < B_THUNG else b - B_LAT; xm = 385 if b < B_THUNG else 540; roi = _u(k, 0, .8); ym = BB.eta(xm, T, bd) + 58 * cm + 8 * math.sin(T * 9) - 130 * math.sin(math.pi * roi) * (b >= B_LAT)
            pm = vung(T, 15); RM.muoi(c, xm, ym, sm, pm, 'hoang', (0, -.4), 0, T); day_coi(c, xm, ym, sm, pm, 0, 0, T)
            if b < B_THUNG: tan(c, xm, ym - 60 * cm, T, b, 18, 120)
            xg = lerp(215, 250, _u(k, 0, 3)); yg = lerp(1330, 1490, ease(_u(k, 0, 3))); tk = b > 34.3 and b < 36
            if b >= B_LAT: xg = lerp(420, 330, _u(k, 0, 1.2)); yg = lerp(1150, 1420, ease(_u(k, 0, 1.6))) + 20 * math.sin(T * 2)
            pg = D.P(tay=((-54, -26 + 12 * math.sin(T * 7)), (54, -26 - 12 * math.sin(T * 7 + 1))), chan=((-18 + 8 * math.sin(T * 6), 4), (18 - 8 * math.sin(T * 6), 4)), rot=.12 * math.sin(T * 2))
            if b > 35.2 and b < 36: v = _k(b, 35.2, 36); xg, yg = lerp(xg, 560, v), lerp(yg, 1330, v); pg['tay'] = ((-30, -58), (30, -58))
            quay_nv(c, 'gao', xg, yg, SG, 0, pg, 'thich' if tk else ('hoang' if b < 33 or b >= B_LAT else 'to_mo'), (.8, -1) if tk else (0, -.6), (), T); bong_bong(c, xg + 10, yg - 100, T, 1, 7, 60)
        else:                                                                    # trên thúng
            if 52.2 < b < 57.4:                                                  # nắng rọi thẳng xuống Thầy Muối
                a = min(1, (b - 52.2) / .5) * min(1, (57.4 - b) / .4) * (.75 + .25 * D.dap(b)); X = 620; sx, sy = 230, 330; tan_sang(c, X, yT - 60, 120 + 12 * D.dap(b), T, a)
                for w, q in ((150, .20), (95, .24)): c.move_to(sx - 16, sy); c.line_to(sx + 30, sy - 14); c.line_to(X + w, yT); c.line_to(X - w * .8, yT + 10); c.close_path(); RM._g(c, sx, sy, X, yT, (0, (1, .96, .6, 0)), (.38, (1, .95, .55, q * .7 * a)), (1, (1, .90, .35, q * 1.7 * a))); c.fill()
            def trong(c):
                BB.thung(c, R_T, 'trong'); xg, xm = -92, 104; bb = (b - B_NHAY) % 4; n = B_NHAY <= b < B_CHOT
                pg = D.nhun(b); pm = D.nhun(b, 1, 1); bg, bm, lg, lm = 'cuoi', 'cuoi', (0, 0), (0, 0); goc = None
                if b < 37.2: u = _u(b, 36, 37.2); pg = D.P(h=30 * math.sin(math.pi * u), tay=((-50, -48), (50, -48))); pm = D.P(h=80 * math.sin(math.pi * u), tay=((-52, -48), (52, -48))); bg = 'thich'; bm = 'hoang' if u < .6 else 'to_mo'
                elif b < B_NHAY: bg = 'thich' if b < 38.6 else 'cuoi'; bm = 'to_mo' if b < 38.4 else 'cuoi'; lm = (-1, .5) if b < 38.4 else (0, 0); pg = D.tao_dang(_k(b, 37.2, 37.6), b, 3) if b < 39 else D.nhun(b)
                elif n and bb < 2: s_ = 1 if bb < 1 else -1; f = bb % 1; w = math.sin(math.pi * f); pg = D.P(rot=.16 * s_ * w, dy=10 * (1 - w), sq=1 - .07 * (1 - w), tay=((-44 + 10 * s_ * w, -4 - 16 * w), (44 + 10 * s_ * w, -4 + 16 * w))); pm = D.vo_tay(b); goc = (s_, f)
                elif n: pg = D.lac(b, 1.15); pm = D.lac(b, 1.15); bg, bm = ('cuoi', 'cuoi') if bb < 3 else ('thich', 'thich')
                elif b < B_HOI: goc = (1 if int(b) % 2 else -1, b % 1); w = math.sin(math.pi * (b % 1)); s_ = goc[0]; pg = D.P(rot=.10 * s_ * w, dy=8 * (1 - w), tay=((-44 + 10 * s_ * w, -4 - 12 * w), (44 + 10 * s_ * w, -4 + 12 * w))); bg = 'tu_hao' if b < 50 else 'cuoi'; pm = D.nhun(b, 1, 1)
                else:                                                            # nắng: Muối lớn lại, thúng nghiêng
                    f = b % 1; pm = D.P(sq=1 + .12 * math.exp(-f * 5) * (53 <= b < 57), tay=((-52, -14), (52, -14))); bm = 'thich' if b < 55 else ('to_mo' if b < 56 else 'hoang'); pg = D.nhun(b, .7) if b < 54 else D.P(rot=-aT * .6, tay=((-54, -20), (54, -20)), dx=-6); bg = 'vui' if b < 54 else ('to_mo' if b < 55.6 else 'hoang'); lg = (1, 0) if b > 53 else (0, 0)
                if goc: s_, f = goc; w = math.sin(math.pi * f); BB.mai(c, -92 + 40 * s_, -60 - 30 * w, 285, math.pi / 2 - s_ * (.95 - .75 * f)) if s_ < 0 else None
                D.ve(c, 'gao', xg, 74, SG, pg, bg, lg, chop(T), (), T); RM.muoi(c, xm, 62, sm, pm, bm, lm, chop(T, 1.5), T); day_coi(c, xm, 62, sm, pm, 0, 0, T)
                BB.thung(c, R_T, 'ngoai')
                if goc and goc[0] > 0: s_, f = goc; w = math.sin(math.pi * f); BB.mai(c, -40, -52 - 30 * w, 300, math.pi / 2 - .15 + .8 * f)
            quay(c, 512 - 60 * lat, yT + 40 * lat, aT + 1.0 * lat, trong)
        if b >= B_LAT: k = b - B_LAT; u = min(1, k / .8); quay(c, lerp(500, 300, u), BB.eta(300, T, bd) + 10 - 260 * math.sin(math.pi * u), lerp(1.4, math.pi * 1, ease(u)) + .06 * math.sin(T * 3), lambda c: (BB.thung(c, R_T * .62, 'trong'), BB.thung(c, R_T * .62, 'ngoai')))
        if 32.6 < b < B_THUNG: u = _u(b, 32.6, 33.6); quay(c, lerp(640, 588, u), BB.eta(588, T, bd) - 8 - 160 * math.sin(math.pi * u), .10 * math.sin(T * 3) + 3 * (1 - u), lambda c: (BB.thung(c, 128, 'trong'), BB.thung(c, 128, 'ngoai')))
    def tr(c):
        BB.nuoc_truoc(c, T, 'khoi', bd)
        for b0, d in ((43, 1), (47, -1)):
            for i in range(3): bot(c, 480 - d * 250, BB.eta(480 - d * 250, T), T, (b0 - .1 + .22 * i) * PH, n=18, luc=.9, seed=i + b0, rong=.9, dur=.6); bot(c, 480 + d * 250, BB.eta(480 + d * 250, T), T, (b0 + 1.0 + .22 * i) * PH, n=18, luc=.9, seed=i + b0 + 9, rong=.9, dur=.6)
        if b < B_THUNG or b >= B_LAT:                                            # bọt nước quanh thầy
            xm = 385 if b < B_THUNG else 540
            for i in range(3): t0 = math.floor(T * 3.3) / 3.3 - i * .30; bot(c, xm + 60 * (-1) ** (int(t0 * 3.3 + .5)), BB.eta(xm, T, bd) + 4, T, t0, n=16, luc=.75, seed=int(t0 * 10) % 97, rong=1.0, dur=.8)
        for b0, x, l, n in ((32, 400, 2.3, 120), (36, 540, 2.0, 100), (57.5, 520, 2.1, 110)): bot(c, x, BB.eta(x, T), T, b0 * PH, n=n, luc=l, seed=int(b0), rong=1.8, dur=1.2)
        if B_NHAY <= b < B_HOI:
            bb = b - B_NHAY; f = bb % 1
            if (bb % 4 < 2 or b >= B_CHOT): s_ = (1 if bb % 4 < 1 else -1) if b < B_CHOT else (1 if int(b) % 2 else -1); x = 512 + (70 if s_ > 0 else -330); bot(c, x, BB.eta(x, T) + 4, T, (math.floor(b) + .42) * PH, n=26, luc=.95, seed=int(b), rong=1.1, dur=.7)
        if 36 <= b < 57:                                                         # sóng rẽ hai bên thúng
            for s_ in (-1, 1):
                for i in range(4): u = (T * 1.3 + i / 4) % 1; x = 512 + s_ * (235 + 90 * u); _el(c, x, BB.eta(x, T) + 2 - 12 * u, 24 * (1 - u) + 6, 11 * (1 - u) + 3); c.set_source_rgba(1, 1, 1, .9 * (1 - u)); c.fill()
    return nv, tr, bong


# ---------------------------------------------------------------- máy quay
def cam_(T, b):
    M = lambda *m: BC.may(b, list(m))
    if b < 10: c = M((4, (195, 1010), (505, 1130), 1.40), (6.9, (198, 1010), (505, 1130), 1.48), (7.3, (205, 1005), (505, 1130), 1.46), (10, (200, 1005), (505, 1130), 1.50))
    elif b < 12: c = M((10, (268, 1050), (500, 1130), 1.22), (11, (420, 1060), (500, 1130), 1.22), (12, (640, 1130), (500, 1130), 1.28))
    elif b < 16: c = M((12, (640, 1240), (500, 1130), 1.26), (13.2, (612, 1290), (505, 1120), 1.36), (14.7, (604, 1290), (505, 1120), 1.42), (16, (580, 1270), (505, 1120), 1.40))
    elif b < 20: c = M((16, (215, 1005), (510, 1130), 1.35), (19.4, (215, 1000), (510, 1130), 1.38), (20, (215, 1000), (510, 1130), 1.38))
    elif b < 23.6: c = M((20, (365, 900), (520, 1060), 1.02), (22, (560, 860), (520, 1000), 1.0), (22.9, (560, 1080), (520, 1060), 1.02), (23.6, (560, 1080), (520, 1060), 1.02))
    elif b < 27: c = M((23.6, (130, 1010), (500, 1120), 1.42), (24.1, (90, 1030), (500, 1130), 1.56), (27, (100, 1020), (500, 1130), 1.66))
    else: c = M((27, (270, 985), (510, 1160), 1.44), (28.5, (400, 930), (510, 1120), 1.13), (30.2, (500, 850), (520, 1060), 1.02), (31.2, (520, 840), (520, 1060), 1.0), (32, (430, 860), (520, 1060), 1.04))
    if b >= B_AM:
        if b < B_THUNG: c = M((32, (520, 1230), (520, 1080), 1.12), (33, (520, 1240), (510, 1080), 1.22), (34.6, (520, 1280), (510, 1090), 1.24), (36, (530, 1260), (510, 1100), 1.20))
        elif b < B_NHAY: c = M((36, (570, 1090), (520, 1100), 1.16), (37.2, (580, 1070), (520, 1100), 1.20), (40, (612, 1060), (520, 1100), 1.29))
        elif b < B_CHOT: k = (b - B_NHAY) % 8; c = BC.may(k, [(0, (616, 1090), (520, 1110), 1.22), (3.9, (616, 1090), (520, 1110), 1.29), (4, (590, 1190), (520, 1110), 1.12), (8, (590, 1180), (520, 1110), 1.17)])
        elif b < B_HOI: c = M((48, (618, 1055), (520, 1140), 1.26), (52, (620, 1050), (520, 1140), 1.31))
        elif b < B_LAT: c = M((52, (590, 1080), (520, 1150), 1.18), (55, (600, 1080), (520, 1150), 1.23), (56.4, (612, 1060), (520, 1140), 1.31), (57.5, (612, 1090), (520, 1140), 1.31))
        else: c = M((57.5, (520, 1180), (520, 1120), 1.14), (58.6, (540, 1230), (515, 1130), 1.28), (60.25, (560, 1235), (515, 1130), 1.32), (64, (566, 1235), (515, 1130), 1.36))
    c = dict(c); nhip = b < 10 or 16 <= b < 20 or B_NHAY <= b < B_HOI; c['zoom'] = max(1.0, c['zoom'] * (1 + .018 * D.dap(b, 3) * nhip) * (1 + .005 * math.sin(T * 1.3)))
    r = [0.0, 0.0]
    for b0, m, d in ((12, 18, .4), (17, 7, .2), (18, 9, .2), (19, 12, .25), (20, 24, .5), (23, 22, .4), (24, 16, .3), (32, 60, .9), (36, 30, .5), (43, 9, .2), (47, 9, .2), (53, 7, .2), (54, 9, .2), (55, 11, .2), (56, 14, .25), (57.5, 34, .6)):
        q = BC.rung(T, b0 * PH, m, d); r[0] += q[0]; r[1] += q[1]
    if 28.8 < b < 32: a = 5 * _u(b, 28.8, 32); r[0] += a * math.sin(T * 71); r[1] += a * math.cos(T * 63)
    c['rung'] = (c['rung'][0] + r[0], c['rung'][1] + r[1]); return kep_may(c)


def ve(T, chu, cam=None):
    b = T / PH; bo = b < B_AM; nv, tr, bong = (canh_bo if bo else canh_khoi)(T, b); cam = cam or cam_(T, b)
    # bóng cần có trước khi vẽ nhân vật: chạy thử lên mặt nháp nhỏ
    import cairocffi as cairo
    if bo: nv(cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4))); bong_ = [q for q in bong]
    else: bong_ = []
    img = BB.lay('bo' if bo else 'khoi').ve(T, ve_nhan_vat=nv, ve_truoc=tr, bong=bong_, huong_nang=(-.5, -.8), co_nv=.75, **cam)
    img = cham(hau_ky(img, proj(cam, *BB.SUN), T, tia=.12, hat=1.6, am=.12))
    if B_NHAY <= b < B_CHOT: d = D.dap(b, 2.2); img = np.clip(img.astype(np.float32) * (1 + .06 * d), 0, 255).astype(np.uint8)
    if 29.2 < b < 32: a = .30 * _k(b, 29.2, 31.2); img = np.clip(img.astype(np.float32) * (1 - a * np.float32([.55, .85, 1.0])), 0, 255).astype(np.uint8)   # bóng sóng phủ xuống
    for b0, m, d in ((31.84, 1.0, .5), (36, .45, .25), (57.5, .5, .25)):
        if b0 * PH <= T < b0 * PH + d: a = m * (1 - (T - b0 * PH) / d) ** 1.4; img = np.clip(img * (1 - a) + 252 * a, 0, 255).astype(np.uint8)
    def tren(c):
        for q in (37, 43, 47): [confetti(c, T, q * PH, x0, 1150, 22, 760, q + j, 1.6) for j, x0 in enumerate((20, 1060))]
        chu(c, cam, T, b)
    return ve_chu_len(img, tren)


# ---------------------------------------------------------------- chữ
BUOC = [('CHÈO', 'ROW', '#d6247f'), ('CHÈO', 'ROW', '#0b6bcb'), ('LẮC', 'ROCK', '#14753f'), ('LƯ!', 'SWAY!', '#bf3d12')]
def the_buoc(c, b, y=330):
    bb = b - B_NHAY; hien = int(bb % 4) if bb >= 0 else -1
    for i in [q for q in range(4) if q != hien] + ([hien] if hien >= 0 else []):
        vi, en, m = BUOC[i]; on = i == hien; s = 1 + (.12 + .12 * math.exp(-(bb % 1) * 5)) * on; c.save(); c.translate(160 + i * 215, y); c.scale(s, s)
        rrect(c, -95, -62, 190, 124, 28); c.set_source_rgba(*(rgb(m)[:3] if on else rgb('#123a63')[:3]), 1 if on else .85); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1 if on else .5); c.set_line_width(6 if on else 3.5); c.stroke()
        c.select_font_face('Montserrat', 0, 1); c.set_source_rgba(1, 1, 1, 1 if on else .85); c.set_font_size(54); w = c.text_extents(vi)[4]; c.move_to(-w / 2, 8); c.show_text(vi); c.set_font_size(26); w = c.text_extents(en)[4]; c.move_to(-w / 2, 46); c.show_text(en); c.new_path()
        ghi_hop_chu(c, -95, -62, 95, 62, vi, '#ffffff', m if on else '#123a63', 'the_buoc'); c.restore()
def chu(c, cam, T, b):
    pr = lambda x, y: proj(cam, x, y); K = '#6b3410'; g = lambda q: q * PH; X = dict(stroke=K, bg='#3aa9ff')
    thoai(c, 'Tui muốn\nhọc BƠI!', 'I want to learn to swim!', 420, 440, *pr(162, 800), T, g(4.15), g(6.85), 66)
    thoai(c, 'Dễ ợt! Có THẦY\nMUỐI đây!', 'Easy! Coach Salt is here!', 540, 440, *pr(385, 960), T, g(7.1), g(9.9), 60)
    pop_text(c, 'LẦN 1', 250, 430, T, g(10.05), .62, 96, **X); pop_text(c, 'TÕM!', 640, 640, T, g(12) + .03, .5, 128, stroke='#1f4e6b', bg='#9ad0ff')
    cap(c, 'Gạo thì CHÌM…\nnón thì NỔI!', 'Rice sinks… the hat floats!', T, g(13.25), g(15.9), 420, 62)
    pop_text(c, 'LẦN 2', 250, 430, T, g(16.05), .75, 96, **X)
    for i, q in enumerate((17, 18, 19)): pop_text(c, 'PHÙ!', 800 - 30 * i, 560 - 40 * i, T, g(q) + .02, .22, 62 + 16 * i, stroke='#1f4e6b', bg='#dff1ff')
    pop_text(c, 'XÌÌÌÌ!!!', 430, 430, T, g(20.05), .9, 120, stroke=K, bg='#ffb52e'); pop_text(c, 'TÕM!', 640, 640, T, g(23) + .03, .28, 104, stroke='#1f4e6b', bg='#9ad0ff')
    pop_text(c, 'BỘP!', 700, 560, T, g(24) + .02, .35, 104, stroke=K, bg='#ffb52e')
    thoai(c, 'Phao cho tớ hả?\nCảm ơn nha!', 'A float for me? Thanks!', 500, 500, *pr(-30, 900), T, g(24.8), g(26.95), 60)
    thoai(c, 'LẦN 3: lần này…\nchắc ăn nè!', 'Try 3: this time for sure!', 470, 460, *pr(172, 800), T, g(27.1), g(29.7), 60)
    pop_text(c, 'Ủa…?', 330, 560, T, g(30.45), .55, 92, stroke='#2c3e50', bg='#dff1ff')
    pop_text(c, 'ẦM!!!', 480, 430, T, g(32) + .04, .42, 170, stroke='#1f4e6b', bg='#9ad0ff')
    thoai(c, 'CỨU!!! Tui là MUỐI…\nxuống nước là TAN!', "HELP! I'm SALT… I dissolve in water!", 510, 450, *pr(385, 1090), T, g(33.0), g(35.95), 60)
    pop_text(c, 'Ý HAY!', 560, 1440, T, g(34.75), .42, 70, stroke=K, bg='#ffb52e')
    pop_text(c, 'BẬT LÊN!', 470, 330, T, g(36) + .03, .38, 92, stroke='#a3281e', bg='#ffe27a')
    cap(c, 'Nón lá lật ngược…\nthành THUYỀN THÚNG!', 'Flip the hat… a basket boat!', T, g(37.1), g(39.75), 400, 60)
    if 39.95 <= b < B_CHOT: the_buoc(c, b)
    cap(c, 'Không biết BƠI…\nthì mình CHÈO!', "Can't swim? Then ROW!", T, g(48.1), g(51.7), 390, 66)
    cap(c, 'Bạn biết BƠI hay biết CHÌM?\nTheo dõi: tập sau có BÁNH MÌ!', 'Swimmer or sinker? Follow: next up, bánh mì!', T, g(52.05), g(56.9), 390, 50)
    nhan_nang(c, T, g(52.9), g(56.7))
    pop_text(c, 'ÙM!', 480, 430, T, g(57.5) + .03, .4, 140, stroke='#1f4e6b', bg='#9ad0ff')
    if b >= 58.4: pop_text(c, 'CỨU!!!', 760, 690, T, g(58.4), 9, 88, stroke=K, bg='#ff6b6b')


def nhan_nang(c, T, t0, t1, y=640):
    """Nhãn vàng nhỏ: vì sao Muối lớn lại."""
    if not t0 <= T <= t1: return
    s = max(.02, back((T - t0) / .25, 1.8)) * (1 - .9 * ease((T - t1 + .15) / .15)); vi, en = 'Nắng lên… MUỐI LỚN LẠI!', "Sun's out… Salt grows back!"
    c.save(); c.translate(500, y); c.scale(s, s); c.select_font_face('Montserrat', 0, 1); c.set_font_size(46); w = c.text_extents(vi)[4]; L = w / 2 + 34
    rrect(c, -L, -52, 2 * L, 104, 30); c.set_source_rgba(*rgb('#ffdf5e')); c.fill_preserve(); c.set_source_rgba(*rgb('#a3581e')); c.set_line_width(5); c.stroke()
    c.set_source_rgba(*rgb('#5a2410')); c.move_to(-w / 2, 0); c.show_text(vi); c.select_font_face('Montserrat', 0, 0); c.set_font_size(27); w = c.text_extents(en)[4]; c.move_to(-w / 2, 35); c.show_text(en); c.new_path()
    if T - t0 > .25: ghi_hop_chu(c, -L, -52, L, 52, vi, '#5a2410', '#ffdf5e', 'nhan')
    c.restore()


def canh_mo(c, t, dur):                                                          # móc câu 0–1,6 s, tua lại đến 2,13 s
    if t < 3 * PH:
        def ch(c, cam, T, b):
            pop_text(c, 'CỨU!!!', 760, 690, t + 1, 0, 9, 88, stroke='#6b3410', bg='#ff6b6b'); cap(c, 'Thầy dạy bơi…\nKHÔNG BIẾT BƠI?!', "The swim coach… CAN'T SWIM?!", t + .3, 0, 2.2, 400, 64)
        return ve(DUR + t, ch)
    k = (t - 3 * PH) / PH; i = min(2, int(k * 3)); f = (k * 3) % 1; b = [38.5, 22.2, 13.6][i] - f * .8
    def ch(c, cam, T, b_):
        pop_text(c, 'TUA LẠI…', 480, 400, t, 3 * PH, .42, 104, stroke='#2c3e50', bg='#dfe6e9'); c.set_source_rgba(1, 1, 1, .16)
        for q in range(7): c.rectangle(0, (q * 290 - t * 2600) % 1920, 1080, 6); c.fill()
    return ve(b * PH, ch)
def canh_chinh(c, t, dur): return ve(4 * PH + t, chu)


SCENES = [(canh_mo, 4 * PH), (canh_chinh, DUR - 4 * PH)]; MOOD = 'vui'; BPM = 112.5
