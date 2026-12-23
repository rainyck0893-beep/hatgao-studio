"""Tập 10 – Hạt Muối từ ruộng muối (Duet 23/12, ca sáng, làm từ đầu). 32 giây, 120 BPM, 16 ô nhịp; nhạc: bai_muoi.py.
Nối Tập 9: cục cơm Hạt Gạo lạt nhách + Hạt Nếp ôm chén đi kiếm MUỐI → Hạt Muối lém lỉnh: 'Bắt được tui thì cho!' →
LẦN 1 chụp hụt, bẹp xuống ruộng; LẦN 2 phóng nón, nón quay về chụp trúng Hạt Nếp; LẦN 3 lăn như banh, Hạt Muối đứng trên lưng lái thẳng vô núi muối ẦM! →
MẶN QUÁ, muối hút hết nước, cơm teo thành gạo → Hạt Nếp mất phần cơm (đảo ngược trò lặp) → điệu RẮC RẮC LẮC MẶN →
Hạt Muối no nước, rủ đi biển (gợi Tập 11 học bơi), phụt nước ra → Hạt Gạo nở lại thành cơm (nối khung đầu)."""
import math
import numpy as np, cv2
import cairocffi as cairo
from core import ease, lerp, rgb, rrect, ghi_hop_chu, W, H
from fx import pop_text, confetti, back, dust, speed_lines
import dieu_nhay as D, ruong_muoi as RM, boi_canh as BC
from dao_cu import chen, sao_choang
from nang_cap import ve_chu_len, hau_ky, cham, _el, bot, INK
from ep08_noel import proj
from ep_tiec_nhac import cap, thoai

PH = .5; Y = 1600; cv2.setNumThreads(1)
NX, NW, NH = 800, 580, 560                       # núi muối
SG, SN, SM = 185, 165, 150                       # cỡ Hạt Gạo, Hạt Nếp, Hạt Muối
P0 = .84                                         # cỡ cục cơm
T_BEP, T_CHUP, T_AM, T_MAN, T_BUP, T_XIT, T_PHONG = 7.0, 9.5, 14.0, 15.0, 18.0, 30.5, 31.0
TEO = [(16.0, .70), (16.5, .55), (17.0, .40), (17.5, .27)]                     # teo theo phách
DINH = 1560 - NH * .46 + 6                       # đỉnh núi sau khi sập


def _e(T, t0, k=6): return math.exp(-max(0, T - t0) * k) if T >= t0 else 0.0
def _di(T, t0, t1, a, b): return lerp(a, b, ease((T - t0) / (t1 - t0)))


