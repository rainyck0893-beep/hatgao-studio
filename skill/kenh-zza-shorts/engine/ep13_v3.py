"""TẬP 13 bản v3 – ĐẸP THÌ BỊ ĂN, XẤU THÌ THOÁT (32 giây, 120 BPM, 10 cảnh). Đăng tối 24/12/2026.
Một trò duy nhất: gà giám khảo chấm ai đẹp để ăn; Hạt Gạo làm mặt xấu thì thoát; đẹp/xấu kéo cổ gà ra vào tới khi thắt nơ.
Đồ vẽ dùng chung nằm ở do_ve_tap13.py, nhạc ở bai_dep_xau.py. Dựng (đứng trong engine/):
  python3 bai_dep_xau.py nhac.wav ; python3 render_song_song.py ep13_v3 kt.mp4 4
  ffmpeg -i kt.mp4 -i nhac.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k ra.mp4      # nhạc đã -14 LUFS, đừng chuẩn hoá lần nữa"""
import math
from core import rrect, ghi_hop_chu
from nang_cap import hau_ky, cham, ve_chu_len, thoai_sn, _el
import anh_sang as AS, boi_canh as BC, nang_cap as NC, dieu_nhay as D, ruong_muoi as RM, cach_quay as CQ, do_ve_tap13 as V
from do_ve_tap13 import kep, tr, em, bat, to, tv, lap, lanh, bui_, xau, chen, dua, mot_dua, bang_so, chan_ga, no_ga, duong_toi, la_to
HN, SUN = (BC.THONG_TIN['san_vuon_chieu'][k] for k in ('huong_nang', 'mat_troi'))
BC.chuan_moi(); NC.bat_hinh_moi(HN); NC.bat_ban_tay()
MOOD, BPM, PI, PH = 'vui', 120, math.pi, .5
XG, YB, HB = 300, 1520, 92                      # bục của Gạo; mặt bục
YG, SG = YB - HB + 4, 272
XR, YR, SR = 775, 1500, 205                     # gà
XC, YC, SC = 112, 1588, 200; XM, YM, SM = 520, 1600, 190
VT1 = (391, 676)                                 # biển treo cao: đầu gà chồm lên cũng không che chữ
BIEN = {'dep': ('ĐẸP!', 'PRETTY', '10', V.XANH), 'xau': ('XẤU!', 'UGLY', '0', V.DO)}


# ------------------------------------------------------------------ máy quay, bóng, nhân vật
def bn(x, y, s): return (x, y + 2, s * .33, s * .055, .6)
def cam_(diem, vi, z, rung=(0, 0)): return AS.khung_may(diem, vi, z, rung)
def rg(t, *ds):
    r = (0, 0)
    for a in ds: b = BC.rung(t, *a); r = (r[0] + b[0], r[1] + b[1])
    return r


def G(c, x, y, s, T, p=None, bc='vui', look=(0, 0), giat=None, song=True):
    p = D.song(p or D.P(), T, 0, giat=giat) if song else (p or D.P()); D.ve(c, 'gao', x, y, s, p, bc, look, 0, ('non',), T)
def CP(c, x, y, s, T, p=None, bc='ngai', look=(0, 0), giat=None, song=True):
    p = D.song(p or D.P(), T, 1, giat=giat) if song else (p or D.P()); D.ve(c, 'caphe', x, y, s, p, bc, look, 0, (), T)
def M(c, x, y, s, T, p=None, bc='vui', look=(0, 0), giat=None, song=True):
    p = D.song(p or D.P(tay=((-46, 20), (46, 20))), T, 2, giat=giat) if song else p; RM.muoi(c, x, y, s, p, bc, look, 0, T)


# ------------------------------------------------------------------ nền, biển
def nen(c, T, bien=None, vt=(391, 742)):
    """Sân khấu; biển tên treo cao trên diềm. bien: None = THI HẠT ĐẸP, 'khong' = không biển, hoặc ('dep' | 'xau', giây từ lúc bật)."""
    V.san_khau(c, T, bien=False)
    if bien != 'khong': V.bien_ten(c, T, *vt, BIEN[bien[0]] + (bien[1],) if bien else None)


def ra(T, cam, ve, bong=(), chu=None, sau=None, bien=None, tc=0, nhay=0, vt=(391, 742)):
    cam = BC.giu_khung(cam, []); img = V.san().ve(T, ve_nhan_vat=ve, bong=bong, huong_nang=HN, co_nv=.75, ve_xa=[(1.0, lambda c: nen(c, T, bien, vt))], **cam)
    if tc: img = BC.tien_canh(img, cam, T, 'khan_gia', cao=tc, nhay=nhay)
    img = cham(hau_ky(img, BC.proj(cam, *SUN), T, tia=0, hat=1.6, am=.10))
    if sau: img = sau(img, cam)
    return ve_chu_len(img, lambda c: chu(c, cam)) if chu else img


