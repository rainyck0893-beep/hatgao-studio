"""Clip mẫu 21 giây cho hai dấu riêng của Hạt Gạo (engine/trend_rieng.py): "Ai cũng NGỦ… TRỪ TUI!" lật thành "Ai cũng NO… TRỪ TUI…", rồi BA MẶT. 120 BPM.
Chạy trong skill/kenh-zza-shorts/engine:
  export PYTHONPATH=.:../../../thu_nghiem/trend
  python3 ../../../thu_nghiem/trend/mau_tru_tui.py /tmp/mau_tt.wav                # nhạc, có giọng thật nếu có file giọng ngoài kho: KHÔNG commit
  python3 render_song_song.py mau_tru_tui ../out/tt_kt.mp4 4
  ffmpeg -y -i ../out/tt_kt.mp4 -i /tmp/mau_tt.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart ../out/tt.mp4"""
import math, random, sys
import boi_canh as BC, dieu_nhay as D, nang_cap as NC, trend_rieng as TR, ruong_muoi as RM
from core import ease, lerp
from dao_cu import cay_xoai, trai_xoai, la_roi, ro_tre
from fx import pop_text, dust, zzz, mo_hoi
from nang_cap import hau_ky, cham, ve_chu_len, phu_de, thoai_sn

HN, SUN = BC.THONG_TIN['vuon_xoai']['huong_nang'], BC.THONG_TIN['vuon_xoai']['mat_troi']
BC.chuan_moi(); NC.bat_hinh_moi(HN)
PH, DAI = .5, 21.0; k_ = lambda t, a, b: ease((t - a) / (b - a)); kep = TR.kep
# mốc giây: khoe · hái · gục · các bạn tỉnh · Gạo dậy · xìu · ba mặt · cả nhóm
T_HAI, T_MET, T_GUC, T_TINH, T_AN, T_DAY, T_XIU, T_MAT, T_NHOM, T_LAP = 2.5, 7.5, 9.0, 9.75, 11.0, 12.25, 13.0, 15.5, 18.0, 20.25
MOC3 = (T_MAT, T_MAT + .75, T_MAT + 1.5, T_NHOM); SO_TRAI = 8; T_RUNG = [3.5 + PH * i for i in range(SO_TRAI)]
GX, GY, SG = 505, 1660, 285; RX, RY, RW = 800, 1712, 270                    # Hạt Gạo; rổ (tâm miệng rổ)
BAN = {'nep': (196, 1650, 222, ('khan',)), 'muoi': (738, 1452, 150, ()), 'caphe': (880, 1596, 212, ())}


def _xe(i, seed=5): r = random.Random(seed + i); return r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 6)


def ro(c, n, lat=0.0):
    """Rổ ngửa: xoài chất đống sau miệng rổ rồi tới thân rổ. lat: nghiêng rổ (radian)."""
    h = .46 * RW; c.save(); c.translate(RX, RY); c.rotate(lat); c.translate(0, -h)
    for i in range(n): a, b, q = _xe(i); hang = i // 4; trai_xoai(c, (i % 4 - 1.5) * RW * (.21 - .02 * hang) + 8 * a, -8 - 38 * hang + 6 * b, .74, .5 * a)
    c.restore(); c.save(); c.translate(RX, RY); c.rotate(lat); ro_tre(c, 0, -h, RW, math.pi); c.restore()


def hat_xoai(c, x, y, q):
    """Hột xoài đã gặm sạch."""
    c.save(); c.translate(x, y); c.rotate(q); NC._el(c, 0, 0, 25, 12); c.set_source_rgba(.95, .84, .55, 1); c.fill_preserve(); c.set_source_rgba(.5, .32, .12, 1); c.set_line_width(2.6); c.stroke()
    for i in (-1, 0, 1): c.move_to(-14, i * 4); c.line_to(14, i * 4 + 1)
    c.set_line_width(1.3); c.stroke(); c.restore()


