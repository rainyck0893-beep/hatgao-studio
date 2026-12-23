"""Mẫu 5,2 giây (Xưởng 23/12 tối): ruộng muối + Hạt Muối (Tập 10), ngoài khơi + thuyền thúng (Tập 11), gọi từ thư viện, chữ song ngữ, chuan_moi().
Nhịp 112,5 (1 phách = 16 khung). Chạy trong skill/kenh-zza-shorts/engine:
  export PYTHONPATH=.:../../../thu_nghiem/xuong_24_12
  python3 ../../../thu_nghiem/xuong_24_12/mau_muoi_bien.py /tmp/mau.wav
  python3 render_song_song.py mau_muoi_bien ../out/mau_kt.mp4 4 && ./ghep_am.sh /tmp/mau.wav ../out/mau_kt.mp4 ../out/mau.mp4"""
import math, sys
from fx import pop_text
from nang_cap import hau_ky, cham, ve_chu_len, bot, phu_de, thoai_sn, the_buoc
import boi_canh as BC, dieu_nhay as DN, ruong_muoi as RM, bien_bo as BB
BC.chuan_moi()

PH = 16 / 30; D1, D2 = 4 * PH, 6 * PH - 1 / 30
BUOC = [('CHÈO', 'ROW', '#d6247f'), ('CHÈO', 'ROW', '#0b6bcb'), ('LẮC', 'ROCK', '#14753f'), ('LƯ!', 'SWAY!', '#bf3d12')]


def scene_ruong(c, t, dur):      # Hạt Muối trêu, Hạt Gạo hoảng ngay mép khung (thử viền nắng ở mép và viền miệng nhe răng)
    b = t / PH; cam = BC.kep_may(BC.may(t, [(0, (560, 1400), (540, 1150), 1.5), (dur, (560, 1390), (540, 1150), 1.62)], rung=BC.rung(t, 2 * PH, 16)))
    pm, pg = DN.lac(b), DN.dam(b, 2) if b < 3 else DN.nhun(b)

    def nv(c):
        RM.nui(c, 860, 1560, 420, 330, t)
        RM.muoi(c, 600, 1606, 185, pm, 'cuoi' if b < 2 else 'tu_hao', (-1, 0), 0, t)
        DN.ve(c, 'gao', 246, 1610, 200, pg, 'to_mo' if b < 2 else ('hoang' if b < 3.2 else 'nham'), (1, 0), 0, ('non',), t)
        RM.bung(c, 420, 1580, t, 2 * PH, 24, .6, 3)
    img = RM.lay().ve(t, ve_nhan_vat=nv, bong=[(246 + pg['dx'], 1612, 110, 18, .7), (600 + pm['dx'], 1608, 120, 19, .7)], huong_nang=(-.6, -.7), co_nv=.75, **cam)
    x, y = BC.proj(cam, *DN.diem('muoi', 600, 1606, 185, pm, (0, -62)))

    def chu(c):
        thoai_sn(c, 'Tui là MUỐI,\nmặn lắm nha!', "I'm salt, super salty!", 560, 470, x, y, t, .12, 1.9, 60)
        pop_text(c, 'DẬM!', 250, 720, t, 2 * PH, .5, 96, stroke='#6b3410', bg='#ffb52e')
    return ve_chu_len(cham(hau_ky(img, BC.proj(cam, *RM.SUN), t, tia=.14, hat=1.8, am=.35)), chu)


def scene_khoi(c, t, dur):       # hai bạn lắc lư trên thuyền thúng ngoài khơi
    b = t / PH; T = t + 3; bb = b % 4; cam = BC.kep_may(BC.may(t, [(0, (600, 1090), (520, 1110), 1.16), (dur, (606, 1080), (520, 1110), 1.28)]))
    lac = bb >= 2; y0 = BB.eta(540, T) - 74 - 10 * (1 - DN.dap(b)); goc = (.17 if lac else .085) * DN.ben(b)

    def nv(c):
        BB.nuoc_sau(c, T, 'khoi')
        c.save(); c.translate(512, y0); c.rotate(goc); BB.thung(c, 262, 'trong')
        p = DN.lac(b, 1.15) if lac else DN.nhun(b)
        DN.ve(c, 'gao', -92, 74, 195, p, 'cuoi' if lac else 'vui', (0, 0), 0, (), T); RM.muoi(c, 104, 62, 170, DN.lac(b, 1.1) if lac else DN.vo_tay(b), 'thich', (0, 0), 0, T)
        BB.thung(c, 262, 'ngoai')
        if not lac:
            f = b % 1; BB.mai(c, 6, -52 - 30 * math.sin(math.pi * f), 300, math.pi / 2 - .15 + .8 * f)
        c.restore()

    def truoc(c):
        BB.nuoc_truoc(c, T, 'khoi')
        for q in (0, 1, 4, 5):
            bot(c, 582, BB.eta(582, T) + 4, t, (q + .4) * PH, n=26, luc=.95, seed=q, rong=1.1, dur=.7)
    img = BB.lay('khoi').ve(T, ve_nhan_vat=nv, ve_truoc=truoc, huong_nang=(-.5, -.8), co_nv=.75, **cam)

    def chu(c):
        if b < 4:
            the_buoc(c, b, BUOC)
        phu_de(c, 'Không biết BƠI…\nthì mình CHÈO!', "Can't swim? Then ROW!", t, 4.05 * PH, dur, 400, 62)
    return ve_chu_len(cham(hau_ky(img, BC.proj(cam, *BB.SUN), T, tia=.12, hat=1.6, am=.12)), chu)


SCENES = [(scene_ruong, D1), (scene_khoi, D2)]; MOOD = 'vui'; BPM = 112.5

if __name__ == '__main__':       # 10 phách trống thép từ bài Tập 11 + vài tiếng động của bai_muoi, bai_hocboi (không có giọng thật)
    import nhac_nhay as N, nhac_tap11 as M, bai_muoi as BM, bai_hocboi as BH
    m, _ = M.bai3(('A',)); n = int((D1 + D2) * N.SR)
    for a, t, v in ((N.bum(), 2, .8), (BM.rac(3), 2, .5), (BM.boing(), 1, .3), (BH.tom_(.6), 4, .6), (BM.nuoc(.4), 4.4, .3), (BM.nuoc(.4), 5.4, .3), (BH.cang(1), 6, .15), (BM.nuoc(.4), 8.4, .3)):
        m.them('sfx', a, t * PH, v, 0, .15)
    o = M.hoan(m, dict(trong=1, bass=1, nhac=1, sfx=.6))[:, :n]; k = int(.3 * N.SR); o[:, -k:] *= 1 - __import__('numpy').linspace(0, 1, k) ** 2
    N.ghi(o, sys.argv[1]); print('ok', sys.argv[1])