def ban(c, x=XR, sap=0.0, w=276, h=196): V.ban_gk(c, x, 1592, w, h, sap)
def ga3(c, T, x=XR, y=YR, s=SR, **k):
    k = {'no': 1, 'kinh': None, **k}; V.ga(c, x, y, s, T, **k)


# ------------------------------------------------------------------ mặt đẹp (mặt xấu: V.xau)
def dep(T, kieu=0):
    """(tư thế, nét mặt, nhìn) khi tạo dáng đẹp."""
    p = [D.P(rot=-.10, sk=-.05, tay=((-46, 26), (52, -46)), chan=((-22, 0), (16, 0)), nrot=.06), D.P(rot=.13, tay=((-50, -44), (46, 28)), chan=((-15, 0), (25, 0)), nrot=-.05), D.P(rot=-.05, sq=1.07, tay=((-30, -52), (30, -52)), chan=((-12, 0), (12, -14)), nrot=.03)][kieu % 3]
    w = math.sin(T * 2 * PI); p['dy'] += 3 * w; p['rot'] += .02 * w; return p, ('tu_hao', 'ranh', 'thich')[kieu % 3], (0, 0)


def xem(c, T, cb='vui', mb='vui', lc=(.8, -.4), lm=(-.5, -.6), xc=XC, xm=XM, yc=YC, ym=YM, pc=None, pm=None, gc=None, gm=None):
    CP(c, xc, yc, SC, T, pc, cb, lc, giat=gc); M(c, xm, ym, SM, T, pm, mb, lm, giat=gm)


BONG = [bn(XG, YG, SG), bn(XC, YC, SC), bn(XM, YM, SM), (XR, 1594, 150, 17, .5)]
CAM1 = ((505, 1215), (540, 1150), 1.12)
DAU_TREO = (-150, -72)                            # đầu gà chồm qua đầu Gạo


# ------------------------------------------------------------------ 1. 0–4: khoe đẹp, gà nhỏ nước miếng lên nón, giơ 10
def canh_dau(T, t, bien_so=None, dau=DAU_TREO, bc='them', mo=.45, t_dg=.33, nhay=0.0, p=None, mat=None, xem_=None, chu=None, z=0.0, rung=(0, 0)):
    bx, by = V.mo_ga_o(XR, YR, SR, dau, -1, -.10); p0, m0, l0 = dep(T, 0); p = p or p0
    if mat: m0, l0 = mat
    roi = kep((t - t_dg) / .42) ** 2; hx, hy = D.diem('gao', XG, YG - nhay, SG, p, (0, -96)); cham_ = t_dg + .42
    if t > cham_: q = math.exp(-7 * (t - cham_)) * math.cos((t - cham_) * 22); p = dict(p); p['ndy'] += 9 * q; p['sq'] *= 1 - .06 * q
    def ve(c):
        ga3(c, T, bc=bc, mo=mo, look=(-.6, .7), dau=dau, nghieng=-.10, mao=.3); V.buc(c, XG, YB, 250, HB); ban(c)
        if bien_so: bang_so(c, 606, tr(1560, 1215, bien_so[1]), 250, bien_so[0], 1, .08 + .05 * math.sin(T * 9) * math.exp(-3 * max(0, t - 2.2)))
        G(c, XG, YG - nhay, SG, T, p, m0, l0, song=nhay <= 0); lanh(c, XG, 1235, 225, T, 5) if m0 != 'ngai' else None
        if xem_: xem_(c)
        else: xem(c, T, 'to_mo', 'to_mo')
        if t < t_dg: V.giot_mieng(c, bx + 26, by + 26, 13 + 14 * kep(t / t_dg))
        elif t < cham_: V.giot_mieng(c, tr(bx + 26, hx, roi), tr(by + 26, hy, roi), 27)
        elif t < cham_ + .42:
            q = (t - cham_) / .42
            for i in range(9): a = -PI * .06 - i * PI * .88 / 8; d = 150 * (1 - (1 - q) ** 2); _el(c, hx + d * math.cos(a), hy + d * .7 * math.sin(a) + 150 * q * q, 11 * (1 - .5 * q), 13 * (1 - .5 * q)); c.set_source_rgba(.55, .84, 1, .95); c.fill_preserve(); to(c, '#2f6f9c'); c.set_line_width(3); c.stroke()
    F, S, Z = CAM1
    return ra(T, cam_(F, S, Z + z, rung), ve, BONG, chu, tc=175, vt=VT1)


