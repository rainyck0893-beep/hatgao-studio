"""Cảnh thử ĐX09: Hạt Gạo rơi chạm đất 2 lần. Lần 1 (1,0 s) tiếng 'thud' đúng lúc chạm; lần 2 chạm ở 2,25 s
nhưng tiếng đặt 2,0 s (sớm 250 ms – cố ý lệch). Cảnh 3,3 s (không bội số 0,5 s) để thử cảnh báo nhịp.
Chạy: cd skill/kenh-zza-shorts/engine && PYTHONPATH=../../../thu_nghiem/DX09 python3 make.py thu_dong_bo /tmp/dx09.mp4 && python3 kiem_duyet_tu_dong.py /tmp/dx09.mp4"""
from core import *

MOOD = 'vui'
SFX = [(1.0, 'thud'), (2.0, 'thud'), (0.3, 'whoosh')]


def _y(t, t_cham):
    return 1250 if t >= t_cham else 350 + 900 * ((t - (t_cham - 0.6)) / 0.6) ** 2 if t > t_cham - 0.6 else 350   # rơi nhanh dần


def scene(c, t, d):
    y = _y(t, 1.0) if t < 1.6 else _y(t, 2.25)
    sq = 0.75 if (abs(t - 1.0) < 0.07 or abs(t - 2.25) < 0.07) else 1.0
    c.set_source_rgba(0.45, 0.3, 0.15, 1); c.rectangle(0, 1330, W, 600); c.fill()
    grain(c, 540, y - 80, 200, squash=sq)


SCENES = [(scene, 3.3)]