def S(T):
    b = T / PH; d = D.dap(b)
    co = dict(on=True, x=270, y=Y, p=P0, rot=0.0, sq=1.0, h=0.0, chan=(0, 0), tay=(.2, .2), bc='vui', look=(0, 0), non=0.0, muoi_=0.0, co_chan=1.0, rung=0.0)
    G = dict(on=False, x=540, y=Y, p=D.nhun(b), bc='vui', look=(0, 0), mh=0)
    N = dict(on=True, x=600, y=Y + 10, p=D.nhun(b, 1, 1), bc='vui', look=(0, 0), chen=False, non=0)
    M = dict(on=True, x=NX, y=1006, p=D.nhun(b), bc='tu_hao', look=(0, 0), no=0.0)
    o = dict(nui=1.0, non=None, uong=0.0, phun=0.0, xit=0.0)
    buoc = 1 - .09 * d + .04 * D.dap(b + .5); nh = lambda k: (26 * max(0, math.sin(math.pi * b + k * math.pi)), 26 * max(0, -math.sin(math.pi * b + k * math.pi)))
    if T < 6:                                                                    # đi vô ruộng muối
        co.update(x=_di(T, 1.9, 3.8, 95, 270), sq=buoc, rot=.06 * D.ben(b), chan=nh(0), bc='ngai' if T < 3.2 else ('to_mo' if T < 4.4 else 'thich'), look=(.8, -.2), tay=(.25 + .15 * D.ben(b), .25 - .15 * D.ben(b)))
        N.update(x=_di(T, 1.9, 3.7, 400, 605), chen=True, bc='vui' if T < 3.6 else 'thich', look=(.4, -.3)); N['p']['h'] += 34 * abs(math.sin(math.pi * (b % 1))) * (T < 4)
        if T < 4.5: M['on'] = False
        elif T < 4.9: u = (T - 4.5) / .4; M.update(p=D.bay(u * 2, 0, 2, 120, 'sao', 0, T), bc='thich')
        else: M.update(p=D.tao_dang(ease((T - 4.9) / .15), b, 1) if T < 5.4 else D.lac(b), bc='tu_hao' if T < 5.4 else 'cuoi')
    elif T < 8:                                                                  # LẦN 1: chụp hụt
        N.update(x=_di(T, 5.9, 6.3, 605, 850), chen=True, look=(-1, -.2), bc='thich' if T < T_BEP else 'hoang')
        if T < 6.45: M.update(x=_di(T, 6.0, 6.45, NX, 520), y=lerp(1006, Y + 6, ease((T - 6.0) / .45) ** 1.4), p=D.P(rot=-.35, tay=((-46, -40), (46, -40)), chan=((-26, -4), (20, 6))), bc='cuoi')
        elif T < 6.72: M.update(x=520, y=Y + 6, p=D.lac(b), bc='tu_hao', look=(-1, -.6))
        else: M.update(x=_di(T, 6.72, 7.0, 520, 212), y=Y + 6, p=D.nhun(b) if T > 7.1 else D.P(rot=-.3, chan=((-30, -8), (24, 2))), bc='hoang' if T < 6.95 else 'cuoi', look=(1, 0))
        if T > 7.2: M['p'] = D.lac(b * 2 % 100, .7)
        if T < 6.5: q = ease((T - 6.1) / .3); co.update(sq=1 - .26 * q, bc='tu_hao', look=(1, 0), tay=(-.3 * q, -.3 * q))
        elif T < T_BEP: u = (T - 6.5) / .5; co.update(x=lerp(270, 505, u), h=250 * 4 * u * (1 - u), sq=1.12, rot=1.45 * ease(u), bc='thich' if u < .6 else 'hoang', tay=(1, 1), chan=(-20, -30), co_chan=.7)
        else:
            k = T - T_BEP; q = ease((k - .55) / .3); co.update(x=505, sq=lerp(.56 + .10 * math.exp(-k * 5) * math.cos(k * 22), 1, q), rot=0, bc='nham' if k < .6 else 'ngai', tay=(lerp(-.05, .2, q),) * 2, chan=(0, 0), co_chan=lerp(.12, 1, q), look=(-1, 0))
            N['p'] = D.bay(k / PH, 0, 1.6, 190, 'co', 0, T) if k < .8 else D.nhun(b)
    elif T < 11.5:                                                               # LẦN 2: phóng nón
        co.update(x=505, look=(-1, 0), bc='tu_hao', sq=buoc, chan=nh(0), tay=(.2, .3)); M.update(x=212, y=Y + 6, p=D.lac(b), bc='cuoi', look=(1, 0)); N.update(x=835, look=(-1, 0), chen=False)
        t0 = 8.5
        if T < 8.25: co.update(tay=(.9 * ease((T - 8) / .2), .3))
        elif T < t0: q = ease((T - 8.25) / .22); co.update(tay=(lerp(.9, .3, q), 1.0 * q), rot=.22 * q, bc='tu_hao', non=-9000, chan=(0, 0)); o['non'] = (co['x'] + 230, 1240, .25, 2.0)
        elif T < 10:
            co.update(non=-9000, rot=-.16 * _e(T, t0, 4), tay=(1.0 if T < 8.8 else .3, .1), bc='thich' if T < 9.05 else ('to_mo' if T < T_CHUP else 'hoang'), look=(-1, 0) if T < 9.05 else (.2 if T < 9.3 else 1, -1 if T < 9.45 else .3))
            u = T - t0
            if u < .5: q = u / .5; o['non'] = (lerp(560, 60, q), lerp(1330, 1420, q), math.sin(u * 30) * .3, 2.0)
            elif T < T_CHUP: q = (u - .5) / .5; a = math.pi * (1 - q); o['non'] = (460 + 400 * math.cos(a) , 1420 - 420 * math.sin(a) + 60 * q, 2 * math.pi * 2 * q, 2.0)
            if 8.72 < T < 9.12: M.update(p=D.P(sq=.52, dy=0, tay=((-56, 30), (56, 30))), bc='nham')
            elif T > 9.12: M.update(look=(1, -1) if T < T_CHUP else (1, 0), bc='to_mo' if T < T_CHUP else 'cuoi', p=D.nhun(b) if T < T_CHUP else D.lac(b * 2, .7))
            N.update(bc='vui' if T < 9.3 else 'to_mo', look=(-1, -.8))
        if T >= T_CHUP:
            k = T - T_CHUP; N.update(non=1 - .3 * _e(T, T_CHUP, 9) * math.cos(k * 25), p=D.P(sq=1 - .3 * _e(T, T_CHUP, 7) * math.cos(k * 20), tay=((-52, 10 + 14 * math.sin(T * 15)), (52, 10 - 14 * math.sin(T * 15))), chan=((-18 + 6 * math.sin(T * 11), 0), (18 + 6 * math.sin(T * 11), 0))))
        if T >= 10: co.update(non=-9000, rot=0, bc='nham' if T < 10.15 else 'tu_hao', look=(0, 0), tay=(-.2, .55 + .15 * math.sin(T * 14)) if T < 11.2 else (-.4, -.4), sq=buoc if T < 11.2 else 1 - .2 * ease((T - 11.2) / .25)); M['bc'] = 'ngai' if T > 10.6 else 'cuoi'; M['p'] = D.nhun(b)
    elif T < T_AM:                                                               # LẦN 3: lăn
        N.update(x=850 + 30 * math.sin(T * 3), non=1, p=D.P(tay=((-52, 10 + 14 * math.sin(T * 15)), (52, 10 - 14 * math.sin(T * 15))), chan=((-18 + 6 * math.sin(T * 11), 0), (18 + 6 * math.sin(T * 11), 0))))
        if T < 12.2: u = (T - 11.5) / .7; x = lerp(505, 170, u ** 1.5)
        elif T < 13.45: u = (T - 12.2) / 1.25; x = lerp(170, 560, u ** 1.7)
        else: u = (T - 13.45) / .55; x = lerp(560, NX - 20, u)
        co.update(x=x, rot=(x - 505) / 185 + (2.2 * (T - 13.45) / .55 if T > 13.45 else 0), non=-9000, co_chan=0.0, bc='tu_hao' if T < 12.4 else ('hoang' if T > 13.1 else 'cuoi'), tay=(.7, .7), sq=1 + .03 * math.sin(T * 25), y=Y + 14, h=0 if T < 13.45 else 330 * math.sin(math.pi * .5 * u) , look=(0, 0))
        if T < 11.95: M.update(x=212, y=Y + 6, p=D.P(dy=4, sq=.96), bc='hoang', look=(1, 0))
        else:
            top = RM.tam_com(co['y'], P0, 1, co['h'], 0) - 172
            if T < 12.2: u = (T - 11.95) / .25; M.update(x=lerp(212, x, u), y=lerp(Y + 6, top, u) - 160 * math.sin(math.pi * u), p=D.P(chan=((-26, -14), (22, 4)), tay=((-50, -40), (50, -40))), bc='hoang')
            elif T < 13.5: q = T * 11; M.update(x=x + 10, y=top, p=D.P(rot=.10 * math.sin(q), chan=((-14 + 20 * math.sin(q), -16 * max(0, math.cos(q))), (14 - 20 * math.sin(q), -16 * max(0, -math.cos(q)))), tay=((-54, -10 + 26 * math.sin(q)), (54, -10 - 26 * math.sin(q)))), bc='hoang' if T < 12.5 else 'cuoi')
            else: u = (T - 13.5) / .5; M.update(x=lerp(570, 250, u), y=lerp(top, Y + 6, u * u) - 190 * math.sin(math.pi * u), p=D.P(rot=-2 * math.pi * ease(u), tay=((-50, -40), (50, -40)), chan=((-24, -10), (24, -10))), bc='cuoi')
    elif T < T_BUP:                                                              # kẹt trong núi muối → MẶN → teo
        k = T - T_AM; o['nui'] = lerp(1.0, .46, min(1, k / .12) ** .6); N.update(x=595 if T > 16 else 860, bc='to_mo', look=(1, -.4), chen=False, p=D.nhun(b, .5))
        if T < 14.95:
            u = k / .95; N.update(x=lerp(890, 595, ease(u / .75)), non=0, p=D.bay(min(k / PH, 1.8), 0, 1.5, 300, 'co', 0, T), bc='hoang' if u < .8 else 'to_mo'); M.update(x=250, y=Y + 6, p=D.P(sq=.95, dy=5), bc='to_mo', look=(1, -.6))
            co.update(x=NX - 10, y=Y - 150 + 12 * math.sin(T * 22) * _e(T, T_AM, 4), rot=math.pi + .10 * math.sin(T * 17) * (T > 14.45), non=-9000, bc='nham', chan=(24 * math.sin(T * 19) * (T > 14.45), -24 * math.sin(T * 19) * (T > 14.45)), sq=1 - .2 * _e(T, T_AM, 6), muoi_=.5, tay=(.2, .2), kep=1)
            q = min(1, k / .98); o['non'] = (lerp(880, NX - 10, q), 1400 - 900 * math.sin(math.pi * q * .82), 4 * math.pi * q, 1.9)
        else:
            q = ease((T - 14.95) / .16); pp = P0; t0 = 15
            for t_, v in TEO:
                if T >= t_: pp0 = pp; pp = v; t0 = t_
            if T >= 16: pp = lerp(pp0, pp, back((T - t0) / .22, 3.2))
            co.update(x=NX - 10, p=pp, y=DINH + 62, h=(150 * math.sin(math.pi * min(1, (T - 14.95) / .35)) if T < 15.3 else 0), rot=math.pi * (1 - q), non=0.0 if T > 14.98 else -9000, co_chan=.6 + .4 * (T > 15.3), muoi_=1.0, bc='hoang' if T < 16 or (T % .5) < .3 else 'nham', tay=(1, 1), rung=4 if T < 16 else 7, sq=1 - .14 * _e(T, t0, 7) * (T >= 16))
            M.update(x=250, y=Y + 6, p=D.P(sq=.95), bc='to_mo', look=(1, -.6)); N.update(x=595, bc='hoang' if T < 15.6 else 'to_mo')
            if T >= 16:
                n = sum(T >= t_ for t_, _ in TEO); a = (n - 1 + ease((T - t0) / .25)) / 4; o.update(uong=1.0 if T < 17.85 else 0, xit=1.0); M.update(no=a, bc='thich', p=D.P(sq=1 + .07 * d, rot=.12, tay=((-50, -30), (50, -34)))); N.update(p=D.P(rot=-.1, tay=((-50, -20), (50, -20))), bc='hoang')
    else:
        co['on'] = False; o['nui'] = .46; G['on'] = True; M.update(x=250, y=Y + 6, no=1.0, bc='cuoi'); N.update(x=595)
        if T < 20:                                                               # ngỡ ngàng: là GẠO lại rồi
            k = T - T_BUP; G.update(x=NX - 10, y=DINH + 20, p=D.P(h=90 * 4 * min(1, k / .4) * (1 - min(1, k / .4)), sq=1 - .25 * _e(T, 18.4, 8) if T > 18.4 else 1.1), bc='hoang' if k < .3 else 'to_mo', look=(0, 0))
            if .55 < k < 1.05: G.update(look=(math.sin((k - .55) * 13), .9)); G['p']['tay'] = ((-46, -6), (46, -6))
            if k >= 1.05: G.update(bc='thich' if k < 1.5 else 'cuoi', p=D.bay((T - 19.05) / PH, 0, .95, 95, 'sao', 0, T) if T < 19.52 else D.bay((T - 19.52) / PH, 0, .95, 80, 'sieu', 0, T))
            N.update(bc='to_mo', look=(1, -.8), p=D.P(dy=2 * math.sin(T * 3))); M.update(p=D.rut_re(b), bc='tu_hao')
        elif T < 22:                                                             # Hạt Nếp: cơm của tớ đâu?!
            N.update(x=_di(T, 20, 20.35, 595, 545), chen=True, bc='to_mo' if T < 21.0 else 'lo', look=(1, -.7) if T < 21.0 else (0, .8), p=D.P(dy=2 * math.sin(T * 3), rot=.05 * math.sin(T * 5), tay=((-46, 6), (46, 6))))
            G.update(x=_di(T, 20, 20.4, NX - 10, 790), y=lerp(DINH + 20, Y, ease((T - 20) / .4) ** 1.5), p=D.P(h=70 * math.sin(math.pi * min(1, (T - 20) / .4)), tay=((-48, -8), (48, -8))) if T < 20.4 else D.rut_re(b), bc='vui' if T < 20.7 else 'ngai', look=(-1, .2), mh=1 if T > 20.8 else 0)
            if T > 21.5: G.update(p=D.nhun(b), bc='cuoi', look=(0, 0), mh=0); M.update(p=D.nhun(b))
        elif T < 26:                                                             # điệu RẮC RẮC LẮC MẶN
            bb = (b - 44) % 4
            for q, x, le in ((M, 268, 0), (G, 525, 0), (N, 775, 1)):
                p = D.lac(bb)
                if bb < 2:                                                       # RẮC: tay cao rắc muối, nghiêng một bên
                    s_ = -1 if bb < 1 else 1; v = 7 * math.sin(bb * 2 * math.pi * 3); a, z = (18 * s_ , 14), (44 * s_ + v, -52)
                    p.update(tay=((z, a) if s_ < 0 else (a, z)), rot=.13 * s_, dx=13 * s_)
                if bb >= 2.6: p = D.tron(p, D.P(dy=16, sq=.84, tay=((-50, 20), (50, 20))), ease((bb - 2.6) / .4))
                if bb >= 3: p = D.bay(bb - 3, 0, 1, 120, ('sao', 'dap', 'co')[le + (T >= 24)], 0, T)
                q.update(x=x, y=Y + (6 if q is not G else 20), p=p, bc='cuoi' if bb < 2.6 else ('nham' if bb < 3.45 else 'thich'))
            o['rac'] = bb < 2
        else:                                                                    # Hạt Muối no nước, rủ đi biển
            for q, x in ((M, 268), (G, 525), (N, 775)): q.update(x=x, y=Y + (6 if q is not G else 20))
            G.update(bc='vui', look=(-1, 0), p=D.nhun(b, .8)); N.update(bc='vui', look=(-1, 0), p=D.nhun(b, .8, 1)); M.update(p=D.nhun(b, .7), bc='to_mo' if T < 26.5 else 'cuoi', look=(0, 0))
            if T < 26.4: M['p'] = D.P(sq=1 + .12 * math.sin((T - 26) * 20) * _e(T, 26, 5)); M['bc'] = 'ha_ho' if False else 'thich'
            if 27.6 < T < 28.6: G.update(bc='to_mo' if T < 28 else 'lo', look=(-1, 0) if T < 28 else (0, .6), mh=1)
            if 28 < T < 29.5: N.update(p=D.vo_tay(b), bc='cuoi')
            if T > 28.6: G.update(bc='vui', p=D.nhun(b, .8))
            if T > 29: r = min(1, (T - 29) / 1.4); M.update(p=D.P(sq=1 + .05 * r * math.sin(T * 47), dx=3 * r * math.sin(T * 61), tay=((-40, -10), (40, -10))), bc='ngai' if T < 29.6 else 'nham'); G['look'] = N['look'] = (-1, .1); G['bc'] = N['bc'] = 'to_mo' if T > 29.6 else 'vui'
            if T > T_XIT:
                u = ease((T - T_XIT) / .5); o['phun'] = min(1, (T - T_XIT) / .15); M.update(x=_di(T, 30.9, 31.1, 268, 222), no=lerp(1, .35, ease((T - T_XIT) / 1.4)), bc='hoang' if T < 31.2 else 'thich', p=D.P(rot=-.18, sq=1 + .05 * math.sin(T * 40), tay=((-52, -20), (52, -20)))); G.update(bc='hoang', p=D.P(rot=.08, tay=((-50, -40), (50, -40)))); N.update(bc='hoang' if T < T_PHONG else 'thich')
            if T >= T_PHONG - .22:
                G['on'] = False; co['on'] = True; u = T - (T_PHONG - .22); co.update(x=590, y=Y + 14, p=lerp(.3, P0, back(u / .3, 2.4)), bc='hoang', tay=(1, 1), muoi_=.35, rung=6, look=(0, 0), chan=nh(0), sq=1 - .10 * math.sin(u * 18) * math.exp(-u * 4)); o['xit'] = ease((T - T_PHONG) / .2)
                N.update(x=_di(T, 31, 31.25, 775, 898), p=D.bay((T - 31) / PH, 0, 2, 150, 'sao', 0, T), bc='thich', chen=True)
    return co, G, N, M, o


