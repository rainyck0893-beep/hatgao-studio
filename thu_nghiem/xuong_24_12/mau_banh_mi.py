"""Mẫu 7,5 giây dùng chung ba lớp học 23/12: hình mới (SKILL.md 3m), hàm vẽ do_ve_tap12 (3l), nhạc bài 3 và tiếng động nhiều lớp (3k).
Nhịp 120 (1 phách = 15 khung). Chạy trong skill/kenh-zza-shorts/engine:
  export PYTHONPATH=.:../../../thu_nghiem/xuong_24_12
  python3 ../../../thu_nghiem/xuong_24_12/mau_banh_mi.py /tmp/mau.wav
  python3 render_song_song.py mau_banh_mi ../out/mau_kt.mp4 4
  ffmpeg -y -i ../out/mau_kt.mp4 -i /tmp/mau.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest ../out/mau.mp4   # nhạc đã -14 LUFS, KHÔNG qua ghep_am.sh"""
import math, sys

import numpy as np
from fx import pop_text
from nang_cap import hau_ky, cham, ve_chu_len, phu_de, gao2, nep2, non_la
import boi_canh as BC, do_ve_tap12 as V, nang_cap as NC
HN, SUN = BC.THONG_TIN['san_vuon']['huong_nang'], BC.THONG_TIN['san_vuon']['mat_troi']
BC.chuan_moi(); NC.bat_hinh_moi(HN)

PH, Y, X, W, H, _SAN = .5, 1560, 500, 760, 940, []
CHU = dict(phong=('Nở dữ vậy trời!', 'It keeps growing!'), non=('Ủa?', 'Huh?'), am='ẦM!!!', can=('Oa… bự quá!', 'Wow… so big!'))


def kep(x, a=0.0, b=1.0): return min(b, max(a, x))
def bat(x): return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2 if x > 0 else 0.0      # bật quá đà rồi về
def san():
    if not _SAN: _SAN.append(V.san(hinh_moi=True))
    return _SAN[0]


def _gao(c, x, y, s, bc, **k): gao2(c, x, y - s * .72, s, bc, **k)      # y = dưới bàn chân
def _nep(c, x, y, s, **k): nep2(c, x, y - s * .5, s, 'vui', (0, 0), 1.0, **k)
def _nhun(t, a=.05): return 1 + a * math.sin(t * 2 * math.pi / PH)


def _bui(c, x, y, r, n, dam, seed=1):
    r_ = np.random.RandomState(seed)
    for _ in range(n): c.arc(x + r_.uniform(-1, 1) * r * 4, y - r_.uniform(0, 1) * r * 1.6, r * r_.uniform(.45, 1), 0, 7); c.set_source_rgba(1, .96, .87, dam * r_.uniform(.5, 1)); c.fill()


def _xong(ve, t, cam, chu, bong=()):
    cam = BC.giu_khung(cam, []); img = san().ve(t, ve_nhan_vat=ve, bong=bong, huong_nang=HN, co_nv=.75, **cam)
    return ve_chu_len(cham(hau_ky(img, BC.proj(cam, *SUN), t, tia=0, hat=1.6, am=.12)), chu)


def _may(t, a, b, dur, rung=(0, 0)): return BC.may(t, [(0, *a), (dur, *b)], rung=BC.rung(t, *rung) if rung[1] else (0, 0), troi=.01)


def scene_phong(c, t, dur):      # nhà lá căng phồng, bột đùn ra các cửa
    p = .55 + .45 * kep(bat(t / .35)); cam = _may(t, ((540, 1200), (540, 1080), 1.0), ((530, 1230), (540, 1090), 1.08), dur, (0, 10))

    def ve(c):
        V.nha(c, X, Y, W, H, t, phong=1, lua=1, dun=p); _nep(c, X + 150, Y - 790 - 95 * p, 190, rot=-.75)
        _gao(c, X - 80, Y + 150, 330, 'hoang', tay_t=(1, 0), tay_p=(1, 0), rot=-.16 - .06 * p, mo_hoi=3, t=t)
    return _xong(ve, t, cam, lambda c: phu_de(c, *CHU['phong'], t, .02, dur, 330, 72), [(X - 80, Y + 152, 110, 18, .6)])