def ngu(t, i): return D.P(rot=(-.30, .30, .16)[i], dy=17 + 2.4 * math.sin(t * 2.6 + i), sq=.90 + .025 * math.sin(t * 2.6 + i), tay=((-44, 30), (44, 30)), chan=((-24, 0), (26, 0)))
def no(t, i): return D.P(rot=(-.10, .10, .06)[i], dy=15, sq=.70 + .02 * math.sin(t * 6 + i), tay=((-33, 34), (33, 34)), chan=((-30, 0), (30, 0)))
def nhai(t, i): return D.P(rot=(-.06, .04, .06)[i], dy=9 + 2 * abs(math.sin(t * 9 + i)), sq=.84 + .05 * math.sin(t * 18 + i), tay=((-19, 25), (19, 25)), chan=((-26, 0), (26, 0)))


def gam(c, ten, x, y, s, p, t, i):
    """Chụp trái xoài từ rổ, hai tay cầm ngay dưới miệng, mỗi tiếng rộp mất một miếng, cuối cùng còn hột văng xuống đất."""
    u = kep((t - T_AN) / .22); an = kep((t - T_AN - .25 - .06 * i) / 1.45); n = int(an * 4) / 4; mx, my = D.diem(ten, x, y, s, p, (0, 26)); co = .40 * s / 100 * (1 - .62 * n)
    if n >= 1: q = kep((t - T_AN - 1.7 - .06 * i) / .4); hat_xoai(c, mx + (40 - 60 * i) * q, lerp(my, y + 6, q * q), 6 * q); return
    trai_xoai(c, lerp(RX, mx, u), lerp(RY - 190, my, u) - 330 * u * (1 - u), co, .3, 1.0 if an > .02 else 0)
    if u >= 1:
        for j in (0, 1): hx, hy = D.diem(ten, x, y, s, p, p['tay'][j]); NC._el(c, hx, hy, .066 * s, .066 * s); c.set_source_rgba(*NC.INK); c.fill()
        w = (an * 4) % 1
        for j in range(5): a = -2.6 + .55 * j; d = (.08 + .30 * w) * s; NC._el(c, mx + d * math.cos(a), my + d * math.sin(a) + .22 * s * w * w, 5 * (1 - w) + 1, 5 * (1 - w) + 1); c.set_source_rgba(1, .80, .22, 1 - w); c.fill()      # vụn xoài văng


def ban_be(c, t):
    """Ba bạn: ngủ → mở mắt từng phách → nhai → no căng → cùng làm điệu bộ."""
    for i, ten in enumerate(('muoi', 'caphe', 'nep')):
        x, y, s, pk = BAN[ten]; tt = T_TINH + .40 * i; bc, look, chop, b = 'vui', (0, 0), 1.0, -9
        if t < tt: p = ngu(t, i)
        elif t < T_AN:
            u = t - tt; p = D.tron(ngu(t, i), D.P(sq=1.05, dy=-2, tay=((-46, 6), (46, 6)), rot=0), TR._bat(u / .25)); chop = 0.0; hx = 1 if x < RX else -1
            bc, look = ('to_mo', (hx, .25)) if t < tt + .55 else ('ranh', (hx, .3))
        elif t < T_NHOM: p = nhai(t, i) if t < T_XIU + .4 else no(t, i); chop = 0.0; bc, look = ('cuoi', (0, 0)) if t < T_XIU + .4 else ('tu_hao', (0, 0))
        elif t < T_LAP + .2 * i: b = (t - T_NHOM) / PH; p = TR.tru_tui(b, 'khoe'); bc, look, chop = TR.mat_tru_tui(b, 'khoe')
        else: p = D.tron(TR.tru_tui(5, 'khoe'), ngu(t, i), kep((t - T_LAP - .2 * i) / .22))                                         # gục ngủ lại từng bạn: nối khung đầu
        ve = (lambda: RM.muoi(c, x, y, s, p, bc, look, chop, t)) if ten == 'muoi' else (lambda: D.ve(c, ten, x, y, s, p, bc, look, chop, pk, t))
        ve()
        if b > -9: TR.tay_chi(c, ten, x, y, s, p, b)
        if t < tt or t > T_LAP + .2 * i + .2: zzz(c, x + 30, y - 1.75 * s, t + .4 * i)
        if T_AN <= t < T_XIU + .2: gam(c, ten, x, y, s, p, t, i)


