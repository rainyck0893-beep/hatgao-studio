"""Cảnh thử ĐX11: 1 chữ bật đúng chỗ, 1 chữ bật cố ý lấn lề phải (1,4–2,3 s), caption_pop và caption.
Chạy: cd skill/kenh-zza-shorts/engine && PYTHONPATH=../../../thu_nghiem/DX11 python3 make.py thu_chu /tmp/dx11.mp4 && python3 kiem_duyet_tu_dong.py /tmp/dx11.mp4"""
from core import *
from fx import pop_text, caption_pop


def scene(c, t, d):
    grain(c, 540, 1100 + 30 * math.sin(t * 6), 1.0)
    pop_text(c, 'BOING!', 540, 760, t, 0.2, hold=0.9, bg='#ffd54a')
    pop_text(c, 'LẤN LỀ!', 1010, 900, t, 1.4, hold=0.8)
    caption_pop(c, 'Hạt Gạo thử chữ…', t, 0.1, 2.8)
    caption(c, 'Chữ chân trang', 1.0, y=1395)


SCENES = [(scene, 3.0)]
