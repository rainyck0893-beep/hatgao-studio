"""Clip mẫu Lớp cách quay 24/12: 'Trộm xoài' 14 giây, 120 BPM. MOI=False quay kiểu Tập 8–12 (ngang tầm mắt, trôi chậm, cắt thẳng), MOI=True dùng cach_quay.
Cùng truyện, cùng diễn, cùng chữ, cùng tiếng. Chạy qua mau_cu.py / mau_moi.py (render_song_song nhận tên mô-đun).
0 rình trái xoài cuối | 1,5 Hạt Gạo núp | 2,5 rón rén né cành khô | 4,5 đứng dưới gốc ra oai | 5,5 trái xoài | 6 giẫm RẮC | 7 đấu mắt | 9 nhảy | 10 ẦM | 10,5 chụp được… chiếc lá | 12 Hạt Nếp đang nhai"""
import math, cv2, numpy as np, cairocffi as cairo
import boi_canh as BC, dieu_nhay as D, nang_cap as NC, cach_quay as CQ
from core import lerp, rgb
from fx import pop_text, dust, zzz
from dao_cu import cay_xoai, trai_xoai, la_roi, sao_choang
from nang_cap import hau_ky, cham, ve_chu_len, phu_de, nep2, _el
cv2.setNumThreads(1)
HN, SUN = BC.THONG_TIN['vuon_xoai']['huong_nang'], BC.THONG_TIN['vuon_xoai']['mat_troi']
BC.chuan_moi(); NC.bat_hinh_moi(HN)
DAI = 14.0; TX, TY = 560, 1330; XX, XY = 754, 861; S, SN = 200, 205; NX, NY = 905, 1625; HG = 1.9 * S
em, kep = CQ.em, CQ.kep
P = D.P
DOI = [(9.0, 0.0), (9.22, .30), (9.42, .62), (9.86, .72), (10.0, 1.0)]        # giây phim → phần cú nhảy: lấy đà, phóng, CHẬM ở đỉnh, vồ


def buoc(t):                       # rón rén 2,5–4,5: mỗi phách một bước, khựng giữa hai bước
    b = (t - 2.5) / .5; n = math.floor(b); return kep((n + em((b - n) / .45)) / 4), n, em((b - n) / .45)


def gao(T, moi):
    """(x, y chân, tư thế, mặt, liếc, nhắm) của Hạt Gạo."""
    th = .012 * math.sin(T * 5)
    if T < 2.5: return 175, 1600, P(sq=.90 + th, dy=6, rot=.10, tay=((-34, 30), (38, 4)), chan=((-20, 0), (20, 0))), 'ranh' if T > 1.9 else 'thich', (.9, -.5) if T < 1.9 else (.1, 0), 0
    if T < 4.5:
        k, n, q = buoc(T); L = 1 if n % 2 else -1; nh = math.sin(q * math.pi)
        return lerp(175, 600, k), 1600, P(sq=1 - .10 * (1 - nh), dy=8 * (1 - nh), h=16 * nh, rot=.10 + .06 * L * nh, tay=((-44, -30 - 8 * nh), (44, -30 + 8 * nh)), chan=((-18, -22 * nh * (L < 0)), (18, -22 * nh * (L > 0)))), 'lo' if q < .5 else 'ranh', (.9, .2), 0
    if T < 6.25: return 600, 1600, P(sq=1.03 + th, rot=-.04, tay=((-34, 28), (34, 28)), chan=((-20, 0), (20, 0))), 'tu_hao', (.6, -1), 0
    if T < 9.0:
        u = T - 6.25; e = math.exp(-6 * u); r = .9 * math.sin(T * 47) * (.4 + .6 * e); return 600, 1600, P(dx=r, sq=1 + .16 * e, h=26 * math.sin(kep(u / .22) * math.pi), rot=.03, tay=((-50, -20), (50, -20)), chan=((-20, 0), (20, 0))), 'hoang', (0, 0) if T < 6.9 else (.9, .25), 0
    if T < 10.0:
        q = CQ.doi_toc(T, DOI) if moi else (T - 9.0); lay = em(q / .3) * (1 - em((q - .3) / .06)); f = kep((q - .30) / .70); s = math.sin(f * math.pi * .62) / math.sin(math.pi * .62) if f < .8 else 1
        return lerp(600, 700, f), 1600, P(sq=1 - .30 * lay + .16 * (f > 0) * (1 - f), dy=20 * lay, h=max(0, math.sin(min(1, f * 1.25) * math.pi / 2)) * 168, rot=.20 * f, tay=((-40, 26 * (1 - f)), (lerp(46, 60, f), lerp(10, -66, em(f * 1.3)))), chan=((-24, 6 * f), (20, 14 * f))), 'nham' if q < .3 else 'thich', (.4, -1), 0
    if T < 12.3:                    # ôm thân cây, tay giơ chiếc lá
        e = math.exp(-4 * (T - 10.2)) if T > 10.2 else 1; u = T - 11.5; g = .05 * math.sin(T * 6) * e
        return TX - 18, 1330 + (10 * em((T - 11.4) / .8)), P(sq=1 + th, rot=-.16 + g, tay=((30, 22), (-62, -40 + 3 * math.sin(T * 6))), chan=((22, -8), (30, 4))), 'tu_hao' if T < 11.35 else 'to_mo' if T < 11.8 else 'hoang', (0, 0) if T < 11.35 else (-.9, -.5), 0
    return TX - 18, 1340, P(rot=-.16, tay=((30, 22), (-62, -30)), chan=((22, -8), (30, 4))), 'hoang', (.8, .6), 0