# ---------------------------------------------------------------- máy quay
def kep_may(c):
    c = dict(c); Z, (cx, cy) = c['zoom'], c['tam_zoom']
    hut = H - ((H - cy) * Z + cy + c['rung'][1]); c['rung'] = (c['rung'][0], c['rung'][1] + max(0, hut) + 1)
    tr = -156 - ((-cx - c['rung'][0]) / Z + c['may_x'] + cx); ph = (W - cx - c['rung'][0]) / Z + c['may_x'] + cx - 1236; c['may_x'] += max(0, tr) - max(0, ph); return c


def cam_(T):
    M = lambda *m: BC.may(T, list(m)); b = T / PH
    if T < 4: c = M((2.0, (330, 1330), (520, 1130), 1.24), (4.0, (430, 1330), (530, 1130), 1.30))
    elif T < 6: c = M((4.0, (430, 1330), (530, 1130), 1.30), (4.4, (515, 1260), (530, 1110), 1.06), (6.0, (512, 1250), (530, 1110), 1.09))
    elif T < 8: c = M((6.0, (545, 1300), (530, 1120), 1.07), (6.9, (530, 1320), (530, 1120), 1.09), (7.12, (535, 1360), (530, 1120), 1.16), (8.0, (535, 1370), (530, 1130), 1.21))
    elif T < 10: c = M((8.0, (475, 1360), (540, 1120), 1.22), (8.6, (475, 1370), (540, 1120), 1.22), (9.15, (540, 1310), (540, 1120), 1.10), (9.5, (690, 1420), (540, 1140), 1.45), (10.0, (690, 1430), (540, 1140), 1.52))
    elif T < 11.5: c = M((10.0, (530, 1370), (530, 1160), 1.19), (11.5, (530, 1360), (530, 1160), 1.24))
    elif T < 14: c = M((11.5, (465, 1330), (540, 1120), 1.14), (12.2, (400, 1300), (540, 1120), 1.18), (13.4, (560, 1290), (540, 1120), 1.10), (14.0, (690, 1280), (540, 1100), 1.32))
    elif T < 14.95: c = M((14.0, (660, 1330), (540, 1120), 1.12), (14.95, (690, 1340), (540, 1120), 1.24))
    elif T < 16: c = M((14.95, (770, 1230), (540, 1160), 1.5), (16.0, (775, 1220), (540, 1160), 1.66))
    elif T < 18: c = M((16.0, (545, 1330), (530, 1130), 1.10), (16.45, (548, 1330), (530, 1130), 1.11), (16.6, (555, 1350), (530, 1140), 1.19), (16.95, (555, 1350), (530, 1140), 1.20), (17.1, (560, 1375), (530, 1150), 1.28), (17.45, (560, 1375), (530, 1150), 1.29), (17.6, (548, 1390), (535, 1160), 1.31), (18.0, (548, 1390), (535, 1160), 1.32))
    elif T < 20: c = M((18.0, (765, 1240), (540, 1190), 1.7), (20.0, (762, 1235), (540, 1190), 1.92))
    elif T < 22: c = M((20.0, (670, 1480), (540, 1240), 1.62), (21.4, (660, 1480), (540, 1240), 1.78), (22, (510, 1430), (510, 1200), 1.36))
    elif T < 26: c = M((22, (492, 1410), (505, 1190), 1.33), (24, (492, 1400), (505, 1190), 1.38), (24.01, (492, 1420), (505, 1190), 1.28), (26, (492, 1400), (505, 1190), 1.38))
    elif T < 28: c = M((26, (385, 1470), (540, 1220), 1.72), (28, (395, 1470), (540, 1220), 1.86))
    else: c = M((28, (525, 1410), (505, 1190), 1.34), (29.2, (520, 1410), (505, 1190), 1.36), (30.4, (505, 1430), (510, 1195), 1.41), (30.75, (510, 1390), (530, 1170), 1.22), (32, (550, 1350), (520, 1150), 1.22))
    c = dict(c); nhip = T < 6 or 11.5 < T < 13.4 or 22 <= T < 26 or 28 <= T < 29.5; c['zoom'] = max(1.0, c['zoom'] * (1 + .02 * D.dap(b, 3) * nhip) * (1 + .006 * math.sin(T * 1.3)))
    r = [0.0, 0.0]
    for t0, m, dai in ((2.5, 5, .2), (3.0, 5, .2), (3.5, 6, .2), (4.0, 6, .2), (T_BEP, 26, .5), (T_CHUP, 14, .3), (T_AM, 48, .8), (T_MAN, 14, .9), (16, 12, .3), (16.5, 11, .3), (17, 10, .3), (17.5, 10, .3), (T_BUP, 12, .3), (T_XIT, 14, .4), (T_PHONG, 26, .6)):
        q = BC.rung(T, t0, m, dai); r[0] += q[0]; r[1] += q[1]
    if 12.2 < T < 13.45: r[0] += 3 * math.sin(T * 70); r[1] += 3 * math.cos(T * 63)
    c['rung'] = (c['rung'][0] + r[0], c['rung'][1] + r[1]); return kep_may(c)


