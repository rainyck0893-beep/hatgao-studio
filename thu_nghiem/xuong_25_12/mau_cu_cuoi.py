"""Mẫu 5 giây cho bộ cú cười (SKILL.md 3r): xoài rơi trúng nón, khựng khung chạm, các bạn giật mình so le, Gạo nhép miệng theo tiếng. Chạy trong engine/:
  export PYTHONPATH=.:../../../thu_nghiem/xuong_25_12
  MOI=1 python3 render_song_song.py mau_cu_cuoi ../out/cu_cuoi_moi.mp4 4      # MOI=0: cùng truyện, cùng mốc giây, không dùng bộ mới
  python3 ../../../thu_nghiem/xuong_25_12/mau_cu_cuoi.py /tmp/cc.wav          # tiếng, dùng chung cho cả hai bản"""
import os, sys
import boi_canh as BC, cach_quay as CQ, dao_cu as DC, dieu_nhay as D, nang_cap as NC
from nang_cap import hau_ky, cham, ve_chu_len, thoai_sn
MOI = os.environ.get('MOI', '1') == '1'
TEN, MOOD, BPM = 'san_vuon_chieu', 'vui', 120
HN, SUN = BC.THONG_TIN[TEN]['huong_nang'], BC.THONG_TIN[TEN]['mat_troi']
BC.chuan_moi(); NC.bat_hinh_moi(HN); NC.bat_ban_tay(); _K = []
GX, GY, S = 540, 1500, 320; DINH = GY - (1.12 if MOI else 1.50) * S      # DINH: chóp nón lúc bẹp, chỗ xoài chạm
CHOP = GY - (2.30 if MOI else 1.62) * S                                  # chóp nón lúc đang vươn: xoài phải còn ở TRÊN chỗ này cho tới khung chạm
T_ROI, T_CHAM, T_NOI, T_NOI_XONG, DAI = 1.05, 1.50, 2.75, 4.05, 5.0
BAN = [('caphe', 215, GY - 30, 220, ()), ('nep', 865, GY - 20, 225, ('khan',))]


def kep(x): return max(0.0, min(1.0, x))


def xoai(q):
    """Đường xoài: rơi nhanh dần tới chóp nón, nảy sang phải rồi văng ra khỏi khung, không đè nón, không ngang mặt Nếp."""
    if q < T_CHAM: k = kep((q - T_ROI) / (T_CHAM - T_ROI)) ** 2; return GX - 60 + 60 * k, 330 + (CHOP - 330) * k, 2.2 * k
    x = q - T_CHAM; return GX + 640 * x, min(GY - 20, DINH - 40 - 2600 * x + 4200 * x * x), 2.2 + 9 * x


def canh(T, chu=True):
    """Trọn khung ở giây T. q là giây DIỄN (khựng ở khung chạm); máy quay và chữ vẫn theo T."""
    q = CQ.khung_hinh(T, ((T_CHAM, .12),)) if MOI else T
    m = NC.dien_mat(T, [(-1, 'tu_hao', (0, 0)), (T_CHAM - .07, 'nham', (0, 0)), (T_CHAM + .45, 'hoang', (0, -.6)), (T_NOI - .15, 'gian', (.5, -.2))])
    bc = NC.nhep(m['bieu_cam'], T, T_NOI, T_NOI_XONG, 'Ai LIỆNG trúng TUI vậy?!') if MOI else m['bieu_cam']
    p = D.song(D.P(), T, 0, giat=T - T_NOI if T >= T_NOI else None)
    if MOI: p = D.cu(p, q, T_CHAM, da=.20, manh=1.2)
    elif T >= T_CHAM: p = dict(p, sq=p['sq'] * (1 - .16 * D.dap(min(.5, (T - T_CHAM) * 1.6))))
    def ve(c):
        if MOI: D.no_va(c, GX, DINH - 20, 330, q - T_CHAM)
        for i, (l, x, y, s, pk) in enumerate(BAN):
            t0 = T_CHAM + .07 + .09 * i; pb = D.song(D.P(), T, i + 1)
            if MOI: pb = D.giat_minh(pb, q, t0); b = D.mat_giat(q, t0, 'vui', 'hoang' if q < t0 + .8 else ('ranh', 'to_mo')[i])
            else: b = 'vui' if T < t0 else 'hoang'
            D.ve(c, l, x, y, s, pb, b, ((.8, .1) if i == 0 else (-.8, .1)), 0, pk, T)
        D.ve(c, 'gao', GX, GY, S, p, bc, m['look'], m['chop'], ('non',), T)
        if T_ROI <= q < T_CHAM + .9: x, y, r = xoai(q); DC.trai_xoai(c, x, y, 1.5, r)
    vua, can = BC.co_canh(0, 'vua', GX, GY, 2.5 * S), BC.co_canh(T_NOI, 'can', GX, GY, 1.9 * S)
    cam = BC.giu_khung(BC.may(T, [vua, *BC.cat(T_NOI, vua, can), (DAI, *can[1:])], rung=BC.rung(T, T_CHAM, 16, .4)), [])
    if not _K: _K.append(BC.lay(TEN, hinh_moi=True, nen_ro=True))
    img = _K[0].ve(T, ve_nhan_vat=ve, bong=[(GX, GY + 2, 110, 18, .6), (215, GY - 28, 75, 13, .5), (865, GY - 18, 78, 13, .5)], huong_nang=HN, co_nv=.8, **cam)
    img = cham(hau_ky(img, BC.proj(cam, *SUN), T, tia=0, hat=1.6, am=.12))
    if not chu: return img
    return ve_chu_len(img, lambda c: thoai_sn(c, 'Ai LIỆNG\ntrúng TUI vậy?!', 'Who threw that?!', 540, 330, *BC.proj(cam, GX, GY - 1.1 * S), T, T_NOI, DAI - .15))


def phim(c0, t, dur):
    if MOI and T_CHAM - .07 <= t < T_CHAM - .02: return CQ.nhoe_that(canh, t, n=8)      # nhoè thật 2 khung ngay trước cú chạm, sau khi đã vươn xong, khung chạm vẫn nét
    return canh(t)


SCENES = [(phim, DAI)]


def tieng(ra):
    import nhac_nhay as N, am_thanh2 as A2
    N.lam_moi(2512); A2.RL = N.np.random.default_rng(2512); m = N.Ban(DAI)
    for b in range(10):
        if not 3 <= b < 5: m.them('nhac', N.moc2((60, 64, 67, 72, 67)[b % 5], .4, .8), b * .5, .4); m.them('bass', N.tram2((36, 43)[b % 2], .4), b * .5, .4)
    m.them('sfx', A2.l_vut(), T_ROI + .1, .5); m.them('sfx', A2.l_bich(), T_CHAM, .9); m.them('sfx', A2.l_boing(), T_CHAM + .12, .5)
    N.ghi(N.phoi_cuoi(m, nin=(T_CHAM,), bao=True, phong='san'), ra)


if __name__ == '__main__': tieng(sys.argv[1])