def ve_nep(c, T):
    """Hạt Nếp ngủ dưới gốc; 7,5 hé mắt; 12 trở đi vẫn 'ngủ' mà nhai xoài."""
    q = .5 + .5 * math.sin(T * 2 * math.pi / 1.5); an = T >= 10.5; mo = em((T - 7.62) / .12) * (1 - em((T - 9.9) / .1)); nhai = .05 * math.sin(T * 2 * math.pi / .25) if T > 12.0 and T < 13.25 else 0
    c.save(); c.translate(NX, NY - 88); nep2(c, 0, 0, SN, 'nghi' if mo > .1 else 'thich' if an else 'vui', (-.9, -.35) if mo > .1 else (0, 0), 1 - .82 * mo if T < 13.25 or T > 13.62 else .25, squash=1 + .04 * (q - .5) + nhai, rot=-1.05 if not an else -.42, t=T * .4, tay_t=(.15, 0) if an else (0, 0), tay_p=(.1, 0) if an else (0, 0)); c.restore()
    if not an and mo < .1:                                                     # bong bóng ngủ
        r = SN * (.06 + .10 * q); x, y = NX - 6, NY - 112; c.arc(x, y - r, r, 0, 7); c.set_source_rgba(.75, .92, 1, .65); c.fill_preserve(); c.set_source_rgba(.35, .55, .75, .95); c.set_line_width(3); c.stroke(); zzz(c, NX - 60, NY - 190, T, .9)
    if an: c.save(); c.translate(NX - 92, NY - 56); c.scale(-1, 1); trai_xoai(c, 0, 0, 1.15, .25, 1.0); c.restore()
    if an and nhai:
        for i in range(5): a = (T * 1.7 + i * .2) % 1; c.arc(NX - 70 - 60 * a * (.4 + .3 * i), NY - 100 - 90 * a + 170 * a * a, 7 - 3 * a, 0, 7); c.set_source_rgba(1, .80, .15, 1 - a); c.fill()


def canh_khong(c, T): pass