def gao(t):
    """(tư thế, biểu cảm, nhìn, chớp, b điệu bộ, kiểu)."""
    if t < T_HAI: b = t / PH; return TR.tru_tui(b), *TR.mat_tru_tui(b), b, 'khoe'
    if t < T_RUNG[0] - .5: p = D.tron(D.P(), D.P(sq=1.07, dy=-3, tay=((-50, -48), (50, -48))), TR._bat((t - T_HAI) / .3)); p['h'] = 26 * abs(math.sin((t - T_HAI) / PH * math.pi)); return p, 'thich', (.1, -1), 0.0, -9, 'khoe'
    if t < T_MET:
        b = (t - T_RUNG[0]) / PH; n = max(0, math.floor(b + .5)); met = n / SO_TRAI; p = D.dam(b, n, 1.0 - .45 * met, .5, -1 if n % 2 else 1); p['sq'] -= .05 * met
        return p, ('thich', 'cuoi', 'cuoi', 'nham', 'nham', 'lo', 'lo', 'lo', 'lo')[min(8, n)], (.2, -.7), 0.0, -9, 'khoe'
    if t < T_GUC: u = t - T_MET; q = kep(u / 1.4); return D.P(rot=.16 * math.sin(u * 4.6) * (1 + q), dy=6 + 8 * q, sq=.97 - .07 * q, tay=((-40, 32), (40, 32)), nrot=.12 * math.sin(u * 4.6 - .6)), 'tu_hao' if u < .5 else 'ngai', (0, .4), kep((u - .7) / .5), -9, 'khoe'
    if t < T_DAY + .12:
        u = t - T_GUC; k = kep(u / .22) ** 2; e = math.exp(-max(0, u - .22) * 6) * (u > .22)
        return D.tron(D.P(dy=14, sq=.90, tay=((-40, 32), (40, 32))), D.P(rot=-1.38, dx=-14, dy=38 - 9 * e, sq=1 + .03 * math.sin(t * 2.6), tay=((-34, 34), (34, 34)), chan=((52, -10), (66, -34)), nrot=.10), k), 'nham' if u < .5 else 'vui', (0, 0), 1.0, -9, 'khoe'
    if t < T_XIU: u = t - T_DAY - .12; return D.tron(D.P(rot=-1.38, dx=-14, dy=38, chan=((52, -10), (66, -34))), D.P(sq=1.08, dy=-3, tay=((-52, -14), (52, -14))), TR._bat(u / .3)), 'to_mo', (.9 if u > .4 else 0, .2), 0.0, -9, 'khoe'
    if t < T_NHOM: b = (t - T_XIU) / PH; return TR.tru_tui(b, 'xiu'), *TR.mat_tru_tui(b, 'xiu'), b, 'xiu'
    b = (t - T_NHOM) / PH; m = TR.mat_tru_tui(b) if t < T_LAP + .15 else ('ranh', (-1, 0) if t < T_LAP + .5 else (1, 0), 0.0); return D.tron(TR.tru_tui(b), D.P(), .6 * k_(t, T_LAP + .3, DAI)), *m, b if t < T_LAP + .4 else -9, 'khoe'


