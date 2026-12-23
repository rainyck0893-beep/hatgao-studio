"""Clip mẫu Lớp hình ảnh 23/12: 'Xoài rụng trúng nón' 6,4 giây. Cùng vị trí, cùng tư thế, cùng mốc giây; MOI=False vẽ bằng công cụ cũ (cách làm Tập 11),
MOI=True bật bộ hình mới. Chạy qua mau_truoc.py / mau_sau.py (render_song_song nhận tên mô-đun)."""
import math, cv2, numpy as np
import boi_canh as BC, dieu_nhay as D, nang_cap as NC
from core import ease, lerp, rrect, ghi_hop_chu, H, W
from fx import pop_text, dust
from dao_cu import cay_xoai, trai_xoai, la_roi, sao_choang
from nang_cap import hau_ky, cham, ve_chu_len
from ep08_noel import proj
cv2.setNumThreads(1)
DAI = 6.4; TX, TY = 520, 1310; GX, GY = 440, 1560; NX, NY = 815, 1580; SG, SN = 190, 172
T_RAC, T_ROI, T_BOP, T_CHUP = 3.05, 3.50, 3.75, 4.70; T_NAY = T_BOP + .10; CHOP = 18
HN = BC.THONG_TIN['vuon_xoai']['huong_nang']; SUN = BC.THONG_TIN['vuon_xoai']['mat_troi']
k_ = lambda t, a, b: ease((t - a) / (b - a))


def gao(t):
    """(x, y chân, tư thế) Hạt Gạo ở giây t."""
    b = t / .5
    p = D.nhun(b, .55)
    if t > 1.35: p = D.tron(p, D.P(sq=1.05 + .02 * math.sin(t * 7), dy=-4, rot=.05, tay=((-46, -46 - 5 * math.sin(t * 13)), (50, -50 + 5 * math.sin(t * 13))), chan=((-16, 0), (16, 0))), k_(t, 1.35, 1.6))
    if t > 2.6: p = D.tron(p, D.P(sq=.96, dy=5, rot=.07, tay=((-54, 0), (54, -2)), chan=((-18, 0), (18, 0))), k_(t, 2.6, 2.85))
    if t > T_RAC: p = D.tron(p, D.P(sq=.98, rot=-.03, tay=((-44, 18), (44, 18))), k_(t, T_RAC, T_RAC + .2))
    if t > T_BOP:
        u = t - T_BOP; e = math.exp(-u * 5); p = D.tron(D.P(sq=1 - .36 * e * math.cos(u * 15), dy=22 * e, tay=((-56, -34 + 12 * math.sin(t * 40) * e), (56, -34 - 12 * math.sin(t * 40) * e)), chan=((-24, 0), (24, 0))),
                                               D.P(sq=1 + .018 * math.sin(t * 5.6), rot=.09, tay=((-42, 22), (43, 20)), chan=((-19, 0), (19, 0))), k_(t, 4.75, 5.1))
    return GX, GY, p


def nep(t):
    b = t / .5 + .5; p = D.nhun(b, .4)
    if t > 2.7: p = D.tron(p, D.P(sq=.97, tay=((-54, -6), (54, -6)), rot=-.05), k_(t, 2.7, 2.95) * (1 - k_(t, 3.3, 3.5)))
    if t > 4.1: p = D.tron(p, D.P(sq=.90, dy=9, tay=((-36, -40), (36, -40))), k_(t, 4.1, 4.4))
    if t > T_CHUP: u = t - T_CHUP; e = math.exp(-u * 5); p = D.P(sq=1 - .20 * e * math.cos(u * 14) + .018 * math.sin(t * 5.6 + 1.4), dy=10 * e, tay=((-20, -72), (20, -72)), rot=.05 * math.sin(t * 6.2), chan=((-20, 0), (20, 0)))
    return NX, NY, p


def xoai(t):
    """(x, y, góc) trái xoài sau khi rời cành; None khi còn treo."""
    if t < T_ROI: return None
    dinh = lambda q: D.diem('gao', GX, GY, SG, gao(q)[2], (0, -65 - CHOP))          # chóp nón lúc q: xoài phải CHẠM thật
    if t < T_BOP: u = (t - T_ROI) / (T_BOP - T_ROI); a = dinh(T_BOP - .001); return lerp(464, a[0], u), lerp(867, a[1] - 30, u * u), .3 * u
    if t < T_NAY: a = dinh(t); return a[0], a[1] - 26, .3                              # 3 khung ép dính trên chóp nón
    if t < T_CHUP: u = (t - T_NAY) / (T_CHUP - T_NAY); a = dinh(T_NAY); return lerp(a[0], NX, u), lerp(a[1] - 26, 1322, u) - 330 * 4 * u * (1 - u) * .62, .3 + 6.0 * u
    x, y, p = nep(t); a = D.diem('nep', x, y, SN, p, (0, -72)); return a[0], a[1] - 6, 6.3 + p['rot']


MAT_G = [(0, 'vui', (.75, .05)), (.75, 'thich', (.05, -1)), (2.6, 'ngai', (.85, 0)), (T_RAC, 'to_mo', (.0, -1)), (T_BOP - .02, 'hoang', (0, 0)), (4.35, 'to_mo', (.7, -.7)), (4.95, 'nghi', (.95, -.35)), (5.98, 'ngai', (0, .1))]
MAT_N = [(0, 'vui', (-.8, 0)), (.95, 'to_mo', (-.55, -.8)), (2.05, 'vui', (-.8, 0)), (2.75, 'lo', (-.7, 0)), (3.35, 'to_mo', (-.8, -.7)), (3.80, 'hoang', (-.8, 0)), (4.15, 'to_mo', (-.3, -1)), (T_CHUP, 'thich', (0, -1)), (5.35, 'cuoi', (-.7, 0))]