def s1(c, t, dur):
    T = t; k = em((t - 1.70) / .30); nh = 0; p = None; mat = None
    if t >= 2.5:
        u = (t - 2.5) % .5 / .5; nh = 95 * 4 * u * (1 - u); a = kep((t - 2.5) / .12); w = 6 * math.sin(T * 25); p = D.tron(dep(T)[0], D.P(sq=1.05, tay=((-46, -52 + w), (46, -52 - w)), chan=((-20, 8 * (nh > 20)), (20, 8 * (nh > 20))), ndy=-14 * (u > .5)), a); mat = ('cuoi', (0, 0))
    dau = (tr(DAU_TREO[0], -8, k), tr(DAU_TREO[1], 4, k)); so = ('10', bat((t - 2.0) / .22)) if t > 1.98 else None
    def chu(c, cam):
        thoai_sn(c, 'ĐẸP nhất là TUI,\nđúng hông?', "I'm the PRETTIEST, right?", 500, 306, *BC.proj(cam, XG + 20, 1040), T + .3, 0, 2.55, 78)
        la_to(c, '10 ĐIỂM!', '10 POINTS!', 520, 350, 150, T, 2.3, 4.0, '#ffe14d', '#138045', -.03, 54)
    return canh_dau(T, t, so, dau=dau, bc='them' if t < 1.7 else 'thuong', mo=tr(.45, .12, k), nhay=nh, p=p, mat=mat, xem_=(lambda c: xem(c, T, 'cuoi', 'cuoi', pc=D.vo_tay(T / PH), pm=D.vo_tay(T / PH))) if t > 2.4 else None, chu=chu, z=.03 * em(t / 1.7), rung=rg(t, (2.02, 9, .25)))


# ------------------------------------------------------------------ 2. 4–6,5: quấn khăn ăn, gõ đũa
def s2(c, t, dur):
    T = 4 + t; cam = cam_((tr(662, 672, t / 2.5), 1165), (540, 1195), 1.50 + .03 * t, rg(t, (.25, 6, .2))); y = bat((t - .25) / .22) if t > .25 else 0; ch = bat((t - .75) / .22) if t > .75 else 0; go = abs(math.sin((t - 1.0) * 2 * PI)) if t > 1.0 else 0; u = (t % .5) / .5; nh = 95 * 4 * u * (1 - u)
    def ve(c):
        ga3(c, T, bc='them', mo=.18 + .32 * abs(math.sin(T * 2 * PI)) * (t > .6), look=(-.75, .3), dau=(-14 * em((t - .9) / .4), 6 * math.sin(T * 2 * PI)), mao=.45, yem=y, phinh=.4 * em(t / .5))
        V.buc(c, XG, YB, 250, HB); ban(c)
        if ch > 0: chen(c, 640, tr(1560, 1352, ch), 78)
        if ch > 0: dua(c, 800, tr(1560, 1262, ch), 628, tr(1560, 1330, ch) - 40 * go, 14, 24)
        G(c, XG, YG - nh, SG, T, D.P(sq=1.05, tay=((-46, -52), (46, -52)), rot=.05 * math.sin(T * 6)), 'cuoi', song=False); bui_(c, 640, 1340, (t % .5), .25, 12, 3, .2) if t > 1 else None
    return ra(T, cam, ve, BONG[:1] + BONG[3:], lambda c, cam: thoai_sn(c, 'Nhìn NGON quá!', 'Looks DELICIOUS!', 520, 300, *BC.proj(cam, 700, 960), T, 4.45, 6.5, 84))