def ve_canh(T, cam, moi, co_gao=True, s_nhan=1.0, doi=(0, 0)):
    """Vẽ cảnh ngang (chưa có chữ). s_nhan: hệ số cỡ Hạt Gạo khi máy chóng mặt; doi: dời Hạt Gạo (góc thấp thì đứng sát chân trời)."""
    x, y, p, bc, look, chop = gao(T, moi); x, y = x + doi[0], y + doi[1]; s = S * s_nhan; lac = 0.0
    if T > 10.0: lac = .05 * math.exp(-(T - 10) * 2.4) * math.sin((T - 10) * 24)
    if not chop and bc not in ('hoang', 'tu_hao') and (T * 1.0 + .3) % 2.3 < .10: chop = 1
    if s_nhan != 1: y = (y - .75 * S) + .75 * s
    q = D.theo_da(lambda a: gao(a, moi)[:3], T) if s_nhan == 1 and not 10 <= T < 10.6 else p
    def nv(c):
        cay_xoai(c, TX, TY, T, lac, (1 if T < 10.0 else 0, 0), ve_co=True, huong=HN)
        for (a, b, r) in ((470, 1640, -.12), (668, 1612, .10)):              # cành khô
            c.save(); c.translate(a, b); c.rotate(r); gay = 16 if a == 668 and T > 6.25 else 0
            for sd in (-1, 1): c.move_to(sd * 4, 0); c.line_to(sd * 62, -gay); c.set_source_rgba(.27, .17, .10, 1); c.set_line_width(15); c.set_line_cap(1); c.stroke_preserve(); c.set_source_rgba(.56, .39, .24, 1); c.set_line_width(8); c.stroke()
            c.restore()
        ve_nep(c, T)
        if co_gao and not (10.0 <= T < 10.42):
            D.ve(c, 'gao', x, y, s, q, bc, look, chop, ('non',), T)
            if T >= 10.42:                                                    # chiếc lá trên tay
                hx, hy = D.diem('gao', x, y, s, q, (-64, -50 + 3 * math.sin(T * 6))); c.save(); c.translate(hx, hy); c.rotate(-1.9 + .1 * math.sin(T * 7)); c.move_to(0, 0); c.curve_to(26, -30, 84, -26, 116, 0); c.curve_to(84, 22, 26, 22, 0, 0); c.set_source_rgba(*rgb('#6fb23c')); c.fill_preserve(); c.set_source_rgba(.20, .30, .12, 1); c.set_line_width(4); c.stroke(); c.move_to(4, 0); c.line_to(108, 0); c.set_line_width(2.5); c.stroke(); c.restore()
        la_roi(c, T, 10.0, 330, 900, 830, 22, 8, 2.2)
        if 10.0 <= T < 10.75:                                         # bụi lá che cú chụp
            k = (T - 10.0) / .75
            for lop in (0, 1):
                for i in range(30):
                    h = lambda q: math.sin(i * q + 1.3) * 43758.5 % 1; a = i * 2.39996; d = (130 + 300 * (1 - (1 - k) ** 2.4)) * math.sqrt((i + .5) / 30) * (.85 + .3 * h(12.9)); r = (66 + 52 * h(78.2)) * (1 - .75 * k ** 1.5); px, py = 700 + d * math.cos(a), 960 + d * .85 * math.sin(a)
                    c.arc(px, py, r + (5 if lop == 0 else 0), 0, 7)
                    if lop == 0: c.set_source_rgba(.52, .38, .26, .9 * (1 - k) ** .7)
                    else: g = cairo.RadialGradient(px - r * .3, py - r * .4, r * .1, px, py, r); g.add_color_stop_rgba(0, 1, 1, .95, (1 - k) ** .5); g.add_color_stop_rgba(1, .92, .80, .60, (1 - k) ** .5); c.set_source(g)
                    c.fill()
    h = p['h'] * s / 100; bong = [(NX - 10, NY + 4, 120, 17, .6)] + ([(x + p['dx'], y + 2, 76 * (1 - h / 900), 13, .6 * (1 - h / 700))] if co_gao and T < 10 else [])
    CANH = BC.lay('vuon_xoai', hinh_moi=True); CANH.truoc = []
    img = CANH.ve(T, ve_nhan_vat=nv, bong=bong, huong_nang=HN, co_nv=.75, **cam)
    return cham(hau_ky(img, BC.proj(cam, *SUN), T, tia=0, hat=1.6, am=.12))


# --------------------------------------------------------------------------------------------------- chữ (hai bản như nhau)
def chu(c, T, la_moi=False):
    phu_de(c, 'Trái xoài CUỐI CÙNG!', 'The LAST mango!', T, -.25, 1.45, 330, 66)
    phu_de(c, 'Dễ ợt!', 'Easy!', T, 4.62, 5.45, 262, 80)
    if 6.25 <= T < 6.98: pop_text(c, 'RẮC!', 330, 470, T, 6.25, .48, 140, stroke='#6b3410', bg='#ffd23e')
    if 10.0 <= T < 10.5 and not la_moi: chu_am(c, T)
    phu_de(c, 'Chụp được rồi nè!', 'Got it!', T, 10.75, 11.45, 330, 70); phu_de(c, 'Ủa?!', 'Huh?!', T, 11.6, 12.0, 330, 92)
def chu_am(c, T): pop_text(c, 'ẦM!', 540, 480, T, 10.0, .28, 170, stroke='#6b3410', bg='#ffb52e')


