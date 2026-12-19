"""Cảnh mẫu ĐX10 – máy vẽ nền màu nước (bối cảnh 'cho_noi_vang'), 4 giây, máy quay trượt + đẩy nhẹ.
Chạy: cd skill/kenh-zza-shorts/engine && PYTHONPATH=../../../thu_nghiem/DX10 python3 make.py canh_mau_mau_nuoc out.mp4 --seed 10"""
from core import *
import boi_canh as BC

C = BC.lay('cho_noi_vang')


def scene(c, t, d):
    return C.ve(t, None, may_x=-60 + 30 * t, zoom=1.0 + 0.02 * t)


SCENES = [(scene, 4.0)]
