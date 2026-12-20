"""Clip thử 19/12 (buổi học tập trung): "Chợ nổi – bản nâng cấp", 12 giây, dọc 1080×1920.
Áp dụng: nhân vật cận cảnh gao2/nep2 (25–35% khung), một cảnh liền máy theo nhân vật, kể bằng hình (ít chữ),
một gag rõ (lấy đà → nhảy → đắc ý → bị khách đòi mua → khoảng lặng → hoảng → rơi tõm → bạn cười → chèo đi),
hiệu ứng nước (bọt chèo, vòng gợn, nước bắn, vệt rẽ nước), hậu kỳ giờ vàng + tia nắng, âm thanh lớp (am_thanh2)."""
import math, random
from core import ease, lerp
from fx import caption_pop, pop_text
from dao_cu import khach
import nen_chi_tiet as N, boi_canh as BC
from nang_cap import gao2, nep2, gon, bot, vet_xuong, hau_ky, ve_chu_len

TT = BC.THONG_TIN['cho_noi_vang']
CT, GY, PX = TT['chan_troi'], TT['ghe_lon_y'], TT['cay_beo'][0]
SUN = TT['mat_troi']
CHU = dict(col='#ffffff', stroke='#6b3410')


def canh():          # bối cảnh dựng sẵn: chợ nổi hoàng hôn vẽ kiểu màu nước (máy vẽ nền 19/12)
    return BC.lay('cho_noi_vang')


def k(t, a, b):
    return ease((t - a) / (b - a))


def gx_xuong(t):          # vị trí xuồng: chèo vào (0–2.8 s), đứng yên, chèo đi (10–12 s)
    return lerp(40, 300, k(t, 0, 2.8)) - 420 * k(t, 10.0, 12.6) ** 1.4


T_NHAY, T_BAM, T_KHACH, T_HOANG, T_ROI, T_DAT = 3.35, 4.15, 6.0, 7.05, 7.95, 8.55


def vi_tri_gao(t):
    """(x, y, rot, squash, chan, non_dy) của Hạt Gạo theo thời gian."""
    gx = gx_xuong(t); xs, ys = gx - 70, 1480
    xb, yb = PX - 62, 905 + 6 * math.sin(t * 5)      # bám cây bẹo (bên trái cây)
    if t < T_NHAY - 0.3:
        return xs, ys + 7 * math.sin(t * 6.3), 0.06 * math.sin(t * 6.3), 1.0, 'ngoi', 0
    if t < T_NHAY:                                    # lấy đà: nén 28 %
        q = k(t, T_NHAY - 0.3, T_NHAY); return xs, ys + 22 * q, -0.1 * q, 1 - 0.28 * q, 'ngoi', 0
    if t < T_BAM:                                     # bay theo parabol
        q = (t - T_NHAY) / (T_BAM - T_NHAY)
        x = lerp(xs, xb, q); y = lerp(ys, yb, q) - 330 * 4 * q * (1 - q)
        return x, y, 0.25 * math.sin(q * math.pi), 1.18 - 0.18 * q, 'bay', -7 * math.sin(q * math.pi)
    if t < T_ROI:                                     # bám cây: bẹp khi chạm, đung đưa
        q = t - T_BAM; sq = 1 - 0.16 * math.exp(-q * 9) * math.cos(q * 30)
        lac = 0.12 * math.exp(-q * 1.5) * math.sin(q * 7)
        if t > T_HOANG:
            lac += 0.05 * math.sin(t * 50)
        return xb, yb, lac, sq, 'bay' if t > T_HOANG else 'dung', 0
    if t < T_DAT:                                     # rơi xuống xuồng, lộn vòng
        q = (t - T_ROI) / (T_DAT - T_ROI)
        return lerp(xb, xs, q), lerp(yb, ys, q * q) - 80 * math.sin(q * math.pi), -q * 2 * math.pi, 1.1, 'bay', -12 * q
    q = t - T_DAT; sq = 1 - 0.3 * math.exp(-q * 7) * math.cos(q * 22)
    return xs, ys + 10 * math.exp(-q * 4) * math.sin(q * 18), 0.0, sq, 'ngoi', 0


def bieu_cam_gao(t):
    if t < 1.55: return 'vui'
    if t < 3.05: return 'thich'
    if t < T_NHAY: return 'to_mo'
    if t < T_BAM: return 'thich'
    if t < T_KHACH + 0.55: return 'tu_hao'
    if t < T_HOANG: return 'to_mo'
    if t < T_ROI: return 'hoang'
    if t < T_DAT + 0.4: return 'nham'
    return 'ngai' if t < 10.0 else 'cuoi'