# ------------------------------------------------------------------ 3. 6,5–9,5: cận Gạo, đũa chọc má, hiểu ra
def s3(c, t, dur):
    T = 6.5 + t; x, y = XG, YG; v = em((t - .28) / .35); g1 = sum(math.exp(-((t - q) / .07) ** 2) for q in (.75, 1.0)); tinh = t > 1.25; so = t > 1.5; run = 5 * math.sin(T * 60) * so
    z = tr(1.95, 2.18, em((t - 1.2) / .5)); cam = cam_((x + 30, 1262), (540, 1120), z, rg(t, (.75, 5, .15), (1.0, 5, .15), (1.5, 14, .35)))
    if not tinh: u = (t % .5) / .5; nh = 40 * 4 * u * (1 - u) * (t < .75); p = D.P(sq=1.03, dx=-7 * g1, rot=-.10 * g1 + .05 * math.sin(T * 6), tay=((-46, -46), (46, -46) if t < .7 else (46, -20))); bc, lk = 'cuoi', (0, 0)
    elif not so: nh = 0; p = D.P(tay=((-40, 24), (40, 24)), sq=1.0); bc, lk = 'to_mo', (.95, .1)
    else: nh = 0; p = D.P(tay=((-44, -26), (40, -26)), sq=1.08 - .05 * em((t - 1.5) / .3), ndy=-16 * math.exp(-5 * (t - 1.5)), rot=.02 * math.sin(T * 45)); bc, lk = 'hoang', (.8 if t < 1.95 else 0, .05)
    def ve(c):
        V.buc(c, XG, YB, 250, HB); G(c, x + run, y - nh, SG, T, p, bc, lk, song=tinh and not so, giat=t - 1.25)
        ex = tr(760, x + 118 - 16 * g1, v); dua(c, ex + 300, 1236, ex, 1312, tr(8, 40, em((t - 1.55) / .4)), 21, False)
        if so: [V.giot_mieng(c, x + sd * 128, 1150 + 26 * i + 60 * ((T * 1.5 + i * .5) % 1), 11) for i, sd in enumerate((-1, 1))]
        if .75 < t < 1.2: [lap(c, x + 112 + 60 * math.cos(a), 1300 + 60 * math.sin(a), 20 * (1 - (t - .75) / .45)) for a in (-2.2, -.9, .6)]
    return ra(T, cam, ve, BONG[:1], bien='khong', chu=lambda c, cam: thoai_sn(c, '10 điểm là…\nBỊ ĂN?!', '10 points means… GET EATEN?!', 520, 330, *BC.proj(cam, x, 1060), T, 8.0, 9.5, 88))


# ------------------------------------------------------------------ 4. 9,5–13: gắp tới miệng, làm mặt xấu, gà GỚM
def s4(c, t, dur):
    T = 9.5 + t; keo = em(t / 1.3); x0 = tr(XG, 405, keo); tx, tm, tq = 1.5, 2.0, 2.5      # xấu, chấm 0, quăng đũa
    nem = em((t - tq) / .28); X = tr(x0, XG, bat((t - tq) / .4, 1.2) if t > tq else 0); Yg = tr(YG, YG - 92, keo * (1 - nem)) - 70 * math.sin(PI * nem); cam = cam_((tr(550, 565, keo), 1200), (540, 1140), 1.20, rg(t, (tx, 17, .35), (tm, 10, .25), (tq, 14, .3)))
    so_ = t > tx + .22; lui = em((t - tx - .25) / .25); d2 = em((t - tq) / .2)
    dau = (tr(tr(-20, 6, keo), 10 + 34 * d2, lui), tr(tr(20, 2, keo), -10, lui)); mo = tr(.25, .95, keo) if not so_ else .25 + .5 * d2; lat = abs(math.cos(PI * kep((t - tm) / .25)))
    def ve(c):
        ga3(c, T, bc='them' if not so_ else 'hoang' if t < tm else 'gian', mo=mo, look=(-.8, .4), dau=dau, nghieng=-.12 * (1 - lui) + .16 * lui, mao=.4 + .6 * lui, yem=1, canh=.8 * d2, huong=tr(-1, -.55, d2)); V.buc(c, XG, YB, 250, HB); ban(c); chen(c, 660, 1366, 66)
        bang_so(c, 868, 1205, tr(190, 235, em((t - tm) / .2)), '10' if t < tm + .125 else '0', lat, .12)
        def d_(phia):
            if t < tq: mot_dua(c, 745, 1325 + 12 * phia, X + (-70 if phia < 0 else -40), Yg - (100 if t < tx else 62) + 27 * phia, 23, phia > 0)
        d_(-1)
        if t <= tx: G(c, X, Yg, SG, T, D.P(tay=((-52, -30 + 6 * math.sin(T * 30)), (48, 10 - 6 * math.sin(T * 30))), chan=((-18, 6 * math.sin(T * 28)), (18, -6 * math.sin(T * 28))), rot=-.08), 'hoang', (.9, 0), song=False)
        else: xau(c, 'gao', X, Yg, SG, T, 0, kep((t - tx) / .2))
        d_(1)
        if t >= tq:
            for i in range(2): u = t - tq; c.save(); c.translate(620 - (120 + 160 * i) * u, 1300 - 1150 * u + 900 * u * u); c.rotate(2 + 11 * u * (1 if i else -1)); rrect(c, -9, -120, 18, 240, 8); tv(c, '#b4552a', 5); c.restore()
        xem(c, T, 'hoang' if t < tq else 'cuoi', 'hoang' if t < tq else 'cuoi', xc=196)
    def chu(c, cam):
        la_to(c, 'GỚM!', 'EWW!', 640, 330, 190, T, 9.5 + tm + .05, 13, '#d8f26a', '#3c5a14', .05, 62, en_dy=26)
    return ra(T, cam, ve, BONG, chu, tc=175, vt=(452, 742))