# --------------------------------------------------------------------------------------------------- CÁCH CŨ
def cu(T):
    h = HG; C = BC.co_canh
    MOC = [(0, (XX, XY + 10), (540, 900), 1.7), (1.5, (XX - 10, XY + 200), (540, 900), 1.9),
           *BC.cat(1.5, (0, (XX - 10, XY + 200), (540, 900), 1.9), C(0, 'trung', 175, 1600, h, (430, 1130))), (2.5, *C(0, 'trung', 210, 1600, h, (450, 1130))[1:3], 2.15),
           *BC.cat(2.5, C(0, 'trung', 210, 1600, h, (450, 1130)), (0, (470, 1400), (540, 1110), 1.25)), (4.5, (620, 1400), (540, 1110), 1.3),
           *BC.cat(4.5, (0, (620, 1400), (540, 1110), 1.3), (0, (640, 1270), (540, 1000), 1.2)), (6.0, (640, 1230), (540, 1000), 1.35),
           *BC.cat(6.15, (0, (640, 1230), (540, 1000), 1.35), C(0, 'can', 600, 1600, h)), (7.0, *C(0, 'can', 600, 1600, h)[1:3], C(0, 'can', 600, 1600, h)[3] * 1.05),
           *BC.cat(7.0, C(0, 'can', 600, 1600, h), C(0, 'can', 600, 1600, h)), (7.5, *C(0, 'can', 600, 1600, h)[1:3], 3.0),
           *BC.cat(7.5, C(0, 'can', 600, 1600, h), (0, (NX - 5, NY - 90), (540, 1040), 2.7)), (8.2, (NX - 5, NY - 90), (540, 1040), 2.85),
           *BC.cat(8.2, (0, (NX - 5, NY - 90), (540, 1040), 2.85), (0, (XX, XY), (540, 960), 2.2)), (9.0, (XX, XY), (540, 960), 2.4),
           *BC.cat(9.0, (0, (XX, XY), (540, 960), 2.4), (0, (660, 1260), (540, 1040), 1.25)), (10.0, (690, 1180), (540, 1000), 1.35), (10.5, (690, 1180), (540, 1000), 1.35),
           *BC.cat(10.5, (0, (690, 1180), (540, 1000), 1.35), (0, (470, 1230), (540, 1060), 1.75)), (12.0, (480, 1220), (540, 1060), 1.9),
           *BC.cat(12.0, (0, (480, 1220), (540, 1060), 1.9), (0, (NX - 28, NY - 110), (540, 1060), 2.6)), (14.0, (NX - 28, NY - 110), (540, 1060), 2.8)]
    cam = BC.giu_khung(BC.may(T, MOC, rung=tuple(a + b for a, b in zip(BC.rung(T, 6.25, 12), BC.rung(T, 10.0, 24, .5))), troi=.008), []); return ve_canh(T, cam, False)


# --------------------------------------------------------------------------------------------------- CÁCH MỚI
giu = lambda cam: BC.giu_khung(cam, [])


def m_rinh(T):                      # khán giả là người đang rình: ống nhòm giật từ trái xoài xuống Hạt Nếp
    k = CQ.dap((T - .78) / .20, 1.2) if T > .78 else 0; r = CQ.tay_cam(T, 1.6)
    ham = lambda t: giu(BC.may(0, [(0, (lerp(XX, NX - 30, CQ.dap((t - .78) / .20, 1.2) if t > .78 else 0), lerp(XY + 20, NY - 90, CQ.dap((t - .78) / .20, 1.2) if t > .78 else 0)), (540, 960), 2.0)], rung=CQ.tay_cam(t, 1.6)))
    img = CQ.nhoe(ve_canh(T, ham(T), True, co_gao=False), ham, T); return CQ.lo_nhin(img, 'ong_nhom', 540 + r[0], 960 + r[1], 455)
def m_nup(T):                       # núp sau lá: quay qua vật sát máy
    cam = giu(CQ.may_dap(T, [(1.5, (185, 1420), (470, 1080), 2.5), (1.95, (185, 1400), (490, 1060), 3.0)])); img = ve_canh(T, cam, True)
    return CQ.qua_vat(img, lambda c: CQ.la_gan(c, T, cao=700, lech=-26 * (T - 1.5)), 9)
