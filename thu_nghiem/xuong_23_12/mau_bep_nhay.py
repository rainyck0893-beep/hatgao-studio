"""Mẫu 6 giây (Xưởng 23/12): 3 s gian bếp + nồi cơm điện (Tập 9), rồi 3 s sân khấu đêm + điệu nhảy (Tiệc âm nhạc), gọi từ thư viện.
Chạy trong skill/kenh-zza-shorts/engine:
  export PYTHONPATH=.:../../../thu_nghiem/xuong_23_12
  python3 ../../../thu_nghiem/xuong_23_12/mau_bep_nhay.py /tmp/mau.wav                 (nhạc 120 BPM, 2 giây)
  python3 render_song_song.py mau_bep_nhay ../out/mau_kt.mp4 4 && ./ghep_am.sh /tmp/mau.wav ../out/mau_kt.mp4 ../out/mau.mp4"""
import math, sys
from core import ease
from fx import pop_text
from dao_cu import noi_sau, noi_truoc, nap, com, gao_com, hoi, chen, NOI_X
from nang_cap import nep2, hau_ky, cham, thoai, ve_chu_len
import boi_canh as BC, dieu_nhay as DN, san_khau_dem as SK

_SK = []


def scene_bep(c, t, dur):      # nắp bật, Hạt Gạo đã thành cơm, Hạt Nếp ngạc nhiên
    cam = BC.may(t, [(0, (475, 1190), (540, 1130), 1.12), (3.0, (480, 1180), (540, 1130), 1.2)], rung=BC.rung(t, 0.5, 14))
    mo = ease(min(1, max(0, t - 0.5) / 0.3))

    def nv(c):
        if mo > 0.05:
            nap(c, mo, t)
        noi_sau(c, nuoc=0)
        if mo > 0.05:
            gao_com(c, NOI_X, 1055, 0.6 + 0.4 * mo, 'to_mo' if t < 1.6 else 'cuoi', (-1, 0.3), 0, t, (0.3, 0.3 + 0.4 * abs(math.sin(t * 6))))
        noi_truoc(c, t, den=2)
        if mo <= 0.05:
            nap(c, 0, t, mu=1.0, rung=3)
        hoi(c, NOI_X + 150, 900, t, 0.4, 9, 430, 45, 95)
        nep2(c, 190, 1434 - 14 * abs(math.sin(math.pi * 2 * t)), 180, 'hoang' if 0.5 < t < 1.3 else 'thich', (1, -0.6), 0.0, tay_t=(0.7, 0), t=t)
        chen(c, 130, 1480, 1.05)
    img = BC.lay('bep').ve(t, ve_nhan_vat=nv, bong=[(NOI_X, 1568, 215, 17, 0.75), (190, 1566, 62, 12, 0.6)], huong_nang=BC.THONG_TIN['bep']['huong_nang'], co_nv=0.8, **cam)

    def chu(c):
        pop_text(c, 'PHỤT!', 420, 420, t, 0.5, 0.7, 104, stroke='#6b3410', bg='#ff9f43')
        if 1.4 < t < 3.0:
            thoai(c, 'Ủa… cơm\nbiết cười?!', 300, 640, 200, 1100, 56)
    return ve_chu_len(cham(hau_ky(img, (200, 560), t, tia=0.16, hat=2.2, am=0.45)), chu)


def scene_nhay(c, t, dur):     # Gạo, Trâu, Nếp nhảy bám phách trên sân khấu đêm
    if not _SK:
        _SK.append(SK.SanKhau())
    b = t / 0.5; d = DN.dap(b, 2.5); A, B = (.85, .3, 1), (1, .8, .25)
    cam = BC.may(t, [(0, (540, 1290), (540, 1140), 1.12), (3.0, (540, 1270), (540, 1140), 1.22)])
    bay = 4 <= b
    dan = [('trau', 540, 1548, 205, DN.dam(b, 4) if b > 2 else DN.lac(b), ('chuong',)), ('gao', 250, 1650, 190, DN.bay(b, 4, 2, 170) if bay else DN.lac(b), ('non',)),
           ('nep', 820, 1660, 172, DN.bay(b, 4, 2, 150, 'co') if bay else DN.nhun(b), ('khan',))]

    def nv(c, guong):
        for loai, x, y, s, p, pk in dan:
            c.save()
            if guong:
                c.translate(0, 2 * y); c.scale(1, -1)
            DN.ve(c, loai, x, y, s, p, 'cuoi', pk=pk, t=t, mat=not guong); c.restore()
    den = dict(nen=(.72, .62, .75), tia=[(x, .5 - .2 * i + .2 * math.sin(b * math.pi / 2 + i), .10, A if (i + int(b)) % 2 else B, .7 + .25 * d) for i, x in enumerate((90, 270, 450, 630, 810, 990))],
               vung=[(300, 1570, 330, 130, A, .55), (800, 1570, 330, 130, B, .55)], chop=.1 * d, vien=(A, B), led=A)
    img = _SK[0].ve(t, cam, nv, den, dong=lambda c: _SK[0].ban_dj(c, t, t), eq=[.5 + .4 * math.sin(i + b * 6) for i in range(12)], nap=DN.dap(b, 4),
                    bong=[(x, y + 3, 100, 19, .7) for _, x, y, *_ in dan], khan_gia=dict(nay=lambda i: 24 * abs(math.sin(math.pi * (b + .5 * (i % 2)))), tay=1.0))
    return ve_chu_len(img, lambda c: [pop_text(c, 'LẮC!', 480, 400, t, 0.0, 0.9, 110, stroke='#5a1f4a', bg='#ff5fa8'), pop_text(c, 'BAY!', 480, 400, t, 2.0, 0.9, 130, stroke='#5a1f4a', bg='#ffb52e')])


SCENES = [(scene_bep, 3.0), (scene_nhay, 3.0)]
MOOD, BPM = 'vui', 120

if __name__ == '__main__':     # nhạc: trưng nhẹ trong bếp, rồi trống + bass + giọng la cho đoạn nhảy
    import nhac_nhay as N, giong_cua_mieng as GC
    m = N.Ban(6.0); kk = []
    for k, n in enumerate((67, 72, 74, 79, 76, 74, 72, 67, 72, 74, 79, 84)):
        m.them('nhac', N.trung(n), k * 0.25, .4, 0, .3)
    m.them('trong', N.tom(50), .5, .7); m.them('sfx', N.len_day(.45), .05, .3); m.them('giong', GC.doc('ha_sao_ky_vay'), 1.45, .5)
    for q in range(6):
        t0 = 3 + q * N.P; kk.append(t0); m.them('trong', N.kick(), t0, .8); m.them('bass', N.bass(36 + (7 if q % 2 else 0), .22), t0 + .25, .5)
        m.them('trong', N.hat(), t0 + .25, .15); m.them('trong', N.vo_tay(), t0, .45 * (q % 2), 0, .2)
    m.them('giong', N.la([(67, .25), (72, .25), (74, .375), (79, .375), (76, .25), (74, .25), (72, .25)]), 3.0, .4, 0, .3)
    m.them('sfx', N.bum(), 5.0, .9); m.them('giong', N.hey(), 5.05, .5, 0, .3)
    N.ghi(N.hoan_thien(N.sang_tran(m.tron(kk))), sys.argv[1]); print('ok', sys.argv[1])