# ------------------------------------------------------------------ 5. 13–16: thử lại: đẹp thì chồm, xấu thì lùi
def cuc(kieu, x, y, s, c, T, k=1.0, dang=0, loai='gao'):
    """Vẽ một bạn ở trạng thái 'dep' hay 'xau'."""
    if kieu == 'dep':
        p, m, l = dep(T, dang); p = dict(p); p['ndy'] -= 12 * (1 - kep(k)); p['sq'] *= 1 + .10 * (1 - kep(k))
        (G if loai == 'gao' else CP if loai == 'caphe' else M)(c, x, y, s, T, p, m, l); lanh(c, x, y - .66 * s, .78 * s, T, 5, s / 292)
    else: xau(c, loai, x, y, s, T, dang, k)


def s5(c, t, dur):
    T = 13 + t; q5 = em((t - 2.2) / .4); cam = cam_((tr(556, 372, q5), tr(1190, 1232, q5)), (540, tr(1150, 1180, q5)), tr(1.28, 1.72, q5) + .02 * t, rg(t, (.95, 9, .2), (1.55, 11, .22)))
    v = bat((t - .75) / .22, 1.4) if t > .75 else 0; lui = bat((t - 1.55) / .2, 1.2) if t > 1.55 else 0; an = em((t - 2.2) / .3)
    dau = (tr(tr(30, -128, v), 44, lui), tr(tr(0, 8, v), 6 + 50 * an, lui))
    def ve(c):
        ga3(c, T, bc='gian' if t < .6 else 'them' if t < 1.55 else 'hoang', mo=(.9 if .85 < t < 1.55 else .12), look=(-.8, .2), dau=dau, huong=-1 if t > .6 else -.3, nghieng=.12 if t > 1.55 else 0, mao=.35 + .65 * (t > 1.55), yem=1); V.buc(c, XG, YB, 250, HB); ban(c)
        if t < .5: xau(c, 'gao', XG, YG, SG, T, 0)
        elif t < 1.5: cuc('dep', XG, YG, SG, c, T, (t - .5) / .15, 0)
        elif t < 2.25: xau(c, 'gao', XG, YG, SG, T, 1, kep((t - 1.5) / .16))
        else: G(c, XG, YG, SG, T, D.P(tay=((-46, 24), (30, -34)), rot=-.07, nrot=.05), 'ranh', (.9, 0) if t < 2.55 else (0, 0), giat=t - 2.25)
        xem(c, T, 'to_mo', 'to_mo', xc=196 if t < 2.2 else tr(196, 150, q5))
    return ra(T, cam, ve, BONG, bien='khong', chu=lambda c, cam: thoai_sn(c, 'Sợ mặt XẤU hả?', 'Scared of UGLY?', 500, 330, *BC.proj(cam, XG + 20, 1070), T, 15.25, 16.97, 96) if t > 1.95 else None)


# ------------------------------------------------------------------ 6. 16–21: trò chơi ĐẸP! / XẤU! kéo cổ gà ra vào
TRO = [(0, 'dep', 0), (1, 'xau', 0), (2, 'dep', 1), (3, 'xau', 2)]
def s6(c, t, dur):
    T = 17 + t; i = max(j for j, q in enumerate(TRO) if q[0] <= t + 1e-6); t0, kieu, dg = TRO[i]; u = t - t0; q = bat(u / .24, 2.0); a, b = (44, 6), DAU_TREO; X = lambda k: b if k == 'dep' else a; cu = X(TRO[i - 1][1]) if i else a; moi = X(kieu); dau = (tr(cu[0], moi[0], q), tr(cu[1], moi[1], q) - 26 * math.sin(PI * kep(u / .24)))
    cam = cam_((505, 1215), (540, 1150), 1.12 + .02 * bat(u / .1) * math.exp(-4 * u), rg(t, *((q0 + .16, 8, .18) for q0, _, _ in TRO)))
    def ve(c):
        ga3(c, T, bc='them' if kieu == 'dep' else 'hoang', mo=.95 if kieu == 'dep' and u > .1 else .3, look=(-.7, .5), dau=dau, nghieng=-.12 if kieu == 'dep' else .14, mao=.35 if kieu == 'dep' else 1, yem=1, canh=0 if kieu == 'dep' else .55 * math.exp(-3 * u)); V.buc(c, XG, YB, 250, HB); ban(c)
        cuc(kieu, XG, YG, SG, c, T, u / .15, dg)
        P_ = D.lac(T / PH) if t > 1.9 else D.nhun(T / PH, .7); xem(c, T, 'cuoi', 'cuoi', pc=P_, pm=P_)
    return ra(T, cam, ve, BONG, tc=175, nhay=max(0, 1 - u / .5), vt=(391, 612), bien=(kieu, u), sau=lambda im, cam: CQ.vach_toc(im, .35 * math.exp(-6 * u), (540, 1050), 620, (1, 1, .9), t=T) if u < .3 else im, chu=lambda c, cam: chu_bien(c, cam, kieu, u, 391, 612))


