"""Tiếng cho clip mẫu 6,4 giây: một đoạn nhạc nhún 120 BPM cùng mốc tiếng động. Bản TRƯỚC và SAU dùng chung y hệt."""
import sys, numpy as np; from scipy.io import wavfile
import nhac_hatgao as N, sfx
SR = N.SR; D = 6.4; G = np.zeros(int(SR * (D + 3)))
def dat(x, t, a=1.0): i = int(t * SR); x = np.asarray(x, float) * a; n = min(len(x), len(G) - i); G[i:i + n] += x[:n]
GIAI = [(0, 67), (.5, 69), (.75, 72), (1, 74), (1.5, 72), (2, 69), (2.5, 67), (2.75, 69), (4.75, 74), (5.25, 72), (5.5, 74), (5.75, 79)]
for t, m in GIAI: dat(N.dan_kim(m, .7), t)
for i in range(13):
    t = i * .5
    if 3.0 <= t < 4.7: continue                    # nhạc ngưng để nghe xoài rung, rơi, trúng nón
    dat(N.trong_lan(1.0 if i % 2 == 0 else 1.5, .34 if i % 2 == 0 else .2), t); dat(N.bass(43 if i % 4 < 2 else 38, .45, .2), t)
    dat(N.cac_trong(.12), t + .25)
dat(sfx.whoosh(), 3.05, .25); dat(sfx.whoosh(), 3.48, .4); dat(N.trong_lan(.7, .8), 3.75); dat(sfx.boing(), 3.77, .55); dat(sfx.plink(), 4.70, .5); dat(N.trong_lan(1.2, .4), 4.70)
G = G[:int(SR * D)]; k = int(.12 * SR); G[-k:] *= np.linspace(1, 0, k); G = np.tanh(G / np.abs(G).max() * 1.6) * .7
wavfile.write(sys.argv[1], SR, (np.repeat(G[:, None], 2, 1) * 32767).astype(np.int16))