# ---------------------------------------------------------------- vẽ khung
def _mieng(M):                                                                   # miệng Hạt Muối (toạ độ cảnh)
    return D.diem('muoi', M['x'], M['y'], SM, M['p'], (0, 14))


def ve(T, chu, cam=None):
    co, G, N, M, o = S(T); cam = cam or cam_(T); chop = lambda k: 1.0 if ((T + k) % 2.7) < .11 else 0.0; b = T / PH
    cy = RM.tam_com(co['y'], co['p'], co['sq'], co['h'], co['co_chan'])
    def com(c, **k):
        a = dict(co); [a.pop(q, None) for q in ('on', 'kep')]; a.update(k); RM.com_nv(c, a.pop('x'), a.pop('y'), a.pop('p'), a.pop('bc'), a.pop('look'), chop(0), T, **a)
    def nep(c):
        if N['non'] <= 0: D.ve(c, 'nep', N['x'], N['y'], SN, N['p'], N['bc'], N['look'], chop(.8), ('khan',), T)
        else:
            D.ve(c, 'nep', N['x'], N['y'], SN, N['p'], 'to_mo', (0, 0), 0, ('khan',), T, mat=True)
            x, y = D.diem('nep', N['x'], N['y'], SN, N['p'], (0, -6)); k = 2.05; c.save(); c.translate(x, y + 6); c.rotate(.10 * math.sin(T * 13)); c.scale(k, k * N['non']); c.translate(0, 45); D.ve_non(c); c.restore()
        if N['chen']: x, y = D.diem('nep', N['x'], N['y'], SN, N['p'], (-46, 26)); chen(c, x, y, 1.0)
    def nv(c):
        kep = co.get('kep') and T < 14.95
        if kep: com(c)
        RM.nui(c, NX, 1560, NW * (1 + .20 * (1 - o['nui']) / .54), NH * o['nui'], T)
        if 14.0 <= T < 14.95:                                                     # miệng hố trên đống muối
            _el(c, NX - 10, 1560 - NH * o['nui'] + 14, 190, 30); c.set_source_rgba(1, .97, 1, 1); c.fill()
            for i in range(14): a = i / 14 * math.pi; RM.hat_kl(c, NX - 10 + 190 * math.cos(a), 1560 - NH * o['nui'] + 16 + 24 * math.sin(a), 13 + 4 * math.sin(i * 3), i)
        if M['on'] and M['y'] < Y - 200 and T < 6.5: RM.muoi(c, M['x'], M['y'], SM, M['p'], M['bc'], M['look'], chop(1.5), T, M['no'])
        if 4.5 < T < 5.6: RM.bung(c, NX, 1010, T, 4.5, 22, .45, 4, .8)
        if 21.4 < T < 30.6:
            for i, (x, y) in enumerate(((667, 1372), (752, 1322), (858, 1328), (965, 1415), (120, 1455), (382, 1385))):
                v = back((T - 21.5 - .07 * i) / .3, 2.2); bb = (b - 44) % 4
                if v > .02:
                    p = D.lac(bb + i % 2) if T >= 22 and T < 26 else D.nhun(b, 1, i % 2)
                    if 22 <= T < 26 and bb >= 3: p = D.bay(bb - 3, 0, 1, 90, 'sao', 0, T)
                    RM.muoi(c, x, y + 14, 72 * v, p, 'cuoi' if T < 29.6 else 'to_mo', (0, 0), 0, T + i)
        if N['on'] and T < 20: nep(c)
        if 6 < T < 14.95 or T >= 20:
            if M['on'] and not (M['y'] < Y - 200 and T < 6.5) and not 11.95 < T < 13.8: RM.muoi(c, M['x'], M['y'], SM, M['p'], M['bc'], M['look'], chop(1.5), T, M['no'])
        if co['on'] and not kep: com(c)
        if 11.95 <= T <= 13.8: RM.muoi(c, M['x'], M['y'], SM, M['p'], M['bc'], M['look'], 0, T, M['no'])
        if o['uong'] > 0:
            mx, my = D.diem('muoi', M['x'], M['y'], SM, M['p'], (16, -14)); R = 200 * co['p']; k1 = min(1, (T - 16) / .22)
            for dy, w, ca in ((-30, 24, 170), (30, 15, 110)): RM.voi(c, co['x'] - R * .96, cy + dy * co['p'], mx, my, T, 1, w, ca, 0, k1)
        if 14.95 <= T < 20: RM.muoi(c, M['x'], M['y'], SM, M['p'], M['bc'], M['look'], chop(1.5), T, M['no'])
        if o['xit'] > 0:
            R = 205 * co['p']; f = (.75 + .25 * abs(math.sin(math.pi * b))) * o['xit']
            for i, a in enumerate((-2.62, -2.05, -1.02, -.45, .12)):
                if T < 18 and i == 0: continue
                RM.xit(c, co['x'] + R * math.cos(a), cy + R * co['sq'] * math.sin(a), a, (150 + 90 * co['p']) * f, T + i * .13, 1, 17, i)
        if G['on']:
            D.ve(c, 'gao', G['x'], G['y'], SG, G['p'], G['bc'], G['look'], chop(0), ('non',), T)
            if G['mh']:
                from fx import mo_hoi
                u = (T * 1.1) % 1; x, y = D.diem('gao', G['x'], G['y'], SG, G['p'], (42, -34 + 34 * u)); mo_hoi(c, x, y, 12, min(1, 3 * (1 - u)))
        if N['on'] and T >= 20: nep(c)
        if o['phun'] > 0:
            mx, my = _mieng(M); gx = (G['x'] - 60) if G['on'] else co['x'] - 190 * co['p']; gy = Y - 150 if G['on'] else cy
            for dy, w, ca in ((-10, 26, 24), (34, 16, 6)): RM.voi(c, mx + 34, my + 6, gx, gy + dy, T, 1, w, ca, 0, o['phun'])
        if o.get('rac'):                                                          # muối rắc lấp lánh từ tay
            bb = (b - 44) % 4; s_ = -1 if bb < 1 else 1
            for q, lo, s in ((M, 'muoi', SM), (G, 'gao', SG), (N, 'nep', SN)):
                x0, y0 = D.diem(lo, q['x'], q['y'], s, q['p'], (46 * s_, -56))
                for i in range(12): u = (bb * 1.4 + i * .37) % 1; RM.hat_kl(c, x0 + s_ * 26 * math.sin(i * 2.3) + 10 * s_, y0 + 250 * u * u + 30 * u, 7, i + T * 6, min(1, 2.4 * (1 - u)))
        if o['non']: x, y, r, k = o['non']; D.ve_pk_roi(c, 'non', x, y, k, r, T)
        RM.bung(c, NX, 1330, T, T_AM, 110, 1.25, 5, 1.5); RM.bung(c, NX - 10, 1300, T, T_MAN, 34, .7, 6, .9); RM.bung(c, NX - 10, 1290, T, T_BUP, 26, .5, 9, .8)
        for t0 in (24 - .5, 26 - .5): 
            for x in (268, 525, 775): RM.bung(c, x, Y - 20, T, t0, 9, .4, int(x), .6)
        bot(c, 505, Y - 6, T, T_BEP, n=80, luc=1.5, seed=8, rong=1.7, mau=(1, .86, .8)); RM.bung(c, 505, Y - 20, T, T_BEP, 30, .6, 3, .8)
        for t0, x in ((2.5, 0), (3.0, 90), (3.5, 190), (4.0, 230)): dust(c, x if x else 20, Y + 4, T, t0, r0=90, size=30, col=(1, .85, .8))
        bot(c, 600, 1400, T, T_PHONG, n=60, luc=1.5, seed=3, rong=1.4, mau=(.6, .88, 1))
        if 11.6 < T < 13.45:
            sd = 1 if T < 12.2 else -1
            for i in range(6): q = (T * 3 + i / 6) % 1; _el(c, co['x'] + sd * (170 + 190 * q), Y - 8 - 60 * q * (1 + (i % 3) * .4), 30 * (1 - .5 * q), 24 * (1 - .5 * q)); c.set_source_rgba(1, .86, .82, .6 * (1 - q)); c.fill()
        if 7.05 < T < 7.95: sao_choang(c, 505, 1370, T, 130, 4)
    bong = []
    if co['on'] and T < 13.45 or T > 30.5: k = max(.35, 1 - co['h'] / 420) * co['p']; bong.append((co['x'], Y + 6, 200 * k, 24 * k, .8 * k))
    for q, s, w in ((G, SG, 60), (N, SN, 62), (M, SM, 66 + 30 * M['no'])):
        if q['on'] and q['y'] > Y - 30: k = max(.25, 1 - q['p']['h'] / 260); bong.append((q['x'] + q['p']['dx'], q['y'] + 2, w * s / 100 * k, w * s / 100 * k * .17, .75 * k))
    bong.append((NX + 30, 1572, NW * .52, 22, .45))
    img = RM.lay().ve(T, ve_nhan_vat=nv, bong=bong, ve_xa=[(1.7, lambda c: RM.quat(c, 940, 760, 105, T))], huong_nang=(-.6, -.7), co_nv=.75, **cam)
    img = cham(hau_ky(img, proj(cam, *RM.SUN), T, tia=.14, hat=1.8, am=.35))
    if 22 <= T < 26:                                                              # nền sáng theo phách như đèn sân khấu
        d = D.dap(b, 2.2); mau = ((1.10, .97, 1.08), (1.14, 1.04, .94), (.96, 1.10, 1.0), (.90, 1.02, 1.12))[int(b) % 4]; img = np.clip(img * (1 + (np.float32(mau) - 1) * (.35 + .65 * d)) * (1 + .09 * d), 0, 255).astype(np.uint8)
    for t0, m in ((T_AM, .85), (T_PHONG, .4), (T_BUP, .45)):
        if t0 <= T < t0 + .3: a = m * (1 - (T - t0) / .3) ** 2; img = np.clip(img * (1 - a) + 250 * a, 0, 255).astype(np.uint8)
    def tren(c):
        for t0 in (22.0, 23.5, 25.5):
            for j, x0 in enumerate((20, 1060)): confetti(c, T, t0, x0, 1180, 24, 780, int(t0 * 2) + j, 1.7)
        chu(c, cam, (co, G, N, M, o))
    return ve_chu_len(img, tren)


