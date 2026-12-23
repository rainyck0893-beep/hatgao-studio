"""Đo ba bài nghe thử và so với bài Tiệc, bài Tập 10. Chạy trong engine/:
  PYTHONPATH=. python3 ../../../thu_nghiem/nhac_tap11/do_nhac.py <thư mục wav: b1, b2, b3, tiec, muoi>"""
import os, sys, re, ast, numpy as np, scipy.signal as sg, scipy.io.wavfile as wf, pathlib
import nhac_tap11 as T
w = sys.argv[1]; SR = 44100
def rd(p): return wf.read(p)[1].astype(float) / 32768
def st(x): 
    y = x.mean(1); n = 2048; f, t, S = sg.stft(y, SR, nperseg=n, noverlap=n - 512); M = np.abs(S) ; P2 = M ** 2; tot = P2.sum()
    c = (P2.sum(1) * f).sum() / tot; lo = P2[f < 150].sum() / tot; hi = P2[f > 300].sum() / tot; cao = P2[f > 5000].sum() / tot
    fl = np.maximum(0, np.diff(np.log1p(300 * M), axis=1)).sum(0); fl -= sg.medfilt(fl, 41); fl = np.maximum(fl, 0); ac = np.correlate(fl, fl, 'full')[len(fl) - 1:]; hz = SR / 512
    pk = sg.find_peaks(fl, height=np.percentile(fl, 80), distance=5)[0]
    ch = np.zeros(12); 
    for i, ff in enumerate(f):
        if 100 < ff < 3000: ch[int(round(69 + 12 * np.log2(ff / 440))) % 12] += P2[i].sum()
    cr = np.abs(y).max() / np.sqrt((y ** 2).mean())
    ro = [round(ac[int(round(p * hz))] / ac[0], 2) for p in (.5, .6, .4, 16 / 30)]
    return f'trong tâm phổ {c:5.0f} Hz | <150 Hz {lo * 100:4.1f}% | >300 Hz {hi * 100:4.1f}% | >5 kHz {cao * 100:4.2f}% | điểm gõ/giây {len(pk) / (len(y) / SR):4.1f} | đỉnh/TB {cr:4.1f} | tự lặp ở .5/.6/.4/.533 s {ro} | nốt mạnh {"".join(["C C#D D#E F F#G G#A A#B "[2*i:2*i+2] for i in np.argsort(-ch)[:5]])}'
for k in ('tiec', 'muoi', 'b1', 'b2', 'b3'): print(k, st(rd(f'{w}/{k}.wav')))
# so giai điệu: chuỗi (quãng, tỉ lệ độ dài) – đoạn trùng dài nhất
src = open(os.path.join(os.path.dirname(T.__file__), 'bai_tiec.py')).read(); L = {k: ast.literal_eval(re.search(rf'^{k} = (\[.*?\])', src, re.M).group(1)) for k in ('A', 'B', 'B2')}
M = {'tiệc/tập 10 A': L['A'], 'tiệc B': L['B'], 'tiệc B2': L['B2'], 'chữ ký': [(0, 67, 2), (2, 72, 2), (4, 74, 3), (7, 79, 4), (11, 76, 1), (12, 74, 1), (13, 67, 4)],
     'bài 1': T.H1A + [(b + 8, *r) for b, *r in T.H1B], 'bài 2': T.V2A, 'bài 3': T.S3A}
q = lambda c: [b[1] - a[1] for a, b in zip(c, c[1:])]
def chung(a, b):
    m = 0
    for i in range(len(a)):
        for j in range(len(b)):
            k = 0
            while i + k < len(a) and j + k < len(b) and a[i + k] == b[j + k]: k += 1
            m = max(m, k)
    return m
ks = list(M)
for a in ('bài 1', 'bài 2', 'bài 3'): print(a, 'số quãng liên tiếp trùng dài nhất:', {b: chung(q(M[a]), q(M[b])) for b in ks if b != a})
# kiểm cao độ giai điệu trong bản trộn: nốt viết có phải đỉnh phổ gần đó không
def kiem(y, ds, ten):
    sai = []; ok = 0
    for t, n, d in ds:
        s = y[int((t + .03) * SR):int((t + .03 + max(.12, min(d, .3))) * SR)]; Z = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 17)); f = np.fft.rfftfreq(1 << 17, 1 / SR); f0 = T.mf(n)
        z = Z[(f > f0 * 2 ** (-.5 / 12)) & (f < f0 * 2 ** (.5 / 12))].max(); near = Z[(f > f0 * 2 ** (-6 / 12)) & (f < f0 * 2 ** (6 / 12))].max(); g = f[(f > f0 * .94) & (f < f0 * 1.06)][Z[(f > f0 * .94) & (f < f0 * 1.06)].argmax()]
        if z >= .6 * near: ok += 1
        else: sai.append((round(t, 2), n, round(z / near, 2)))
    print(ten, f'nốt giai điệu nổi rõ {ok}/{len(ds)}', sai[:8])
sw = lambda b: (np.floor(b) + ((b % 1) / .5 * .62 if b % 1 <= .5 else .62 + (b % 1 - .5) / .5 * .38)) * .6
kiem(rd(f'{w}/b1.wav').mean(1), [(sw(b), n, d * .6) for b, n, d, k in T.H1A + [(b + 8, *r) for b, *r in T.H1B] if k != 'len'], 'bài 1')
kiem(rd(f'{w}/b2.wav').mean(1), [(b * .4, n, d * .4) for b, n, d in T.V2A], 'bài 2'); kiem(rd(f'{w}/b2.wav').mean(1), [(9.6 + b * .4, n, d * .4) for b, n, d in T.V2B], 'bài 2 B')
kiem(rd(f'{w}/b3.wav').mean(1), [(k * T.K3, n, d * T.K3) for k, n, d in T.S3A], 'bài 3'); kiem(rd(f'{w}/b3.wav').mean(1), [(64 * T.K3 + k * T.K3, n, d * T.K3) for k, n, d in T.S3B], 'bài 3 B')