def scene_non(c, t, dur):        # cục bột trong thau bật thành hình cái nón, nón thật bay lên
    m = NC.dien_mat(t, [(0, 'hoang', (0, -.6)), (.35, 'to_mo', (-.1, -1)), (.7, 'to_mo', (-1, .1))])
    k = kep(bat(kep(t / .28)), 0, 1.12); cam = _may(t, ((520, 1250), (540, 1080), 1.05), ((520, 1270), (540, 1080), 1.12), dur, (0, 12)); yn = Y - 300 - 640 * math.sin(kep(t / 1.1) * math.pi * .62)

    def ve(c):
        V.nha_xa(c, 420, Y - 130, 640, 820, t); V.bot(c, 430, Y + 70, 380 + 140 * k, 200 + 100 * k, 'cuc', 'non', min(k, 1), t=t); V.thau(c, 430, Y + 10, 640)
        c.save(); c.translate(760, yn); c.rotate(.5 + 5 * t); c.scale(4.0, 4.0); non_la(c, 0); c.restore()
        _gao(c, 840, Y + 80, 290, m['bieu_cam'], look=m['look'], chop=m['chop'], t=t, squash=_nhun(t, .03), non_dy=-9000)
    return _xong(ve, t, cam, lambda c: phu_de(c, *CHU['non'], t, .4, dur, 330, 84), [(430, Y + 200, 250, 24, .6), (840, Y + 82, 95, 16, .6)])


def scene_ket(c, t, dur):        # cục bột kẹt giữa khung cửa, Hạt Gạo tì lưng đẩy, PÓC lọt vô
    lot = kep((t - .85) / .16) + .10 * math.sin(kep(t / .8) * math.pi * 3) * (t < .85); day = kep(t / .8); cam = _may(t, ((470, 1270), (540, 1080), 1.18), ((470, 1300), (540, 1090), 1.28), dur, (.95, 14))

    def ve(c):
        V.nha(c, 520, Y - 40, 1000, 1180, t, lua=.6); V.ket_cua(c, 520, Y - 40, 1000, 1180, t, lot=max(0, lot)); _nep(c, 700, Y - 300 - 40 * kep(lot), 210, rot=-.9)
        _gao(c, 190 + 40 * day + 60 * kep(lot), Y + 130, 330, 'nham' if lot < .9 else 'tu_hao', tay_t=(.4, 0), tay_p=(.9, 0), rot=.42 - .3 * kep((t - 1.1) / .2), t=t, squash=1 - .06 * day * (lot < .9))
    return _xong(ve, t, cam, lambda c: pop_text(c, 'PÓC!', 760, 640, t, .88, .55, 104, stroke='#6b3410', bg='#ffb52e'), [(230, Y + 132, 110, 18, .6)])


def scene_am(c, t, dur):         # vách đổ ba phía, mái bay, bụi bùng kín hình
    d = kep((t + .10) / .62); b = kep((t - .28) / .22); cam = _may(t, ((530, 1220), (540, 1080), 1.05), ((520, 1220), (540, 1080), 1.0), dur, (0, 28))

    def ve(c):
        for q in range(9): _bui(c, X - 330 + 82 * q, Y - 60 - 190 * abs(math.sin(q * 1.9)), 85, 26, .9, q)
        V.nha(c, X, Y + 90, W, H, t, do=d, mai=d); _nep(c, 280, 900 - 260 * math.sin(kep(t / .7) * math.pi), 190, rot=.9 + 3 * t); _gao(c, X, Y + 95, 230, 'hoang', t=t)
        if b > 0:
            for q in range(7): _bui(c, X - 420 + 140 * q, Y + 260 - 260 * (q % 3), 100 + 190 * b, 22, .95 * b, 20 + q)
    return _xong(ve, t, cam, lambda c: pop_text(c, CHU['am'], 540, 470, t, 0, .7, 150, stroke='#6b3410', bg='#ffb52e'), [(X, Y + 97, 80, 14, .6)])