def chu_bien(c, cam, kieu, u, x=391, y=742):
    """Ghi hộp chữ của biển để máy kiểm tra tự động đọc được."""
    a, b = BC.proj(cam, x - 300, y - 60); d, e = BC.proj(cam, x + 300, y + 60)
    if u > .2: ghi_hop_chu(c, a, b, d, e, BIEN[kieu][0], '#ffffff', BIEN[kieu][3][1], 'bien')


# ------------------------------------------------------------------ 7. 21–24,5: ba bạn, cổ gà chạy vòng
X7 = {'gao': (100, 1520, 270), 'caphe': (690, 1520, 262), 'muoi': (392, 1625, 215)}
DUONG7 = [(391, 1262), (391, 1120), (330, 985), (215, 1010), (268, 1150), (400, 1140), (520, 985), (590, 1040), (560, 1210), (450, 1290), (330, 1270), (250, 1180), (300, 1060), (400, 1010), (470, 1090), (400, 1190)]
MOC7 = [(0, 1.6), (.0, 3.0), (.75, 7.0), (1.5, 9.6), (2.25, 11.2), (2.95, 14.8)]
def s7(c, t, dur):
    T = 21 + t; u = 1.6
    for (a, x), (b, y) in zip(MOC7, MOC7[1:]):
        if t >= b: u = tr(x, y, bat((t - b) / .45, 1.0))
    ai = 'gao' if t < .75 else 'caphe' if t < 1.5 else 'muoi' if t < 2.25 else 'gao' if t < 2.95 else None; tu = t - (0 if t < .75 else .75 if t < 1.5 else 1.5 if t < 2.25 else 2.25 if t < 2.95 else 2.95)
    s = 186; x, y = 391, 1500; q = duong_toi(DUONG7, u); L = [((a - x) * 100 / s, (b - y) * 100 / s) for a, b in q]; hu = kep((q[-1][0] - q[-2][0]) / 26, -1, 1); hu = hu if abs(hu) > .4 else (.6 if hu > 0 else -.6)
    cam = cam_((391, 1225), (540, 1160), 1.17, rg(t, (.0, 8, .2), (.75, 8, .2), (1.5, 8, .2), (2.25, 8, .2), (2.95, 14, .3)))
    def ve(c):
        ban(c, x=391, w=300); V.den_roi(c, X7[ai][0], X7[ai][1], 150, .55, X7[ai][0], 640) if ai else None
        for loai in ('gao', 'caphe'):
            a, b, s_ = X7[loai]
            if ai == loai: cuc('dep', a, b, s_, c, T, tu / .15, 0 if loai == 'gao' and t < 1 else 2 if loai == 'gao' else 1, loai)
            else: xau(c, loai, a, b, s_, T, {'gao': 0, 'caphe': 1}[loai] if ai else 2 - (loai == 'caphe'), 1)
        ve_ga7(c, T, L, hu, 'them' if ai else 'chong', x, y, s, .9 if ai and tu > .15 else .3)
        a, b, s_ = X7['muoi']
        if ai == 'muoi': cuc('dep', a, b, s_, c, T, tu / .15, 1, 'muoi')
        else: xau(c, 'muoi', a, b, s_, T, 0, 1)
    return ra(T, cam, ve, [bn(*X7['gao']), bn(*X7['caphe']), bn(*X7['muoi']), (391, 1594, 160, 17, .5)], tc=165, bien=('dep' if ai else 'xau', tu), chu=lambda c, cam: thoai_sn(c, 'Rồi ĂN ai đây?!', 'So… WHO do I eat?!', 520, 330, *BC.proj(cam, 391, 900), T, 22.55, 24.45, 84), vt=(391, 712), sau=lambda im, cam: V.toi(im, *BC.proj(cam, X7[ai][0], X7[ai][1] - 170), 330, .42) if ai else im)


