"""Mẫu 8 giây cho cảnh có khán giả lúc chiều (SKILL.md 3p): toàn cảnh, TRỪ TUI, cận mặt giữ dáng mà vẫn sống. 120 BPM. Chạy trong engine/:
  export PYTHONPATH=.:../../../thu_nghiem/xuong_24_12b
  python3 ../../../thu_nghiem/xuong_24_12b/mau_san_khau.py /tmp/sk.wav ; python3 render_song_song.py mau_san_khau ../out/sk_kt.mp4 4"""
import sys
import boi_canh as BC, dieu_nhay as D, nang_cap as NC, trend_rieng as TR
from nang_cap import hau_ky, cham, ve_chu_len
TEN, PH, MOOD, BPM = 'san_vuon_chieu', .5, 'vui', 120
HN, SUN = BC.THONG_TIN[TEN]['huong_nang'], BC.THONG_TIN[TEN]['mat_troi']
BC.chuan_moi(); NC.bat_hinh_moi(HN); NC.bat_ban_tay(); _K = []
GX, GY, S = 540, 1500, 330


kep = TR.kep


def san():
    if not _K: _K.append(BC.lay(TEN, hinh_moi=True, nen_ro=True))
    return _K[0]


def khung(T, cam, ve, bong, tc=None, chu=None, co=.8):
    cam = BC.giu_khung(cam, []); img = san().ve(T, ve_nhan_vat=ve, bong=bong, huong_nang=HN, co_nv=co, **cam)
    if tc: img = BC.tien_canh(img, cam, T, tc, cao=250, nhay=kep(1 - (T - 2.0) / 1.1) * (T >= 2.0))
    img = cham(hau_ky(img, BC.proj(cam, *SUN), T, tia=0, hat=1.6, am=.12)); return ve_chu_len(img, chu) if chu else img


def ban(c, T):
    D.ve(c, 'caphe', 215, GY - 30, 220, D.song(D.P(), T, 1), 'ranh', (.8, .1), 0, (), T); D.ve(c, 'nep', 865, GY - 20, 225, D.song(D.P(), T, 2), 'vui', (-.8, .1), 0, ('khan',), T)


def toan(c0, t, dur):
    b = (t - .5) / PH; p = TR.tru_tui(b, 'khoe')
    def ve(c): ban(c, t); D.ve(c, 'gao', GX, GY, S, p, *TR.mat_tru_tui(b, 'khoe'), ('non',), t); TR.tay_chi(c, 'gao', GX, GY, S, p, b)
    return khung(t, BC.may(t, [(0, (540, 1260), (540, 1190), .96), (dur, (540, 1290), (540, 1190), 1.06)]), ve, [(GX, GY + 2, 110, 18, .6), (215, GY - 28, 75, 13, .5), (865, GY - 18, 78, 13, .5)], 'khan_gia', lambda c: TR.chu_tru_tui(c, t, .5, PH, 'CƯỜI', "Everybody's laughing…", 'EXCEPT ME!'))


def can(c0, t, dur):
    T = t + 4; m = NC.dien_mat(t, [(-1, 'tu_hao', (0, 0)), (1.2, 'to_mo', (-.8, .1)), (2.2, 'hoang', (0, 0)), (3.2, 'buon', (.3, .6))]); DOI = (0, 1.2, 2.2, 3.2); q = max(x for x in DOI if x <= t); TAY = (((-44, 16), (44, 16)), ((-48, 6), (44, 20)), ((-47, -12), (47, -12)), ((-46, 32), (46, 32))); j = DOI.index(q)
    p = D.song(D.tron(D.P(tay=TAY[max(0, j - 1)]), D.P(tay=TAY[j]), TR._bat((t - q) / .22)), T, giat=t - q if j else None)
    def ve(c): D.ve(c, 'gao', GX, GY, S, p, m['bieu_cam'], m['look'], m['chop'], ('non',), T)
    return khung(T, BC.may(t, [(0, (540, 1290), (540, 1060), 2.75), (dur, (540, 1290), (540, 1060), 2.95)]), ve, [(GX, GY + 2, 110, 18, .6)])


SCENES = [(toan, 4.0), (can, 4.0)]


def nhac(ra):
    import nhac_nhay as N, am_thanh2 as A2
    N.lam_moi(2413); A2.RL = N.np.random.default_rng(2413); m = N.Ban(8.0); g = lambda b: b * PH
    BE = [(67, .25), (67, .125), (67, .125), (72, .25), (67, .25), (74, .25), (76, .25), (79, 1.0)]                       # "tò te tí te" mở màn rồi chữ ký Sol–Đô–Rê–Sol
    m.them('giai', N.dong(BE, 'ken_that', .9, so=3), 0, .60, 0, .25); m.them('nhac', N.dong([(None if n is None else n - 5, d) for n, d in BE], 'ken_that', .75, so=2), 0, .26, .3, .25)
    m.them('bass', N.dong([(48, .5), (55, .5), (48, .5), (43, .5), (48, .5)], 'tram_bong', .85, so=2), 0, .55, -.1, .15)
    for b in range(8): m.them('trong', N.kick2(.9) if b % 2 == 0 else N.vo2(5, .8), g(b), .5); m.them('trong', N.chat2(False, .7), g(b + .5), .16, .3)
    for b in range(5, 8): m.them('nhac', N.xep((60, 64, 67), .16, .85, that=True), g(b), .26, -.2, .15)
    m.them('trong', N.chat2(True, 1), 2.0, .5, 0, .3)
    m.them('giai', N.dong([(72, .4), (76, .4), (79, 1.4)], 'tram_bong', .7, so=2, tru=7), 6.2, .45, 0, .3); m.them('sfx', A2.l_boing(), 6.2, .8)
    N.ghi(N.phoi_cuoi(m, canh='san_khau', bao=True, phong='san'), ra)      # 4,0–6,2 nhạc nghỉ: nghe tiếng khán giả rì rầm


if __name__ == '__main__': nhac(sys.argv[1])
