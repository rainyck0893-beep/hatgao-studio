"""Chuyển động chờ (idle) cho nhân vật đứng yên: thở, nhún, nón lắc trễ, chớp mắt (buổi học 22/12, Sổ tay bài 41).
Dùng:  from cho_dong import cho_dong; k = cho_dong(t, hat=3)   → sq, dy, ndy, chop
       gao2(c, x, y + k['dy'], s, squash=k['sq'], non_dy=k['ndy'], chop=k['chop'], t=t)
hat: số thứ tự nhân vật, để các bạn lệch pha, không thở đồng loạt."""
import math


def cho_dong(t, hat=0, tho_hz=0.9, bien_do=0.025, tre=0.12, chu_ky_chop=3.0):
    pha = hat * 1.7                       # mỗi nhân vật lệch pha để không thở đồng loạt
    s = math.sin(2 * math.pi * tho_hz * t + pha)
    sq = 1 + bien_do * s                  # thân co giãn 2–3 %
    dy = -6 * max(0.0, s)                 # nhún nhẹ lên xuống (px)
    s_tre = math.sin(2 * math.pi * tho_hz * (t - tre) + pha)
    ndy = -9 * max(0.0, s_tre)            # nón theo sau thân trễ 0,12 s (chuyển động kế tiếp)
    k = (t + hat * 0.9) % (chu_ky_chop + 0.4 * math.sin(hat))
    chop = 0.12 > k                       # chớp mắt ~0,12 s, chu kỳ lệch theo nhân vật
    return dict(sq=sq, dy=dy, ndy=ndy, chop=chop)
