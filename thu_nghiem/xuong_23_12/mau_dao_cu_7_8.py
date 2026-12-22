"""Mẫu 4 giây (Xưởng 23/12): đạo cụ Tập 8 + Tập 7 gọi từ dao_cu, đêm bằng anh_sang.phu_dem.
Chạy: cd skill/kenh-zza-shorts/engine && PYTHONPATH=../../../thu_nghiem/xuong_23_12 python3 make.py mau_dao_cu_7_8 ../out/mau.mp4"""
import math
from core import ease
from fx import pop_text
from dao_cu import mu_noel, hop_qua, vo_noel, chan_kech, trai_dua, chay, khay, keo_vien, cay_can, voi_nuoc
from nang_cap import gao2, nep2, hau_ky, ve_chu_len
from anh_sang import phu_dem
import boi_canh as BC


def scene_dem(c, t, dur):      # vớ Noel có chân đạp, quấn đèn; hộp quà đỏ mở nắp; nón Noel sụp
    cam = BC.may(t, [(0, (560, 1380), (540, 1150), 1.6), (2.0, (600, 1380), (540, 1150), 1.75)])

    def nv(c):
        vo_noel(c, 640, 1240, t, keo=0.15, phong=0.3, lac=0.05 * math.sin(t * 9), den=min(1, t), da=1)
        chan_kech(c, t, 644, 1254, 165)
        hop_qua(c, 860, 1560, 150, 0.0, ease(min(1, t / 1.5)), mau='#d8343a', mau_no='#ffffff')
        gao2(c, 330, 1480, 110, 'thich', (1, 0), 0.0, t=t)
        mu_noel(c, 330, 1480, 110, sup=0.5 + 0.5 * math.sin(t * 3), t=t)
    img = BC.lay('san_vuon_chieu').ve(t, ve_nhan_vat=nv, bong=[(330, 1562, 44, 10, 0.4), (860, 1568, 80, 12, 0.45)],
                                     huong_nang=BC.THONG_TIN['san_vuon_chieu']['huong_nang'], co_nv=1.2, **cam)
    x, y = (700 - cam['may_x'] - 540) * cam['zoom'] + 540, (1420 - 1150) * cam['zoom'] + 1150
    img = phu_dem(hau_ky(img, (230, 820), t, tia=0.12), (x, y), 380 * cam['zoom'] * 0.8)
    return ve_chu_len(img, lambda c: pop_text(c, 'ĐÊM NOEL', 540, 520, t, 0.1, 0.5, 90, stroke='#2c3e50', bg='#dfe6e9'))


def scene_ngay(c, t, dur):     # trái dừa nứt phun vòi nước, chày, khay kẹo dừa, viên kẹo, cây cán
    cam = BC.may(t, [(0, (540, 1380), (540, 1150), 1.4)])

    def nv(c):
        khay(c, 820, 270, 'sau', cat=min(1, t / 1.6))
        trai_dua(c, 420, 1490, 72, 0.0, min(1.0, t / 0.8))
        if t > 0.8:
            voi_nuoc(c, 420, 1440, 1440 - 600 * ease(min(1, (t - 0.8) / 0.6)), t)
        chay(c, 230, 1520, -0.3)
        khay(c, 820, 270, 'truoc')
        for i in range(3):
            keo_vien(c, 740 + 70 * i, 1610, 0.9, 0.2 * i)
        cay_can(c, 900, 1640, 0.1)
        nep2(c, 1000, 1455, 100, 'thich', (-1, 0), 0.0, t=t)
    img = BC.lay('vuon_xoai').ve(t, ve_nhan_vat=nv, bong=[(420, 1565, 70, 12, 0.4)],
                                 huong_nang=BC.THONG_TIN['vuon_xoai']['huong_nang'], co_nv=1.2, **cam)
    img = hau_ky(img, (700, 300), t, tia=0.12)
    return ve_chu_len(img, lambda c: pop_text(c, 'PHỤT!', 420, 560, t, 0.85, 0.5, 100, stroke='#6b3410', bg='#ffe08a'))


SCENES = [(scene_dem, 2.0), (scene_ngay, 2.0)]
MOOD = 'vui'