def ve_gao(c, t):
    x, y, rot, sq, chan, ndy = vi_tri_gao(t); bc = bieu_cam_gao(t)
    tren_cay = T_BAM <= t < T_ROI
    if tren_cay:
        tay_t, tay_p = (0.2 + 0.6 * (t > T_HOANG), 0), (1.05, -8)
    elif chan == 'bay':
        tay_t, tay_p = (0.95, 25 * math.sin(t * 30)), (0.95, -25 * math.sin(t * 30))
    elif t < 1.55 or t > 10.0:
        tay_t, tay_p = (0.35 + 0.3 * math.sin(t * (6.3 if t < 2 else 12)), 0), (0.2, 0)
    else:
        tay_t, tay_p = (0.1, 0), (0.75 if 1.6 < t < 3 else 0.15, 0)
    look = (0.6, -0.9) if 1.55 < t < 3.3 else ((0.9, 0.4) if T_KHACH + 0.55 < t < T_ROI else (0.3, 0))
    chop = 1.0 if (2.0 < t % 3.1 < 2.1 and bc in ('vui', 'tu_hao', 'to_mo')) else 0.0
    ptoi = ((PX - x) / 2.05 - 1, -8 + 3 * math.sin(t * 5)) if tren_cay else None
    gao2(c, x, y, 205, bieu_cam=bc, tay_p_toi=ptoi, chan_p_toi=(ptoi[0] - 2, 52) if ptoi else None, look=look, chop=chop, tay_t=tay_t, tay_p=tay_p, chan=chan, squash=sq, rot=rot,
         non_dy=ndy, non_tilt=0.15 * math.sin(t * 4) if bc == 'hoang' else -0.08, t=t, mo_hoi=2 if bc == 'hoang' else (1 if bc == 'ngai' else 0))


def ve_nep(c, t):
    gx = gx_xuong(t); bob = 6 * math.sin(t * 6.3 + 1) + (14 * math.exp(-(t - T_DAT) * 4) * math.sin((t - T_DAT) * 18) if t > T_DAT else 0)
    if t < T_HOANG:
        bc, tt, tp = ('vui', (0.2, 0), (0.1, 0)) if t < T_BAM else ('to_mo', (0.1, 0), (0.6, 0))
    elif t < T_DAT + 0.3:
        bc, tt, tp = 'to_mo', (0.3, 0), (0.3, 0)
    else:
        bc, tt, tp = 'cuoi', (0.9, 20 * math.sin(t * 20)), (0.2 + 0.3 * math.sin(t * 20), 0)
    nep2(c, gx + 120, 1495 + bob, 190, bieu_cam=bc, look=(0.8, -0.7) if T_BAM < t < T_DAT else (-0.4, 0), tay_t=tt, tay_p=tp,
         chan='ngoi', t=t, rot=0.08 * math.sin(t * 20) if bc == 'cuoi' else 0)


def ve_khach(c, t):
    for i, (x, y) in enumerate(((760, 1150), (1010, 1160))):
        khach(c, x + 30 * i, y - 30, 150, chi=k(t, T_KHACH + 0.2 * i, T_KHACH + 0.2 * i + 0.3), mau=('#d98a3a', '#6a8fc4')[i],
              huong=-1, kieu=(1, 2)[i])


def nv_sau(c, t):     # sau mạn ghe lớn: khách, Hạt Gạo trên cây
    ve_khach(c, t)
    if T_NHAY <= t < T_ROI + 0.25:
        ve_gao(c, t)