def ve_ga7(c, T, L, hu, bc, x, y, s, mo):
    """Gà sau bàn, cổ chạy vòng phía trước bàn: vẽ thân, bàn, rồi cổ và đầu."""
    V.ga(c, x, y, s, T, bc=bc, mo=mo, look=(.5 * (1 if hu > 0 else -1), .4), huong=hu, no=1, kinh=None, yem=1, mao=.5, duong=L, duoi=False)


# ------------------------------------------------------------------ 8. 24,5–27: cổ thắt NƠ, im, đổ RẦM
def s8(c, t, dur):
    T = 24.5 + t; td = 1.39; k = bat(t / .22, 2.2); do = kep((t - td) / .36) ** 1.5; hit = t - td - .36; cam = cam_((391, tr(1090, 1170, em((t - td) / .3))), (540, 1150), 1.20 + .05 * em(t / 1.4), rg(t, (0, 14, .25), (td + .36, 34, .6)))
    lac_ = (.07 + .13 * kep((t - .8) / .5)) * math.sin(max(0, t - .5) * 9) * kep((t - .5) / .4)
    def ve(c):
        xs = {'gao': (90, 1530, 262), 'caphe': (700, 1530, 255)}
        for l, f in (('gao', G), ('caphe', CP)): f(c, *xs[l], T, None if hit < 0 else D.P(sq=.86, tay=((-40, -44), (40, -44))), 'to_mo' if t < td else 'hoang', (.8 if l == 'gao' else -.8, -.5), giat=t if t < 1 else None)
        if hit > .05: chan_ga(c, 391, 1510 + 120 * (1 - em((hit - .05) / .2)), T)
        if do <= 0: c.save(); c.translate(391, 1560); c.rotate(lac_); c.translate(-391, -1560); no_ga(c, T, 391, 1500, 205, 'hoang' if t < .55 else 'chong', .25, .16 * math.sin(T * 6) * (t > .5), k); c.restore()
        ban(c, x=391, w=300, sap=1.0 if hit > 0 else 0.0)
        if 0 < do and hit < 0: c.save(); c.translate(391 + 60 * do, 1560 + 190 * do); c.rotate(-.98 * do); c.scale(1 + .45 * do, 1 + .45 * do); c.translate(-391, -1560); no_ga(c, T, 391, 1500, 205, 'chong', .7, .2, 1); c.restore()
        bui_(c, 300, 1560, hit, 0, 100, 5, .45, (.96, .88, .74)); bui_(c, 480, 1570, hit, .0, 92, 8, .45, (1, .95, .86)); mv = em((hit + .25) / .3) if hit > -.25 else 0; M(c, tr(392, 566, mv), 1650 - 90 * math.sin(PI * mv), 200, T, None, 'to_mo' if t < td else 'hoang', (0, -.8), giat=hit if hit > 0 else None)
        if t > .5 and hit < -.3: [lap(c, 391 + 165 * math.cos(T * 5 + i * PI / 2), 700 + 34 * math.sin(T * 5 + i * PI / 2), 26, 1, '#ffe14d') for i in range(4)]
    def chu(c, cam):
        la_to(c, 'THẮT NƠ!', 'BOW-TIED!', 496, 300, 146, T, 24.62, 25.9, '#ffffff', '#c4206a', -.03, 54); la_to(c, 'RẦM!', 'CRASH!', 510, 330, 200, T, 24.5 + td + .36, 27, '#ffe14d', '#a3182a', .04, 62, en_dy=30)
    return ra(T, cam, ve, [bn(90, 1530, 262), bn(700, 1530, 255), bn(392, 1650, 200)], chu, bien='khong')


# ------------------------------------------------------------------ 9. 27–29: thoát rồi!
def s9(c, t, dur):
    T = 27 + t; u = (t % .5) / .5; h = 70 * 4 * u * (1 - u); cam = cam_((tr(430, 400, t / 2), 1300), (540, 1130), 1.30 + .03 * t)
    def ve(c):
        chan_ga(c, 640, 1500, T); ban(c, x=640, w=276, sap=1); [_el(c, 560 + 60 * i, 1180 + 170 * ((t * .5 + i * .27) % 1), 14, 6) or (to(c, '#d9792c', .9), c.fill()) for i in range(4)]
        w = 6 * math.sin(T * 24); pg = D.P(h=h, tay=((-58, -20 + w), (58, -20 - w)), sq=1.03, ndy=-12 * (u > .5)); CP(c, 118, 1560, 236, T, D.P(h=h * .7, tay=((-40, -46), (52, -14)), rot=.08), 'cuoi', song=False); M(c, 430, 1580, 212, T, D.P(h=h * .8, tay=((-52, -14), (40, -46)), rot=-.08), 'cuoi', song=False); G(c, 272, 1530, 285, T, pg, 'cuoi', song=False)
    return ra(T, cam, ve, [bn(272, 1530, 285), bn(118, 1560, 236), bn(430, 1580, 212)], bien='khong', tc=165, chu=lambda c, cam: thoai_sn(c, 'THOÁT rồi!', "We're SAFE!", 500, 340, *BC.proj(cam, 272, 1080), T, 27.12, 29, 96))


