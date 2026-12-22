"""Đổi 12 câu cửa miệng (giọng gốc của anh Minh) thành giọng em bé bằng bộ phân tích–tổng hợp WORLD (pyworld).
Khác bản +6 cũ: cao độ và khoang miệng (formant) chỉnh RIÊNG, nên cao độ lên đúng tầm trẻ nhỏ mà tiếng không bị kiểu sóc chuột.
  python3 giong_em_be.py <thư mục goc> <thư mục ra> <cao độ Hz> <hệ số formant> <cao độ tiếng la Hz>
Mức 1 (anh Minh chọn 22/12): 320 1.34 540. Chỉ cần khi làm lại thư viện câu; cần thư viện pyworld và scipy.
Thư mục vào, ra để NGOÀI kho: file giọng không được commit lên kho công khai."""
import sys, os, wave
import numpy as np
try:
    import pyworld as pw
except ImportError:
    sys.exit('giong_em_be.py cần thư viện pyworld (chỉ dùng khi làm lại thư viện câu giọng).')
from scipy.signal import butter, sosfiltfilt
SR = 44100; NHANH, NGU_DIEU = 1.08, 1.18            # nói nhanh 8 %, ngữ điệu lên xuống rộng 18 %


def doc(p):
    with wave.open(p) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768


def doi(x, dich, al):
    f0, t = pw.harvest(x, SR, f0_floor=70, f0_ceil=620, frame_period=5.0); f0 = pw.stonemask(x, f0, t, SR)
    sp, ap = pw.cheaptrick(x, f0, t, SR), pw.d4c(x, f0, t, SR)
    k = np.arange(sp.shape[1]); nguon = np.clip(k / al, 0, k[-1])
    sp = np.exp(np.array([np.interp(nguon, k, r) for r in np.log(sp + 1e-16)])); ap = np.clip(np.array([np.interp(nguon, k, r) for r in ap]), 0, 1)
    v = f0 > 0; med = np.median(f0[v]); g = np.where(v, dich * (np.where(v, f0, med) / med) ** NGU_DIEU, 0.0)
    g[v] = np.clip(g[v], dich * 0.68, dich * 1.75)
    n = int(len(f0) / NHANH); q = np.minimum(len(f0) - 1, (np.arange(n) * NHANH)); i = np.round(q).astype(int)
    y = pw.synthesize(g[i].copy(order='C'), sp[i].copy(order='C'), ap[i].copy(order='C'), SR, 5.0)
    y = sosfiltfilt(butter(2, 170, 'high', fs=SR, output='sos'), y)                                    # bớt dải trầm
    y = y + 0.35 * sosfiltfilt(butter(1, [2500, 7000], 'band', fs=SR, output='sos'), y)               # thêm độ trong
    y *= 10 ** (-16 / 20) / np.sqrt((y[np.abs(y) > 0.02 * np.abs(y).max()] ** 2).mean()); m = np.abs(y).max()
    if m > 0.89:
        y = np.tanh(y / m * 1.3) / np.tanh(1.3) * 0.89
    f = int(0.012 * SR); y[:f] *= np.linspace(0, 1, f); y[-2 * f:] *= np.linspace(1, 0, 2 * f)
    return y


if __name__ == '__main__':
    vao, ra, dich, al, la = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6]); os.makedirs(ra, exist_ok=True)
    for f in sorted(os.listdir(vao)):
        if f.endswith('.wav'):
            y = doi(doc(os.path.join(vao, f)), la if 'a_a_a' in f else dich, al)
            with wave.open(os.path.join(ra, f), 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