def may_(t):
    cao = 1.9 * SG; nhom = lambda g, z, x=540, y=1400: (g, (x, y), (540, 1210), z); trung = lambda g, z=1.0: (g, (GX + 4, GY - cao * .5), (515, 1335), 1.50 * z)
    ro_ = lambda g, z: (g, ((GX + RX) / 2, 1450), (530, 1210), z)
    M = [nhom(0, 1.14, 530), nhom(.35, 1.17, 505), nhom(.5, 1.17, 505), nhom(.85, 1.17, 575), nhom(1.0, 1.17, 570), *BC.cat(1.40, nhom(0, 1.18, 540), trung(0, .94)), trung(1.62, 1.06), trung(2.45, 1.09),
         *BC.cat(T_HAI, trung(0, 1.09), (0, (540, 1180), (540, 1130), 1.0)), (3.2, (540, 1170), (540, 1130), 1.04), *BC.cat(3.4, (0, (540, 1170), (540, 1130), 1.05), ro_(0, 1.10)), ro_(5.2, 1.22), *BC.cat(5.42, ro_(0, 1.22), (0, (RX - 25, 1560), (540, 1080), 2.05)), (6.38, (RX - 25, 1555), (540, 1080), 2.15), *BC.cat(6.42, (0, (RX - 25, 1555), (540, 1080), 2.15), trung(0, 1.20)), trung(7.4, 1.30),
         *BC.cat(7.5, trung(0, 1.30), trung(0, .92)), trung(8.8, 1.0), *BC.cat(8.92, trung(0, 1.0), nhom(0, 1.12)), nhom(9.6, 1.14), *BC.cat(9.7, nhom(0, 1.14), (0, (775, 1470), (520, 1130), 1.95)), (10.9, (775, 1470), (520, 1130), 2.05), *BC.cat(10.95, (0, (775, 1470), (520, 1130), 2.05), nhom(0, 1.13)), nhom(11.68, 1.15), *BC.cat(11.72, nhom(0, 1.15), (0, (800, 1450), (540, 1120), 2.0)), (12.2, (800, 1450), (540, 1120), 2.1),
         *BC.cat(T_DAY, (0, (800, 1450), (540, 1120), 2.1), trung(0, .98)), trung(12.95, 1.04), *BC.cat(T_XIU, trung(0, 1), nhom(0, 1.12)), nhom(14.2, 1.15), *BC.cat(14.42, nhom(0, 1.15), trung(0, .92)), trung(15.5, 1.02), *BC.cat(T_NHOM, trung(0), nhom(0, 1.02)), nhom(19.4, 1.02), nhom(19.55, 1.05), nhom(T_LAP, 1.05), nhom(21, 1.14)]
    r = [0.0, 0.0]
    for g, a, d in [(1.5, 16, .3), (T_GUC + .22, 20, .35), (19.5, 18, .3)] + [(q, 6, .2) for q in T_RUNG]: x = BC.rung(t, g, a, d); r[0] += x[0]; r[1] += x[1]
    return BC.giu_khung(BC.may(t, M, rung=tuple(r), troi=.008), [])


def chu(c, t):
    TR.chu_tru_tui(c, t, 0.0, PH, 'NGỦ', "Everybody's asleep…", giu=1.9, y=296)
    if 2.62 <= t < 3.4: phu_de(c, 'Xoài của TUI hết!', 'All mine!', t, 2.62, 3.35, 380, 74)
    for i, g in enumerate(T_RUNG):
        pop_text(c, str(i + 1), 800, 560, t, g + .42, .40 if i < 7 else .48, 190 if i < 7 else 260, stroke='#6b3410')
    if T_MET + .5 <= t < 8.85: phu_de(c, 'Mệt… xíu… thôi…', 'Just… a quick… rest…', t, T_MET + .5, 8.8, 420, 66)
    pop_text(c, 'RỘP RỘP!', 520, 640, t, T_AN + .28, .75, 120, stroke='#6b3410', bg='#ffb52e')
    TR.chu_tru_tui(c, t, T_XIU, PH, 'NO', "Everybody's full…", 'EXCEPT ME…', 'xiu', giu=1.9, y=296)
    if t >= T_NHOM: TR.o_trong(c, t, T_NHOM + .1, DAI, 360)


def _dut(c, x, y, s, u, n):
    """Hạt Nếp ló vô từ mép phải, chìa trái xoài CUỐI CÙNG (đã cắn một miếng) để làm hoà."""
    xx = lerp(1360, 1085 if n < 2 else 1000, u); q = .10 * (n == 2) * math.sin(u * 9); p = D.P(rot=-.20 + q, tay=((-62, 8), (40, 26)), chan=((-20, 0), (20, 0)), sq=1.02)
    D.ve(c, 'nep', xx, y + 14, 430, p, 'cuoi' if n == 2 else 'ngai', (-1, 0), 0.0, ('khan',), 0.0); hx, hy = D.diem('nep', xx, y + 14, 430, p, p['tay'][0])
    trai_xoai(c, hx - 34, hy - 44, 1.75, -.25, 1.0); TR.ban_tay(c, hx, hy, 30, math.pi + .5, 'xoe')


