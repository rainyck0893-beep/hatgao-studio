"""ĐO ÂM NHƯ NGHE TRÊN LOA ĐIỆN THOẠI (Lớp âm thanh 23/12) – chạy: python3 do_loa_dien_thoai.py a.mp4 b.wav … [--moc 14.0,20.0] [--json ra.json]
Nghe bằng số đo, không thay tai người. Hai lần đo trên cùng một file:
  1. BẢN GỐC (tai nghe): LUFS, LRA, đỉnh thật, độ nảy.
  2. BẢN QUA LOA MÔ PHỎNG: cộng về 1 kênh, cắt trầm bậc 4 dưới 400 Hz, nhô nhẹ quanh 3 kHz, cắt trên 10 kHz.
     Dựa trên số đo loa của 5 máy điện thoại (Audiokinetic: máy Android bắt đầu lên từ ~220 Hz, iPhone 7 Plus từ ~400 Hz, tất cả tụt trên 10 kHz).
     Lấy mốc 400 Hz là trường hợp khó; máy tốt hơn nghe được nhiều trầm hơn.
Cách đọc:
  hut_loa   : loa điện thoại làm bài nhỏ đi bao nhiêu LU. Càng gần 0 càng ít mất. Dưới -4: tiếng dồn quá nhiều vào trầm.
  hut_mono  : mất bao nhiêu LU khi cộng hai kênh. Dưới -1,5: hai kênh triệt nhau.
  nay       : độ nảy, chênh dB giữa đầu tiếng gõ (10 ms) và nền quanh nó (400 ms), nghe trên loa. Cao = trống, tiếng gõ bật ra; thấp = bẹp, lì.
  tram_nghe : phần 150–400 Hz so với 40–150 Hz (dB). Cao = bè trầm có hoạ âm nên loa nhỏ vẫn nghe ra nốt.
  day       : số hoạ âm/đỉnh phổ nghe được (cách đỉnh không quá 40 dB, 300–9000 Hz) trung bình mỗi lát 46 ms. Cao = tiếng dày.
  doi_mau   : phổ đổi nhiều hay ít trong lúc ngân (độ lệch chuẩn dB từng dải theo thời gian ngắn). Thấp = tiếng "điện tử" đứng yên.
  chat      : dải 2,5–5 kHz so với 500–2000 Hz (dB). Trên 0: dễ chói tai trên điện thoại.
  rong      : hai bên so với giữa (dB) trên 300 Hz. -20 trở xuống: gần như một kênh.
  --moc     : với từng mốc giây, độ to 1 s trước mốc và đỉnh độ to trong 0,5 s sau mốc (cú gag nổi hơn nền bao nhiêu LU).
"""
import sys, os, json, subprocess, re, tempfile
import numpy as np, scipy.signal as sg
from scipy.ndimage import uniform_filter1d, median_filter
SR = 44100


def doc(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).T.astype(np.float64)
def bq(loai, f, db=0.0, q=.707):
    """Bộ lọc bậc hai theo công thức Audio EQ Cookbook (Bristow-Johnson)."""
    A = 10 ** (db / 40); w = 2 * np.pi * f / SR; c, a = np.cos(w), np.sin(w) / (2 * q)
    if loai == 'dinh': b, d = [1 + a * A, -2 * c, 1 - a * A], [1 + a / A, -2 * c, 1 - a / A]
    elif loai == 'ke_cao':
        s = 2 * np.sqrt(A) * a; b = [A * ((A + 1) + (A - 1) * c + s), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - s)]; d = [(A + 1) - (A - 1) * c + s, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - s]
    return np.r_[np.array(b) / d[0], 1, d[1] / d[0], d[2] / d[0]][None]