def m_tren(T):                      # từ trên xuống: vòng nón rón rén né cành khô
    k, n, q = buoc(T); D_ = [(300, 1560), (330, 1240), (600, 1090), (640, 830), (560, 640)]; n = int(kep(n, 0, 3)); a, b = D_[n], D_[n + 1]; x, y = lerp(a[0], b[0], q), lerp(a[1], b[1], q); h = math.atan2(b[1] - a[1], b[0] - a[0]); z = 1 + .10 * k
    img = CQ.nen_tren(x0=120, y0=900 - 40 * k)
    def nv(c):
        c.translate(540, 960); c.scale(z, z); c.translate(-540, -960)
        def than(c, cx, cy, r, L, g):
            c.save(); c.translate(cx, cy); c.rotate(g); [(c.move_to(-L, 0), c.line_to(L, 0), c.set_source_rgba(*m), c.set_line_width(w), c.set_line_cap(1), c.stroke()) for m, w in (((.27, .17, .10, 1), 26), ((.60, .43, .27, 1), 15))]
            c.restore()
        than(c, 430, 1385, 0, 120, -.25); than(c, 820, 1010, 0, 90, .8)
        for (cx, cy, r, rot) in ((760, 470, 128, .5),):                     # Hạt Nếp ngủ ngửa, có bóng
            _el(c, cx + 26, cy + 30, r * 1.0, r * .95); c.set_source_rgba(.18, .10, .08, .34); c.fill(); CQ.nep_tren(c, cx, cy, r, rot, T)
        zzz(c, 850, 330, T, 1.0); nh = math.sin(q * math.pi); r = 118 * (1 + .10 * nh); _el(c, x + 30 + 26 * nh, y + 34 + 30 * nh, r, r * .97); c.set_source_rgba(.18, .10, .08, .36); c.fill()
        CQ.chan_tren(c, x, y, r, h, (1 if n % 2 else -1) * (.35 + .65 * nh)); CQ.non_tren(c, x, y, r, .12 * math.sin(T * 6), (.5 * math.cos(h), .5 * math.sin(h)))
    img = ve_chu_len(img, nv)
    def tan(c):                                                               # vòm lá sát máy ở góc phải trên
        for i in range(26): a = i * .61; d = 90 + 210 * (i % 5) / 4; cx, cy = 1075 + d * math.cos(a) * .9, 40 + d * math.sin(a); c.save(); c.translate(cx, cy); c.rotate(a + .06 * math.sin(T * 1.7 + i)); c.scale(130, 34); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(*rgb(('#2f6b2d', '#4d9438', '#1f4f24')[i % 3])); c.fill()
    return cham(hau_ky(CQ.qua_vat(img, tan, 7), (300, 200), T, tia=0, hat=1.6, am=.12))
def m_chan(T):                      # sát đất: bàn chân rón rén bước qua cành khô
    ham = lambda t: giu(BC.may(0, [(0, (lerp(440, 625, em((t - 3.5) / .90)), 1560), (540, 1240), 3.3)], rung=CQ.tay_cam(t, 1.2))); return CQ.goc_thap(CQ.nhoe(ve_canh(T, ham(T), True), ham, T), .25)
def m_oai(T):                       # sát đất ngước lên, rồi dập ba nấc vào trái xoài
    if T < 5.5:
        cam = BC.may(T, [(4.5, (625, 1190), (540, 1390), 2.05), (5.5, (625, 1190), (540, 1390), 2.12)]); return CQ.nghieng(CQ.goc_thap(ve_canh(T, giu(cam), True, doi=(50, -285)), .40), -4)
    ham = lambda t: giu(CQ.may_dap(t, [(0, (XX, XY), (540, 960), 2.3), (5.52, (XX, XY), (540, 960), 3.2)], .16)); return CQ.nhoe(ve_canh(T, ham(T), True), ham, T)
def m_rac(T):                       # RẮC: chóng mặt, khung nghiêng dần
    k = em((T - 6.25) / .62); yc = 1600 - .75 * S; cam, co = CQ.chong_mat(k, 600, yc, (655, 1066), 2.0, 3.5) if T >= 6.25 else (CQ.chong_mat(0, 600, yc, (655, 1066), 2.0, 3.5)[0], 1.0)
    c2 = dict(cam); r = BC.rung(T, 6.25, 16, .3); c2['rung'] = (cam['rung'][0] + r[0], cam['rung'][1] + r[1]); return CQ.vach_toc(CQ.nghieng(ve_canh(T, giu(c2), True, s_nhan=co * 1.0), 9 * k), em((T - 6.3) / .2) * .9, (645, 1040), 470, t=T)
