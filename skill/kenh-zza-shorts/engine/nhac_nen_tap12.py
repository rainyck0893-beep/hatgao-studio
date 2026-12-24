"""Nhạc Tập 12 cho kịch bản bản 8: bài 3 "Xe Đẩy Leng Keng" (anh Minh chọn 23/12), xếp lại cho phim 32 giây. 120 BPM, 1 phách = 0,5 giây.
Thay cho ep12_nhac.py (31 giây), vì file đó theo mốc giây của bản kịch bản cũ.
    PYTHONPATH=<engine có nhac_tap12.py, nhac_nhay.py, am_thanh2.py> python3 nhac_nen_tap12.py ra.wav        # chỉ nhạc
Trong file tập: import nhac_nen_tap12 as E12, nhac_nhay as NN; m = E12.ban(); m.them('sfx', …, giây); m.them('giong', …, giây); NN.ghi(E12.phoi(m), 'nhac.wav')
  0–4 K chữ ký, cắt ở TUA LẠI 1,25–2   4–12 A hũ men, hai lần thử   12–20 B mỏng: nhốt nhà, vách đổ, lộ bánh   20–28 A2 đầy: ăn nhà   28–32 K: hạt men cuối, về khung đầu
IM: nhạc tắt hẳn ở 13,5–14,5 và 16,25–17,0; hạ nhỏ 25,75–27. Đã đo mức to nhỏ, chưa ai nghe bằng tai."""
import sys, numpy as np
import nhac_nhay as N, am_thanh2 as A2, nhac_tap12 as T12
IM = ((1.25, 2.0, 0.0), (13.5, 14.5, 0.0), (16.25, 17.0, 0.0), (25.75, 27.0, .3)); DINH = (14.5, 17.0)      # (từ, đến, còn lại); DINH: hai cú lớn


def ban(im=IM, ro=False):
    A2.RL = np.random.default_rng(1203); m, _ = T12.bai3(('K', 'A', 'B', 'A2', 'K'), **(dict(ro=True) if ro else {})); t = np.arange(m.n) / N.SR; g = np.ones(m.n)
    for a, b, con in im: g = np.minimum(g, np.interp(t, [a - .03, a, b - .01, b], [1, con, con, 1]))
    for q in ('trong', 'bass', 'nhac', 'giai'):
        if q in m.k: m.k[q] *= g
    m.gui *= g; return m


def phoi(m, **k): return N.phoi_cuoi(m, **({'nin': DINH} | T12.PHOI[3] | k))


if __name__ == '__main__': N.ghi(phoi(ban()), sys.argv[1])
