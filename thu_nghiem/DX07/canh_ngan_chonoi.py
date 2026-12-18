"""ĐX07 – cảnh mẫu chợ nổi viết NGẮN bằng thư viện (boi_canh + dao_cu). Cùng nội dung với thu_nghiem/DX08/canh_mau_chonoi.py.
Chạy: cd skill/kenh-zza-shorts/engine && PYTHONPATH=../../../thu_nghiem/DX07 python3 make.py canh_ngan_chonoi out.mp4 --seed 8"""
import math, random
from core import *
from fx import *
from dao_cu import khach
import boi_canh as BC, nen_chi_tiet as N
from ep01_hatnep import nep


def scene1(c, t, dur=5.0):
    gx = 270 + 26 * min(t, 2.2); j = BC.nhay(t, 2.2); gy = 1500 + 6 * math.sin(t * 3.1) + j['dy']
    hoang = t > 2.45; chi = ease((t - 1.5) / 0.5)
    lac = 0.09 * math.sin((t - 3.05) * 13) * math.exp(-(t - 3.05) * 2.2) if t > 3.05 else 0

    def khach_xa(c):
        for i, (x, y) in enumerate(BC.THONG_TIN['cho_noi']['khach_xa']):
            khach(c, x, y, (74, 62, 80)[i], chi=ease((t - 1.45 - 0.12 * i) / 0.35), mau=('#5d8a6a', '#c4664f', '#4f6f9a')[i], huong=1, kieu=i + 1)

    def nv(c):
        for i, (x, y) in enumerate(BC.THONG_TIN['cho_noi']['khach_gan']):
            khach(c, x, y, 120, chi=ease((t - 1.7 - 0.2 * i) / 0.3), mau=('#d98a3a', '#6a8fc4')[i], huong=-1, kieu=(1, 2)[i])
        cuoi = t > 2.9
        nep(c, 900, 1055, 230, eyes=-1 if cuoi else 1, smile=1.0 if cuoi else 0.55, arm_up=0.5 * chi + (0.25 * math.sin(t * 14) if cuoi else 0))

    def truoc(c):
        c.save(); c.translate(gx - 10, 1625); c.rotate(lac); c.translate(-(gx - 10), -1625)
        if hoang:
            if j['bay']:
                vet_mo(c, gx - 62, gy - 12, 100, math.radians(150), math.radians(235)); vet_mo(c, gx + 62, gy - 12, 100, math.radians(-55), math.radians(30))
            grain(c, gx, gy, 220, arm_up=0.9 + 0.1 * math.sin(t * 40), legs_sit=t > 3.05, squash=j['squash'], mouth='hoang',
                  kieu_mat='tron', brows='up', non_dy=j['non_dy'])
            mo_hoi(c, gx - 100, gy - 160, 17)
        else:
            grain(c, gx, gy, 220, legs_sit=True, squash=j['squash'], smile=0.7, look=0.7 * chi)
            if t < 2.2:
                N.mai_cheo(c, gx + 42, gy + 12, 250, 0.55 + 0.35 * math.sin(t * 3.1))
        N.xuong_nho(c, gx - 10, 1585, 480, 92, random.Random(2)); c.restore()
        if 3.05 < t < 3.9:
            dust(c, gx - 230, 1660, t, 3.05, dur=0.7, n=8, size=30, r0=26, col=(0.86, 0.95, 1.0))

    def chu(c):
        caption_pop(c, 'Đi chợ nổi sớm…\nmà ai cũng chỉ mình?!', t, 0.2, 4.6, y=420, size=54)
        pop_text(c, 'HẢ?!', 700, 760, t, 2.5, hold=1.4, size=130, col='#ffffff', stroke='#c0392b', bg='#ffd84a')

    G = (gx, 1430)
    cam = BC.may(t, [(0, G, (470, 1250), 1.5), (1.4, (620, 1250), (540, 1180), 1.0), (2.45, (620, 1250), (540, 1180), 1.0),
                     (2.85, (G[0], 1350), (480, 1180), 1.7), (3.7, (G[0], 1350), (480, 1180), 1.7), (4.7, (560, 1290), (540, 1180), 1.2)],
                 rung=BC.rung(t, 3.05))
    return BC.lay('cho_noi').ve(t, ve_nhan_vat=nv, ve_truoc=truoc, ve_chu=chu, ve_xa=[(1.8, khach_xa)], co_nv=1.6,
                                huong_nang=BC.THONG_TIN['cho_noi']['huong_nang'],
                                bong=[(gx - 10, 1672, 250, 20, 0.4), (860, 1372, 420, 16, 0.5)], **cam)


SCENES = [(scene1, 5.0)]
MOOD = 'vui'
SFX = [(2.45, 'boing'), (3.05, 'pop')]