# ---------------------------------------------------------------- chữ
BUOC = [('RẮC', 'SPRINKLE', '#d6247f'), ('RẮC', 'SPRINKLE', '#0b6bcb'), ('LẮC', 'SHAKE', '#14753f'), ('MẶN!', 'SALTY!', '#bf3d12')]
def the_buoc(c, T, t0, y=330):
    bb = (T - t0) / PH; hien = int(bb % 4) if bb >= 0 else -1
    for i in [q for q in range(4) if q != hien] + ([hien] if hien >= 0 else []):
        vi, en, m = BUOC[i]; on = i == hien; s = 1 + (.12 + .12 * math.exp(-(bb % 1) * 5)) * on; c.save(); c.translate(160 + i * 215, y); c.scale(s, s)
        rrect(c, -95, -62, 190, 124, 28); c.set_source_rgba(*(rgb(m)[:3] if on else rgb('#3a2358')[:3]), 1 if on else .85); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1 if on else .5); c.set_line_width(6 if on else 3.5); c.stroke()
        c.select_font_face('Montserrat', 0, 1); c.set_source_rgba(1, 1, 1, 1 if on else .85); c.set_font_size(56); w = c.text_extents(vi)[4]; c.move_to(-w / 2, 8); c.show_text(vi); c.set_font_size(26); w = c.text_extents(en)[4]; c.move_to(-w / 2, 46); c.show_text(en); c.new_path()
        ghi_hop_chu(c, -95, -62, 95, 62, vi, '#ffffff', m if on else '#3a2358', 'the_buoc'); c.restore()