def nv_truoc(c, t):   # xuồng + người trong xuồng + nước
    gx = gx_xuong(t)
    bob = 14 * math.exp(-(t - T_DAT) * 4) * math.sin((t - T_DAT) * 18) if t > T_DAT else 0
    if t < 2.8 or t > 10.0:
        vet_xuong(c, gx - 250, 1600, t, a=0.5)
    x, y, _, _, chan, _ = vi_tri_gao(t)
    if (t < 2.8 or t > 10.0) and chan == 'ngoi':      # mái chèo: vẽ trước cả 2 nhân vật (nằm sau thân)
        N.mai_cheo(c, x + 62, y + 18, 270, 0.55 + 0.4 * math.sin(t * (6.3 if t < 3 else 12)))
    ve_nep(c, t)
    if not (T_NHAY <= t < T_ROI + 0.25) or t >= T_DAT - 0.05:
        ve_gao(c, t)
    tp = [-0.1 + i * 0.5 if i < 5 else 10.1 + (i - 5) * 0.32 for i in range(8)]
    for t0 in tp:                            # gợn: sau thân xuồng
        gon(c, gx + 230, 1625, t, t0, n=2, rmax=110, a=0.55)
    gon(c, gx, 1625, t, T_DAT, n=3, rmax=380, a=0.8, dur=1.6)
    N.xuong_nho(c, gx - 10, 1585 + bob, 500, 95, random.Random(2))
    for i, t0 in enumerate(tp):              # bọt mái chèo mỗi nhịp: trước xuồng
        bot(c, gx - 10 + 230, 1610, t, t0, n=9, luc=0.45, seed=i, dur=0.6, rong=0.6)
    bot(c, gx - 80, 1600, t, T_DAT, n=90, luc=1.9, seed=40, rong=1.5)
    bot(c, gx + 40, 1605, t, T_DAT + 0.05, n=40, luc=1.5, seed=42, rong=1.1)
    bot(c, gx + 160, 1600, t, T_DAT + 0.03, n=22, luc=1.0, seed=41, rong=1.0)


def chu(c, t):
    caption_pop(c, 'Hai bạn chèo xuồng\nđi chợ nổi nè!', t, -0.3, 1.55, y=330, size=54)
    caption_pop(c, 'Ơ… ghe kia treo gì\nmà nhiều trái cây vậy ta?', t, 1.65, 3.2, y=330, size=52)
    pop_text(c, 'HAY!', 300, 1150, t, T_BAM + 0.25, hold=0.8, size=78, bg='#ffd84a', rot=-0.08, **CHU)
    if T_KHACH + 0.25 < t < T_KHACH + 0.25 + 0.72:     # đuôi bong bóng trỏ về khách áo xanh
        c.move_to(800, 790); c.line_to(860, 790); c.line_to(960, 880); c.close_path()
        c.set_source_rgb(1, 0.85, 0.29); c.fill_preserve(); c.set_source_rgb(0.42, 0.2, 0.06); c.set_line_width(4); c.stroke()
    pop_text(c, 'LẤY 1 KÝ!', 745, 745, t, T_KHACH + 0.25, hold=0.5, size=44, bg='#ffd84a', rot=0.04, **CHU)
    pop_text(c, 'HẢ?!', 700, 430, t, T_HOANG + 0.05, hold=0.8, size=110, bg='#ff8a3d', rot=0.07, **CHU)
    pop_text(c, 'TÕM!', 230, 930, t, T_DAT, hold=0.6, size=90, bg='#8fd3ff', rot=-0.06, **CHU)
    caption_pop(c, 'Chợ nổi bán đủ thứ…\ntrừ Hạt Gạo nha!', t, 9.0, 10.6, y=330, size=54)
    caption_pop(c, 'Bạn từng đi chợ nổi chưa?\nTheo dõi để xem tập sau!', t, 10.7, 12.3, y=330, size=50)


def camera(t):
    x, y = vi_tri_gao(t)[:2]; gx = gx_xuong(t)
    moc = [(0.0, (gx - 30, 1430), (560, 1180), 2.35), (1.5, (gx - 30, 1430), (560, 1180), 2.35),
           (2.9, (520, 1060), (560, 1000), 1.22), (3.2, (300, 1380), (520, 1180), 1.75),
           (T_NHAY + 0.15, (300, 1380), (520, 1180), 1.75), (T_BAM, (PX - 40, 980), (540, 1020), 1.85),
           (T_KHACH - 0.1, (PX - 10, 960), (540, 1000), 2.0), (T_KHACH + 0.3, (650, 1090), (540, 900), 1.28),
           (T_HOANG - 0.04, (660, 1080), (540, 900), 1.32), (T_HOANG + 0.08, (PX - 52, 880), (540, 830), 2.7),
           (T_ROI, (PX - 52, 890), (540, 840), 2.55), (T_DAT, (gx - 20, 1440), (540, 1160), 1.8),
           (10.0, (gx + 20, 1450), (540, 1180), 2.0), (12.0, (gx + 120, 1380), (560, 1120), 1.5)]
    if t < 1.5:
        moc[0] = moc[1] = (moc[0][0], (gx - 30, 1430), moc[0][2], 2.35)
    if t > T_DAT:
        moc = [(T_DAT, (gx - 20, 1440), (540, 1160), 1.8), (10.0, (gx + 20, 1450), (540, 1180), 2.0), (12.0, (gx + 120, 1380), (560, 1120), 1.5)]
    rung = BC.rung(t, T_HOANG, 16, 0.6) if t < T_ROI else BC.rung(t, T_DAT, 22, 0.5)
    if T_BAM < t < T_BAM + 0.3:
        rung = BC.rung(t, T_BAM, 10, 0.3)
    return BC.may(t, moc, rung=rung)