# ------------------------------------------------------------------ 10. 29–32: quen thói cũ, nối về khung đầu
def s10(c, t, dur):
    T = 29 + t; leo = em((t - .25) / .35); dg = em((t - 1.75) / .22); len_ = em((t - 1.35) / .6); vuon = em((t - 2.2) / .5); dy = 1.0 - em((t - 2.05) / .25)
    p = D.tron(D.P(tay=((-46, 22), (30, -34)), rot=.05), dep(T)[0], dg); mat = (('ranh', (.6, 0)) if t < .9 else ('to_mo', (.3, -.6))) if dg < .5 else dep(T)[1:]
    x, y = tr(150, XG, leo), tr(1560, YG, leo) - 80 * math.sin(PI * leo); s = SR; D_ = [(0, -128), (0, -180), (-44, -232), (-104, -252), (-120, -206), (-70, -184), (0, -205), (70, -184), (120, -206), (104, -252), (44, -236), (0, -240), (tr(0, -70, vuon), tr(-280, -330, vuon)), (tr(0, DAU_TREO[0] - 8, vuon), tr(-320, -238 + DAU_TREO[1], vuon))]
    yr = tr(1900, YR, len_); bx, by = XR + (D_[-1][0] - 88) * s / 100, yr + (D_[-1][1] + 26) * s / 100
    F, S, Z = CAM1; cam = cam_(F, S, tr(1.24, Z, em((t - 1.2) / .8)), rg(t, (2.62, 8, .2)))
    def ve(c):
        (c.save(), c.rectangle(-400, 0, 1900, 1575), c.clip(), chan_ga(c, XR, 1500 + 200 * em((t - 1.0) / .35), T), c.restore()) if t < 1.35 else None
        if len_ > 0:
            c.save(); c.rectangle(-400, 0, 1900, 1592); c.clip(); V.ga(c, XR, yr, s, T, bc='them' if t > 1.9 else 'chong', mo=.2 + .3 * vuon, look=(-.6, .6), huong=-1, no=1, kinh=None, yem=1, mao=.3, duong=D_, nghieng=-.10 * vuon); c.translate(XR, yr - 2.10 * s); c.scale(s / 100, s / 100); _el(c, 0, 0, 25, 31); tv(c, '#f5b845', 4); c.restore()
        V.buc(c, XG, YB, 250, HB); ban(c, sap=dy) if dy > .02 else ban(c)
        [bui_(c, XR + dx_, 1585, t, t_, 66, sd_, .62, (.96, .88, .74)) for dx_, t_, sd_ in ((-110, 1.28, 3), (110, 1.30, 7), (0, 1.42, 11), (-120, 1.55, 5), (120, 1.60, 9))]
        if t > 2.62: bang_so(c, 600, tr(1560, 1215, bat((t - 2.62) / .2)), 250, '10', 1, .08)
        G(c, x, y, tr(285, SG, leo), T, p, *mat, song=leo >= 1); lanh(c, XG, 1235, 225, T, 5) if dg > .5 else None
        cb = 'cuoi' if t < .8 else 'ngai' if t < 1.7 else 'hoang'; xem(c, T, cb, cb, (.7, -.5) if t < 1.7 else (.9, -.8), (-.6, -.6) if t < 1.7 else (.6, -.9), gc=t - .8 if t < 1.7 else t - 1.7, gm=t - .9 if t < 1.7 else t - 1.75)
        if t > 2.55: V.giot_mieng(c, bx + 26, by + 26, 6 + 8 * kep((t - 2.55) / .45))
    return ra(T, cam, ve, BONG, tc=175, vt=VT1, chu=lambda c, cam: thoai_sn(c, 'Nhưng mà…', 'But still…', 470, 320, *BC.proj(cam, XG + 10, 1040), T, 29.75, 31.85, 92))


SCENES = [(s1, 4.0), (s2, 2.5), (s3, 3.0), (s4, 3.5), (s5, 4.0), (s6, 4.0), (s7, 3.5), (s8, 2.5), (s9, 2.0), (s10, 3.0)]
MOC, _t = {}, 0.0
for _f, _d in SCENES: MOC[_f.__name__] = (_t, _d); _t += _d
assert abs(_t - 32) < 1e-6