def chu(c, cam, st, T):
    co, G, N, M, o = st; pr = lambda x, y: proj(cam, x, y); K = '#6b3410'
    xc, yc = pr(co['x'], RM.tam_com(co['y'], co['p'], co['sq'], co['h'], co['co_chan']) - 230 * co['p'] - (60 if co['non'] > -900 else 0))
    xm, ym = pr(*D.diem('muoi', M['x'], M['y'], SM, M['p'], (0, -62))); xn, yn = pr(*D.diem('nep', N['x'], N['y'], SN, N['p'], (0, -56)))
    thoai(c, 'Tui lạt nhách à…\nphải kiếm MUỐI thôi!', "I'm so bland… I need SALT!", 500, 480, xc, yc, T, 2.15, 3.95, 56)
    thoai(c, 'Muối nè! Bắt được\ntui thì tui cho!', 'Salt? Catch me first!', 480, 420, xm, ym, T, 4.75, 5.98, 56)
    pop_text(c, 'LẦN 1', 250, 430, T, 6.02, .55, 92, stroke=K, bg='#3aa9ff'); pop_text(c, 'BẸP!', 700, 560, T, T_BEP + .03, .75, 128, stroke=K, bg='#ffb52e')
    pop_text(c, 'LẦN 2', 250, 430, T, 8.02, .5, 92, stroke=K, bg='#3aa9ff'); pop_text(c, 'VÙÙÙ…', 640, 470, T, 8.62, .62, 92, stroke='#2c3e50', bg='#dff1ff')
    pop_text(c, 'CHỤP… NHẦM!', 470, 520, T, T_CHUP + .02, .46, 78, stroke=K, bg='#ff6b6b')
    thoai(c, 'Lần này…\nchắc ăn nè!', 'This time for sure!', 400, 440, xc, yc, T, 10.22, 11.45, 58)
    pop_text(c, 'LẦN 3: LĂN!', 480, 380, T, 11.52, .8, 84, stroke=K, bg='#ff6b6b')
    pop_text(c, 'ẦM!!!', 480, 430, T, T_AM + .04, .62, 168, stroke='#7a1c10', bg='#ffb52e')
    pop_text(c, 'MẶN QUÁ!!!', 485, 350, T, T_MAN + .04, .8, 98, stroke='#a3281e', bg='#ffe27a')
    if 16 <= T < 18: cap(c, 'Muối hút hết nước…\ncơm đang TEO LẠI!', 'Salt sucks out the water… shrinking!', T, 16.1, 17.75, 400, 56)
    pop_text(c, 'BỤP!', 260, 640, T, T_BUP + .02, .4, 104, stroke=K, bg='#ffb52e')
    cap(c, 'Ủa… tui là GẠO\nlại rồi!', "I'm just a grain of rice again!", T, 18.55, 19.9, 330, 60)
    thoai(c, 'Còn CƠM của\ntớ đâu rồi?!', "Then where's MY rice?!", 380, 560, xn, yn, T, 20.35, 21.62, 60)
    if 21.95 <= T < 26: the_buoc(c, T, 22)
    thoai(c, 'Ợ… no nước quá!\nĐi BIỂN tắm hông?', 'So full of water… beach day?', 500, 520, xm, ym, T, 26.2, 27.98, 56)
    xg, yg = pr(*D.diem('gao', G['x'], G['y'], SG, G['p'], (0, -112)))
    cap(c, 'Chấm MUỐI hay NƯỚC MẮM?\nTheo dõi để cùng Gạo đi BIỂN!', 'Salt or fish sauce? Follow for the beach trip!', T, 28.08, 30.42, 390, 52)
    pop_text(c, 'PHỤT!', 260, 640, T, T_XIT + .03, .4, 104, stroke='#1f4e6b', bg='#9ad0ff'); pop_text(c, 'NỞ RA!!!', 485, 390, T, T_PHONG + .06, .8, 112, stroke='#a3281e', bg='#ffe27a')