def _khung(t, them=None):
    cam = camera(t); C = canh()
    gx = gx_xuong(t)
    img = C.ve(t, ve_nhan_vat=lambda c: nv_sau(c, t), ve_truoc=lambda c: nv_truoc(c, t),
               bong=[(gx, 1678, 260, 20, 0.4), (860, 1372, 430, 18, 0.55)], huong_nang=(0.4, -0.9), co_nv=1.6, **cam)
    Z, (cx, cy) = cam['zoom'], cam['tam_zoom']; ze = 1 + (Z - 1) * 0.3
    sun = ((SUN[0] - cam['may_x'] * 0.04 - cx) * ze + cx, (SUN[1] - cy) * ze + cy + cam['rung'][1] * 0.3)
    return ve_chu_len(hau_ky(img, sun, t), them or (lambda c: chu(c, t)))


MO = 0.8   # móc câu: chớp trước cú hoảng 0,8 s rồi tua lại (Sổ tay bài 5)


def scene1(c, t, dur=12.8):
    if t < MO:
        tau = 7.3 + 0.3 * t
        def them(c):
            pop_text(c, 'HẢ?!', 700, 430, t, -0.2, hold=1.0, size=110, bg='#ff8a3d', rot=0.07, **CHU)
            pop_text(c, 'TUA LẠI…', 540, 1250, t, 0.45, hold=0.4, size=70, bg='#ffd84a', rot=-0.05, **CHU)
            if t > MO - 0.12:
                c.set_source_rgba(1, 1, 1, (t - (MO - 0.12)) / 0.12); c.paint()
        return _khung(tau, them)
    tau = t - MO
    img = _khung(tau)
    if tau < 0.15:     # chớp trắng tan dần sau khi tua
        import numpy as np
        a = 1 - tau / 0.15
        img = (img.astype('float32') * (1 - a) + 255 * a).astype('uint8')
    return img


SCENES = [(scene1, 12.8)]
MOOD = 'vui'
SU_KIEN = ([(max(0, -0.1 + i * 0.5), 'cheo', 0.8, -0.3) for i in range(5)] +
           [(1.6, 'ting', 0.7), (1.75, 'oa'), (T_NHAY - 0.3, 'go', 0.3), (T_NHAY, 'vut'), (T_NHAY + 0.02, 'hayza'),
            (T_BAM + 0.067, 'go'), (T_BAM + 0.1, 'rung_cay', 0.7), (T_BAM + 0.35, 'hihi', 0.8),
            (T_KHACH, 'e', 0.9, 0.4), (T_KHACH + 0.25, 'pop', 0.7), (T_HOANG + 0.05, 'hoang'), (T_HOANG + 0.05, 'pop', 0.6),
            (T_DAT + 0.067, 'bom'), (T_DAT + 0.1, 'haha', 0.85, 0.3)] +
           [(10.1 + i * 0.32, 'cheo', 0.5, -0.3) for i in range(2)])
SU_KIEN = [(0.0, 'hoang')] + [(0.55, 'vut', 0.8)] + [(a + MO,) + tuple(b) for a, *b in SU_KIEN]
LANG = []        # khoảng lặng nằm sẵn trong NHAC_CHU_DE (giữa các đoạn là im)
_HOANG, _ROI, _DAT = T_HOANG + MO, T_ROI + MO, T_DAT + MO
NHAC_CHU_DE = [(0.0, 'nhan'), (MO, 'chu_ky'), (MO + 1.8, 'nen', _HOANG - 0.7), (_HOANG - 0.7, 'chu_ky_cat'),
               (_ROI, 'truot', _DAT), (_DAT + 1.05, 'ket')]
NHAC = 0.55
NEN = 0.7