def mat_cu(t, moc):
    """Cách cũ: đổi biểu cảm tức thì, mắt đảo tròng, chớp hẹn giờ."""
    m = [q for q in moc if q[0] <= t][-1]; return m[1] if m[1] != 'nghi' else 'ngai', m[2], 1.0 if ((t + 1.1) % 2.7) < .11 else 0.0


def canh(t, moi, nhan):
    hg = 1.9 * SG
    CANH = BC.lay('vuon_xoai', hinh_moi=moi); lac = .035 * math.exp(-(t - T_RAC) * 3) * math.sin((t - T_RAC) * 26) if t > T_RAC else 0.0; xo = xoai(t)
    cam = may_(t, moi); pg = D.theo_da(gao, t) if moi else gao(t)[2]; pn = D.theo_da(nep, t) if moi else nep(t)[2]
    if t > T_BOP and t < 4.75: q = math.exp(-(t - T_BOP) * 4); pg['ndy'] += 13 * q; pg['nrot'] += .10 * q * math.sin((t - T_BOP) * 24)
    if moi: mg, mn = NC.dien_mat(t, MAT_G, 0), NC.dien_mat(t, MAT_N, 1); mg, mn = (mg['bieu_cam'], mg['look'], mg['chop']), (mn['bieu_cam'], mn['look'], mn['chop'])
    else: mg, mn = mat_cu(t, MAT_G), mat_cu(t + .0, MAT_N)
    def nv(c):
        cay_xoai(c, TX, TY, t, lac, (1, 0 if xo else 1), **(dict(ve_co=True, huong=HN) if moi else {}))
        la_roi(c, t, T_RAC, 250, 850, 820, 12, 8, 2.4)
        D.ve(c, 'nep', NX, NY, SN, pn, mn[0], mn[1], mn[2], ('khan',), t); D.ve(c, 'gao', GX, GY, SG, pg, mg[0], mg[1], mg[2], ('non',), t)
        if xo: trai_xoai(c, xo[0], xo[1], .95, xo[2])
        if T_BOP < t < 4.45: sao_choang(c, GX, 1235, t, 78, 4)
    def tren(c):
        if T_BOP <= t < T_BOP + .49: pop_text(c, 'BỘP!', *((290, 560) if not moi else (296, 500)), t, T_BOP, .5, 128, stroke='#6b3410', bg='#ffb52e')
        if not nhan: return
        rrect(c, 60, 176, 300, 92, 30); c.set_source_rgba(*((.10, .45, .22) if nhan == 'SAU' else (.35, .35, .38)), .95); c.fill(); c.select_font_face('Montserrat', 0, 1); c.set_font_size(54); w = c.text_extents(nhan)[4]; c.set_source_rgba(1, 1, 1, 1); c.move_to(210 - w / 2, 241); c.show_text(nhan); c.new_path()
        ghi_hop_chu(c, 60, 176, 360, 268, nhan, '#ffffff', '#1a7338' if nhan == 'SAU' else '#595961', 'nhan')
    bong = [(GX + pg['dx'], GY + 2, 74, 13, .6), (NX + pn['dx'], NY + 2, 72, 13, .6)]
    img = CANH.ve(t, ve_nhan_vat=nv, bong=bong, huong_nang=HN, co_nv=.75, **cam)
    img = cham(hau_ky(img, proj(cam, *SUN), t, tia=0 if moi else .12, hat=1.6, am=.12))
    return ve_chu_len(img, tren)


def may_(t, moi):
    hg = 1.9 * SG
    if not moi:
        return BC.giu_khung(BC.may(t, [(0, (610, 1360), (540, 1130), 1.30), (1.3, (600, 1300), (540, 1120), 1.22), (2.6, (600, 1310), (540, 1120), 1.26), (3.4, (590, 1290), (540, 1100), 1.24), (T_BOP + .05, (520, 1370), (540, 1120), 1.55),
                                (4.4, (560, 1370), (540, 1120), 1.45), (4.9, (640, 1360), (540, 1130), 1.32), (6.4, (640, 1360), (540, 1130), 1.36)], rung=BC.rung(t, T_BOP, 20, .4)), [])
    can = BC.co_canh(1.5, 'dac_ta', GX, GY, hg, (540, 1030)); hai = lambda g, z: (g, (630, 1425), (540, 1130), z)
    MOC = [hai(0, 1.50), hai(.75, 1.54), (1.10, (560, 1200), (540, 1020), 1.24), *BC.cat(1.5, (0, (556, 1190), (540, 1020), 1.25), can), *BC.cat(2.6, (0, *can[1:3], can[3] * 1.06), hai(2.6, 1.62)), hai(T_RAC, 1.64),
           (T_RAC + .30, (560, 1190), (540, 950), 1.20), *BC.cat(T_BOP - .17, (0, (560, 1195), (540, 955), 1.22), hai(0, 1.50)), hai(T_BOP, 1.52), hai(T_BOP + .12, 1.68),      # cắt trước cú va 5 khung, giữ cả Nếp trong khung
           hai(4.3, 1.60), hai(4.75, 1.38), hai(5.1, 1.38), hai(6.4, 1.66)]
    hop = [(GX - 122, GY - hg * .97, NX + 140, NY + 12)] if (t < .8 or 2.6 <= t < T_RAC or t >= T_BOP - .17) else []
    return BC.giu_khung(BC.may(t, MOC, rung=BC.rung(t, T_BOP, 26, .5), troi=.010), hop, le=(40, 60, 150, 280))