def m_dau_mat(T):                   # ba ô truyện tranh rơi theo phách
    A = lambda: ve_canh(T, giu(BC.may(0, [(0, (600, 1600 - .80 * S), (540, 960), 4.3)])), True); cb = giu(BC.may(0, [(0, (NX, NY - 92), (540, 960), 1.75)])); B = lambda: CQ.nghieng(ve_canh(T, cb, True), 55, BC.proj(cb, NX + 6, NY - 84))
    C_ = lambda: ve_canh(T, giu(BC.may(0, [(0, (XX + 14 * math.sin((T - 8) * 5), XY), (540, 960), 3.0)])), True, co_gao=False)
    return CQ.chia_o([(7.0, 'trai', A, (540, 955, 1.0)), (7.5, 'phai', B, (540, 960, 1.0)), (8.0, 'duoi', C_, (540, 960, 1.0))], T, 'ngang3', nen=lambda: m_rac(6.99))
def m_nhay(T):                      # nhanh, chậm ở đỉnh, vồ; máy sát đất bám theo
    p = lambda t: (gao(t, True)[0], 1600 - gao(t, True)[2]['h'] * S / 100 - 200)
    cam = giu(BC.may(T, [(9.0, (650, 1330), (540, 1240), 1.45), (9.22, (650, 1330), (540, 1240), 1.45), (9.5, (715, 1215), (540, 960), 1.62), (9.86, (720, 1195), (540, 960), 1.74), (10.0, (725, 1120), (540, 960), 1.45), (10.6, (720, 1130), (540, 960), 1.4)], rung=BC.rung(T, 10.0, 30, .5)))
    img = CQ.goc_thap(ve_canh(T, cam, True), .30); return CQ.vach_toc(img, (em((T - 9.4) / .08) - em((T - 9.92) / .08)) * .8, (600, 900), 430, t=T) if 9.3 < T < 10.0 else ve_chu_len(img, lambda c: chu_am(c, T)) if T >= 10.0 else img
def m_la(T):                        # nhìn chúi xuống anh chàng ôm cây khoe chiếc lá
    cam = giu(CQ.may_dap(T, [(0, (455, 1240), (540, 1080), 1.75), (11.5, (485, 1200), (540, 1040), 2.6)], .12)); return CQ.nghieng(CQ.goc_cao(ve_canh(T, cam, True), .22), 5 * em((T - 11.6) / .15))
def m_nhai(T):                      # khép màn hình nón quanh mặt Hạt Nếp, khựng lại chờ cái nháy mắt
    cam = giu(BC.may(T, [(12.0, (NX - 60, NY - 110), (540, 1040), 2.5), (14, (NX - 60, NY - 110), (540, 1040), 2.6)])); img = ve_canh(T, cam, True); r = lerp(1450, 600, CQ.dap((T - 12.95) / .30, 1.1)) if T < 13.74 else lerp(600, 0, kep((T - 13.74) / .27) ** 1.5); return CQ.khep(img, r, 560, 1000, 'non') if T > 12.95 else img


def moi(T):
    if T < 1.5 - .13: return m_rinh(T)
    if T < 1.5 + .13: return CQ.chuyen('vut', lambda: m_rinh(min(T, 1.5)), lambda: m_nup(max(T, 1.5)), (T - 1.37) / .26, huong='phai')
    if T < 2.5: return m_nup(T)
    if T < 3.5: return m_tren(T)
    if T < 4.5: return m_chan(T)
    if T < 6.0: return m_oai(T)
    if T < 7.0: return m_rac(T)
    if T < 9.0: return m_dau_mat(T)
    if T < 10.28: return m_nhay(T)
    if T < 10.82: return CQ.chuyen('non_lan', lambda: m_nhay(min(T, 10.41)), lambda: m_la(max(T, 10.5)), (T - 10.28) / .54)
    if T < 12.0 - .13: return m_la(T)
    if T < 12.0 + .13: return CQ.chuyen('vut', lambda: m_la(T), lambda: m_nhai(max(T, 12.0)), (T - 11.87) / .26, huong='trai')
    return m_nhai(T)


def canh(T, la_moi): return ve_chu_len((moi if la_moi else cu)(T), lambda c: chu(c, T, la_moi))