def scene_banh(c, t, dur):       # bụi tan: ổ bánh mì hình ngôi nhà
    b = 1 - kep(t / .35); q = kep(bat(kep(t / .4)), 0, 1.06); cam = _may(t, ((520, 1200), (540, 1080), 1.0), ((510, 1230), (540, 1080), 1.07), dur)

    def ve(c):
        V.vach_nam(c, X, Y, W, H); V.banh(c, X, Y, W * (.86 + .14 * q), 960 * (.8 + .2 * q)); V.khoi(c, X - 150, 860, t); V.khoi(c, X + 230, 1000, t + 1); _nep(c, X - 150, Y - 760 - 420 * kep(1 - t / .45) ** 2, 200, rot=-1.0)
        _gao(c, 200, Y + 220, 280, 'to_mo', t=t, look=(.8, -.8), tay_t=(1, 0), tay_p=(1, 0), squash=_nhun(t, .04))
        if b > 0:
            for k in range(7): _bui(c, X - 420 + 140 * k, Y + 260 - 260 * (k % 3), 290, 22, .95 * b, 20 + k)
    return _xong(ve, t, cam, lambda c: None, [(200, Y + 222, 95, 16, .6), (X, Y + 6, 330, 22, .5)])


def scene_can(c, t, dur):        # cận mặt Hạt Gạo, ổ bánh sau lưng
    m = NC.dien_mat(t, [(0, 'to_mo', (.7, -.6)), (.35, 'thich', (.5, -.5))]); cam = BC.may(t, [BC.co_canh(0, 'can', 300, Y + 60, 620, (500, 1130)), BC.co_canh(dur, 'can', 300, Y + 60, 590, (500, 1130))], troi=.01)

    def ve(c):
        V.vach_nam(c, X + 170, Y - 60, W, H); V.banh(c, X + 170, Y - 60, W, 960); V.khoi(c, X + 90, 860, t); _gao(c, 300, Y + 60, 330, m['bieu_cam'], look=m['look'], chop=m['chop'], t=t, tay_t=(1, 0), tay_p=(1, 0), squash=_nhun(t, .03), non_dy=-8 * math.sin(kep(t / .5) * math.pi))
    return _xong(ve, t, cam, lambda c: phu_de(c, *CHU['can'], t, .1, dur, 330, 74), [(300, Y + 62, 110, 18, .6)])


SCENES = [(scene_phong, 1.0), (scene_non, 1.0), (scene_ket, 1.5), (scene_am, .75), (scene_banh, 1.25), (scene_can, 1.5)]; MOOD = 'vui'; BPM = 120

if __name__ == '__main__':       # 14 phách bài 3 'Xe Đẩy Leng Keng' + tiếng động nhiều lớp, không có giọng thật
    import nhac_nhay as N, nhac_tap12 as M, am_thanh2 as A2
    N.lam_moi(24); goc, _ = M.bai3(); m = N.Ban(sum(d for _, d in SCENES))
    for q in m.k: m.k[q][:] = goc.k[q][:, :m.k[q].shape[1]]
    m.gui[:] = goc.gui[:, :m.gui.shape[1]]
    for am, s, a in ((A2.l_bot(), 0, .4), (A2.l_boing(), 1.0, .5), (A2.l_bep(), 2.0, .35), (A2.l_poc(), 2.88, .7), (A2.l_am(), 3.5, 1.0), (A2.l_rop(), 3.9, .5), (A2.l_leng(), 4.5, .45)): m.them('sfx', am, s + .03, a)
    N.ghi(N.phoi_cuoi(m, nin=(3.5,), bao=True, **M.PHOI[3]), sys.argv[1]); print('ok', sys.argv[1])