def canh_mo(c, t, dur):                                                           # móc câu 0–2 s: đang teo, rồi tua lại
    if t < 1.3:
        def ch(c, cam, st):
            pop_text(c, 'HẢ?!', 230, 700, t, .02, .5, 104, stroke='#6b3410', bg='#ff6b6b')
            cap(c, 'Cục cơm khổng lồ…\nđang TEO LẠI?!', 'Why is the giant rice ball SHRINKING?!', t + .3, .0, 1.5, 390, 58)
        T = 16.27 + t * .78; return ve(T, ch, kep_may(BC.may(t, [(0, (590, 1330), (520, 1150), 1.22), (1.3, (585, 1330), (520, 1150), 1.30)])))
    k = (t - 1.3) / .7; i = min(2, int(k * 3)); f = (k * 3) % 1; T = [14.6, 13.2, 9.3][i] - f * .55
    def ch(c, cam, st):
        pop_text(c, 'TUA LẠI…', 480, 400, t, 1.3, .55, 104, stroke='#2c3e50', bg='#dfe6e9'); c.set_source_rgba(1, 1, 1, .16)
        for q in range(7): c.rectangle(0, (q * 290 - t * 2600) % 1920, 1080, 6); c.fill()
    return ve(T, ch)
def canh_chinh(c, t, dur): T = 2.0 + t; return ve(T, lambda c, cam, st: chu(c, cam, st, T))


SCENES = [(canh_mo, 2.0), (canh_chinh, 30.0)]; MOOD = 'vui'; BPM = 120