def loc(x, lo=None, hi=None, n=4):
    if lo: x = sg.sosfilt(sg.butter(n, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = sg.sosfilt(sg.butter(n, hi, 'lp', fs=SR, output='sos'), x)
    return x
def loa(st):
    """Âm sau loa điện thoại mô phỏng, một kênh."""
    return loc(sg.sosfilt(bq('dinh', 3000, 4, .9), st.mean(0)), 400, 10000)
def _k():
    K = np.tan(np.pi * 1681.974450955533 / SR); Q = .7071752369554196; V = 10 ** (3.999843853973347 / 20); B = V ** .4996667741545416; a = 1 + K / Q + K * K
    s1 = [(V + B * K / Q + K * K) / a, 2 * (K * K - V) / a, (V - B * K / Q + K * K) / a, 1, 2 * (K * K - 1) / a, (1 - K / Q + K * K) / a]
    K = np.tan(np.pi * 38.13547087602444 / SR); Q = .5003270373238773; a = 1 + K / Q + K * K; return np.array([s1, [1, -2, 1, 1, 2 * (K * K - 1) / a, (1 - K / Q + K * K) / a]])
_K = _k()      # bộ lọc K của ITU-R BS.1770, tính lại cho 44,1 kHz
def k_loc(x): return sg.sosfilt(_K, x)
def muc_to(x, cua=.4, buoc=.1):
    """Độ to từng cửa sổ (LUFS), x (kênh, n) hoặc (n,). Một kênh tính như phát ra hai loa để so được với bản hai kênh."""
    x = np.atleast_2d(x); x = np.vstack([x, x]) if len(x) == 1 else x; y = k_loc(x) ** 2; c = np.concatenate([np.zeros((2, 1)), np.cumsum(y, 1)], 1); w, b = int(cua * SR), int(buoc * SR)
    i = np.arange(0, max(1, x.shape[1] - w), b); return -.691 + 10 * np.log10(((c[:, i + w] - c[:, i]) / w).sum(0) + 1e-12)
def lufs(x):
    m = muc_to(x); m = m[m > -70]; g = lambda v: 10 * np.log10(np.mean(10 ** (v / 10))); return g(m[m > g(m) - 10]) if len(m) else -70.
def lra(x):
    s = muc_to(x, 3.0, .1); s = s[s > -70]; g = 10 * np.log10(np.mean(10 ** (s / 10))); s = s[s > g - 20]; return float(np.percentile(s, 95) - np.percentile(s, 10)) if len(s) > 3 else 0.
def dinh_that(x): return 20 * np.log10(np.abs(sg.resample_poly(x, 4, 1, axis=1)).max() + 1e-9)
def nay(x):
    e = x ** 2; a = np.sqrt(np.maximum(0, uniform_filter1d(e, 441)))[::220]; b = np.sqrt(np.maximum(0, uniform_filter1d(e, 17640)))[::220] + 1e-6
    r = 20 * np.log10(a / b + 1e-6); r = r[b > np.percentile(b, 90) * .1]; p = sg.find_peaks(r, distance=16)[0]; return float(np.percentile(r[p], 75)) if len(p) else 0.
def pho(x):
    f, t, S = sg.stft(x, SR, nperseg=2048, noverlap=1024); D = 20 * np.log10(np.abs(S) + 1e-7); on = D.max(0) > D.max() - 35; D = D[:, on]; m = (f > 300) & (f < 9000); d = D[m]
    pk = (d[1:-1] > d[:-2]) & (d[1:-1] >= d[2:]) & (d[1:-1] > d.max(0) - 40); nen = median_filter(d, (15, 1))[1:-1]; day = (pk & (d[1:-1] > nen + 6)).sum(0).mean()
    bang = np.array([10 * np.log10((10 ** (D[(f >= a) & (f < b)] / 10)).sum(0) + 1e-12) for a, b in ((300, 600), (600, 1200), (1200, 2400), (2400, 4800), (4800, 9000))]); tuong = bang - bang.mean(0)
    k = 9; doi = np.mean([tuong[:, i:i + k].std(1).mean() for i in range(0, max(1, tuong.shape[1] - k), k)]); return float(day), float(doi)
def do(p, moc=()):
    x = doc(p) if isinstance(p, str) else p; m = x.mean(0); L = loa(x); fr, P = sg.welch(m, SR, nperseg=8192); e = lambda a, b: 10 * np.log10(P[(fr >= a) & (fr < b)].sum() + 1e-15); G, S = loc(m, 300), loc((x[0] - x[1]) / 2, 300)
    fl, Q = sg.welch(L, SR, nperseg=8192); el = lambda a, b: 10 * np.log10(Q[(fl >= a) & (fl < b)].sum() + 1e-15); I, IL = lufs(x), lufs(L); d, q = pho(L)
    r = dict(dai=x.shape[1] / SR, lufs=I, lra=lra(x), dinh=dinh_that(x), loa_lufs=IL, hut_loa=IL - I, hut_mono=lufs(m) - I, loa_lra=lra(L), nay=nay(L), tram_nghe=e(150, 400) - e(40, 150), day=d, doi_mau=q,
             chat=el(2500, 5000) - el(500, 2000), rong=10 * np.log10((S ** 2).mean() / (G ** 2).mean() + 1e-9))
    M = muc_to(L, .2, .02); r['moc'] = []
    for t in moc: i = int(t / .02); r['moc'].append((t, float(10 * np.log10(np.mean(10 ** (M[max(0, i - 60):max(1, i - 10)] / 10)))), float(M[max(0, i - 4):i + 25].max())))
    return r


if __name__ == '__main__':
    a = sys.argv[1:]; moc = []; ra = None
    if '--moc' in a: i = a.index('--moc'); moc = [float(v) for v in a[i + 1].split(',')]; del a[i:i + 2]
    if '--json' in a: i = a.index('--json'); ra = a[i + 1]; del a[i:i + 2]
    R = {p: do(p, moc) for p in a}; k = [q for q in next(iter(R.values())) if q != 'moc']; print(f"{'file':34s}" + ''.join(f'{q:>10s}' for q in k))
    for p, r in R.items():
        print(f'{os.path.basename(p)[:33]:34s}' + ''.join(f'{r[q]:10.2f}' for q in k))
        for t, tr, dn in r['moc']: print(f'      mốc {t:6.2f} s: trước {tr:6.1f} LUFS, cú đánh {dn:6.1f} LUFS, nổi hơn {dn - tr:+5.1f} LU')
    if ra: json.dump(R, open(ra, 'w'), ensure_ascii=False, indent=1)
