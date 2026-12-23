"""Mẫu 5 giây (Xưởng 23/12 tối): hàm vẽ Tập 12 do_ve_tap12 (bột nhớ khuôn, nhà phồng, vách đổ, ổ bánh) + nhạc bài 3 + tiếng động nhiều lớp.
Nhịp 120 (1 phách = 15 khung). Chạy trong skill/kenh-zza-shorts/engine:
  export PYTHONPATH=.:../../../thu_nghiem/xuong_24_12
  python3 ../../../thu_nghiem/xuong_24_12/mau_banh_mi.py /tmp/mau.wav
  python3 render_song_song.py mau_banh_mi ../out/mau_kt.mp4 4
  ffmpeg -y -i ../out/mau_kt.mp4 -i /tmp/mau.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest ../out/mau.mp4   # nhạc đã -14 LUFS, KHÔNG qua ghep_am.sh"""
import math, sys
from functools import lru_cache
from fx import pop_text
from nang_cap import hau_ky, cham, ve_chu_len, phu_de, gao2, nep2
import boi_canh as BC, do_ve_tap12 as V
BC.chuan_moi()

def clamp(x, a=0.0, b=1.0): return min(b, max(a, x))
def ease_out_back(x): return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


PH = .5; Y, X, W, H = 1560, 500, 760, 940
D1, D2, D3 = 3 * PH, 3 * PH, 4 * PH
san = lru_cache(1)(V.san)


def _gao(c, x, y, s, bc, **k): gao2(c, x, y - s * .72, s, bc, **k)      # y = dưới bàn chân
def _nep(c, x, y, s, **k): nep2(c, x, y - s * .5, s, 'vui', (0, 0), 1.0, **k)


def _xong(ve, t, cam, chu):
    img = san().ve(t, ve_truoc=ve, **cam)
    return ve_chu_len(cham(hau_ky(img, BC.proj(cam, 790, 300), t, tia=.1, hat=1.4, am=.3)), chu)


def scene_non(c, t, dur):        # cục bột trong thau bật thành hình cái nón
    k = clamp(ease_out_back(clamp((t - PH) / .3)), 0, 1.12); cam = BC.kep_may(BC.may(t, [(0, (520, 1330), (540, 1100), 1.2), (dur, (520, 1310), (540, 1100), 1.28)], rung=BC.rung(t, PH, 9)))

    def ve(c):
        V.bot(c, 430, Y + 70, 380 + 90 * k, 230 + 130 * k, 'cuc', 'non', min(k, 1), t=t); V.thau(c, 430, Y + 10, 620)
        _gao(c, 830, Y + 60, 270, 'to_mo' if k else 'nham', t=t, look=(-1, 0), squash=1 + .06 * math.sin(t * 2 * math.pi / PH))
    return _xong(ve, t, cam, lambda c: phu_de(c, 'Ủa?', 'Huh?', t, PH + .1, dur, 400, 80))


def scene_phong(c, t, dur):      # nhà lá căng phồng, bột đùn ra các cửa
    p = clamp(t / 1.0); cam = BC.kep_may(BC.may(t, [(0, (540, 1230), (540, 1100), 1.0), (dur, (530, 1240), (540, 1100), 1.07)], rung=BC.rung(t, 2 * PH, 8)))

    def ve(c):
        V.nha(c, X, Y, W, H, t, phong=p, lua=1, dun=p); _nep(c, X + 150, Y - 790 - 95 * p, 190, rot=-.75)
        _gao(c, X - 80, Y + 130, 300, 'hoang', tay_t=(1, 0), tay_p=(1, 0), rot=-.12 - .1 * p, mo_hoi=3, t=t)
    return _xong(ve, t, cam, lambda c: phu_de(c, 'Đừng nở nữa mà!!!', 'Stop growing!!!', t, .1, dur, 300, 72))


def scene_banh(c, t, dur):       # vách đổ, mái bay, lộ ổ bánh hình ngôi nhà
    d = clamp((t + .07) / .57); e = d * d; cam = BC.kep_may(BC.may(t, [(0, (530, 1240), (540, 1100), 1.07), (dur, (510, 1230), (540, 1100), 1.0)], rung=BC.rung(t, 0, 20)))

    def ve(c):
        if d < 1:
            V.banh(c, X, Y, W * (.8 + .2 * e), 760 + 200 * e); V.nha(c, X, Y, W, H, t, do=d, mai=d)
        else:
            V.vach_nam(c, X, Y, W, H); V.banh(c, X, Y, W, 960); V.khoi(c, X - 150, 860, t); V.khoi(c, X + 230, 1000, t + 1)
        _nep(c, X - 150, Y - 760 - 500 * clamp(1 - (t - .3) / .35) ** 2, 200, rot=-1.0)
        _gao(c, 210, Y + 220, 270, 'hoang' if d < 1 else 'thich', t=t, look=(1, 0), tay_t=(1, 0), tay_p=(1, 0), squash=1 + (.07 * math.sin(t * 2 * math.pi / PH) if d >= 1 else 0))
    return _xong(ve, t, cam, lambda c: pop_text(c, 'RỘP!!!', 540, 420, t, .02, .7, 130, stroke='#6b3410', bg='#ffb52e') if t < .8 else phu_de(c, 'Nhà… ĂN ĐƯỢC?!', 'The house is… FOOD?!', t, .85, dur, 300, 72))


SCENES = [(scene_non, D1), (scene_phong, D2), (scene_banh, D3)]; MOOD = 'vui'; BPM = 120

if __name__ == '__main__':       # 10 phách bài 3 'Xe Đẩy Leng Keng' + tiếng động nhiều lớp, không có giọng thật
    import nhac_nhay as N, nhac_tap12 as M, am_thanh2 as A2
    N.lam_moi(24); goc, _ = M.bai3(); m = N.Ban(D1 + D2 + D3)
    for q in m.k: m.k[q][:] = goc.k[q][:, :m.k[q].shape[1]]
    m.gui[:] = goc.gui[:, :m.gui.shape[1]]
    for am, b, a in ((A2.l_boing(), 1, .5), (A2.l_tom(), 3, .4), (A2.l_bich(), 5, .5), (A2.l_am(), 6, 1.0), (A2.l_leng(), 7, .4)): m.them('sfx', am, b * PH + .067, a)
    N.ghi(N.phoi_cuoi(m, nin=(D1 + D2,), bao=True, **M.PHOI[3]), sys.argv[1]); print('ok', sys.argv[1])