def canh(t0):
    def f(c, tc, dur):
        t = t0 + tc
        if T_MAT <= t < T_NHOM: return ve_chu_len(TR.canh_ba_mat(t, MOC3, vat=_dut), lambda c: None)
        cam = may_(t); p, bc, look, chop, b, kieu = gao(t); lac = sum(.030 * math.exp(-(t - g) * 5) * math.sin((t - g) * 28) for g in T_RUNG if g <= t < g + 1); dem = sum(t >= g + .42 for g in T_RUNG)

        def nv(c):
            cay_xoai(c, 520, 1310, t, lac, (not T_RUNG[6] <= t < T_NHOM, not T_RUNG[7] <= t < T_NHOM), ve_co=True, huong=HN); ban_be(c, t)
            for i, g in enumerate(T_RUNG):
                if g <= t < g + .42: u = (t - g) / .42; a, b_, q = _xe(i); trai_xoai(c, lerp(560 + 200 * a, RX + 30 * a, u ** .55), lerp(880 + 90 * b_, RY - 150 - 30 * (dem // 4), u * u), .8, q * u)
            if t < T_DAY: ro(c, dem if t < T_AN else max(0, SO_TRAI - 3 - int((t - T_AN - .25) / .2)))
            elif t >= T_NHOM: ro(c, 0)
            else:
                ro(c, 0, -.42)
                for i in range(7): a, b_, q = _xe(i, 40); hat_xoai(c, 560 + 95 * (i - 2) + 26 * a + (150 if i > 2 else -40), 1770 + 26 * b_, q)
            D.ve(c, 'gao', GX, GY, SG, p, bc, look, chop, ('non',), t); TR.tay_chi(c, 'gao', GX, GY, SG, p, b, kieu)
            if 5.5 < t < T_GUC:
                for i in range(2): mo_hoi(c, GX + (-118, 122)[i], GY - 280 + 26 * math.sin(t * 9 + i), 13)
            if T_GUC + .4 < t < T_DAY: zzz(c, GX - 230, GY - 170, t)
            dust(c, GX, GY, t, T_GUC + .20, .7, 9, 34)
            if t < 3.6 or t > T_RUNG[0]: la_roi(c, t, T_RUNG[0], 250, 850, 820, 14, 8, 2.6); la_roi(c, t, T_RUNG[4], 250, 850, 820, 14, 11, 2.6)
        bong = [(x, y + 2, .42 * s, .075 * s, .55) for x, y, s, _ in BAN.values()] + [(GX + p['dx'], GY + 2, 115, 19, .6), (RX, RY, 138, 18, .55)]
        img = BC.lay('vuon_xoai', hinh_moi=True).ve(t, ve_nhan_vat=nv, bong=bong, huong_nang=HN, co_nv=.75, **cam)
        return ve_chu_len(cham(hau_ky(img, BC.proj(cam, *SUN), t, tia=0, hat=1.6, am=.12)), lambda c: chu(c, t))
    return f


SCENES = [(canh(0.0), DAI)]; MOOD = 'vui'; BPM = 120


def nhac():
    """Màu 'hò đối đáp': dây gảy ngắt tiếng, trống hộp, vỗ tay tập thể và mộc cầm đối đáp; dừng nhạc hẳn cho hai lần TRỪ TUI."""
    import nhac_nhay as N, am_thanh2 as A2, numpy as np
    N.lam_moi(2412); A2.RL = np.random.default_rng(2412); m = N.Ban(DAI); g = lambda b: b * PH
    HOA = {'C': (48, (60, 64, 67)), 'Am': (45, (60, 64, 69)), 'F': (41, (60, 65, 69)), 'G': (43, (59, 62, 67))}
    def nen(b0, hoa, a=1.0):
        for i, h in enumerate(hoa):
            r, hh = HOA[h]; b = b0 + 2 * i
            m.them('bass', N.tram2(r, .42, .8, 1.2), g(b), .5 * a); m.them('bass', N.tram2(r + 7, .22, .6, 1.4), g(b + 1.5), .36 * a)
            for q in (.5, 1, 1.75): m.them('nhac', N.quat2(hh, q != 1, .16, .8, .006, 'kim', 9), g(b + q), .24 * a, -.25, .1)
            for q, kk, v in ((0, 'tum', 1.), (.75, 'phot', .5), (1, 'chat', .9), (1.5, 'tum', .6), (1.75, 'phot', .5)): m.them('trong', N.cajon(kk, v), g(b + q), .5 * a, .1, .1)
            m.them('trong', N.vo2(6, .8), g(b + 1), .30 * a, 0, .2)
            for q in range(4): m.them('trong', N.chat2(q == 3, .5), g(b + q / 2), .12 * a, .35)
    def cau(ds, a=.40, cao=0):
        for b, n, d in ds: m.them('nhac', N.moc2(n + cao, .5, .85, .6), g(b), a, -.05, .15); m.them('nhac', N.dan_do(n + 12 + cao, .6, .6), g(b), a * .4, .2, .2)
    TR.nhac_tru_tui(m, 0.0, PH, 'khoe')
    nen(5, ('C', 'Am', 'F', 'G', 'C')); cau([(5, 72, .5), (5.5, 76, .5), (6, 79, .5), (6.5, 76, .5), (7, 79, .5), (7.5, 81, .5), (8, 79, .5), (9, 77, .5), (9.5, 81, .5), (10, 84, .5), (11, 79, .5), (11.5, 83, .5), (12, 86, .5), (13, 88, .5), (13.5, 86, .5), (14, 84, .5), (14.5, 79, .5)])
    for i, q in enumerate(T_RUNG): m.them('sfx', A2.l_bich(), q, .42); m.them('sfx', A2.l_poc(), q + .42, .38, .35); m.them('nhac', N.moc2((72, 74, 76, 77, 79, 81, 83, 84)[i], .5, .9, .8), q + .42, .34, .3, .2)
    m.them('sfx', A2.l_vut(), T_HAI, .4)
    for i, (n, q) in enumerate(((84, 0), (79, 1.1), (76, 2.3))): m.them('nhac', N.moc2(n, 1.2, .5 - .1 * i, .2), T_MET + q * PH, .42, 0, .4)           # chậm dần
    m.them('nhac', N.bau_buon(((74, .3), (72, .3), (67, .55))), 8.3, .34, 0, .4); m.them('sfx', A2.l_bep(), T_GUC + .2, .8); m.them('sfx', A2.l_boing(.8), T_GUC + .24, .22)
    m.them('sfx', N.de(1.7), 9.3, .10)
    for i, n in enumerate((79, 83, 88)): m.them('nhac', N.dan_do(n, .8, .8), T_TINH + .4 * i, .50, -.4 + .4 * i, .35); m.them('sfx', A2.l_poc(), T_TINH + .4 * i, .26)
    for i in range(3): m.them('sfx', A2.l_vut(.25), T_AN - .05 + .05 * i, .3, (-.5, .5, 0)[i])
    for i in range(13): m.them('sfx', A2.l_rop(7), T_AN + .25 + .125 * i, .30 + .08 * (i % 3), (-.5, .2, .5)[i % 3])
    m.them('sfx', A2.l_boing(.9), T_DAY, .55); m.them('nhac', N.dan_do(91, .6, 1), T_DAY, .4, 0, .3); m.them('giong', N.cau('01_ua'), T_DAY + .2, .85)
    TR.nhac_tru_tui(m, T_XIU, PH, 'xiu')
    for i in range(3): m.them('sfx', A2.l_rop(6), T_XIU + .12 + .5 * i, .14, (-.5, .5, 0)[i])
    TR.nhac_ba_mat(m, MOC3); m.them('sfx', A2.l_vut(.3), MOC3[2] - .36, .35, .5); m.them('sfx', A2.l_leng(), MOC3[2] + .05, .30); m.them('giong', N.cau('09_hihi', 1.05), MOC3[2] + .30, .6)
    TR.nhac_tru_tui(m, T_NHOM, PH, 'khoe'); m.them('giong', N.hey(0, 3), T_NHOM + 1.5, .55, 0, .3); m.them('sfx', A2.l_vut(.3), T_NHOM - .22, .3)
    for i, n in enumerate((67, 72, 74, 79)): m.them('nhac', N.moc2(n + 12, .7, .9, .7), T_LAP + .2 * i, .34, 0, .3); m.them('sfx', A2.l_bep(), T_LAP + .2 * i + .12, .22 * (i < 3), (.2, .5, -.5, 0)[i])      # chữ ký Sol–Đô–Rê–Sol, mỗi nốt một bạn gục
    return m


if __name__ == '__main__':
    import nhac_nhay as N
    N.ghi(N.phoi_cuoi(nhac(), nin=(1.5, 19.5), chat=-5.5, phong='san', vang=.4, bao=True), sys.argv[1]); print('ok', sys.argv[1])
