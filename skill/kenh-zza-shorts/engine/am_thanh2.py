"""Âm thanh lớp (ĐX05; Duet viết 19/12, Xưởng thêm nền khác và giọng riêng từng nhân vật):
NỀN KHÔNG GIAN + TIẾNG ĐỘNG khớp hình + "GIỌNG" nhân vật tổng hợp + NHẠC nhỏ, có KHOẢNG LẶNG ở cú gag.
Không dùng giọng người thật hay nhạc của ai: mọi âm tự tổng hợp bằng numpy.

    import am_thanh2 as A2
    A2.tron(out_wav, dur, su_kien=[(giây, 'cheo'), (giây, 'hoang@nep'), ...], nhac_wav='music.wav',
            lang=[(6.95, 8.5)], nen_kieu='cho_noi')     # lang: các đoạn tắt nhạc (khoảng lặng hài)
Âm có: cheo, bom (nước bắn lớn), go (gõ gỗ), rung_cay, vut (nhảy), roi (huýt rơi), oa, hayza, hoang, hihi, haha, ting, pop, e (khách gọi).
Giọng riêng: thêm '@<nhân vật>' sau tên âm giọng (oa, hayza, hoang, hihi, haha, e): gao, nep, caphe, giot – xem GIONG_NV.
Nền: nen_kieu = 'cho_noi' (nước vỗ, chợ xa, chim) | 'dong_que' (gió lúa, chim) | 'mua' | 'bep' (lửa tí tách) | None (không nền).
"""
import numpy as np, wave

SR = 44100
R = np.random.default_rng(11)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _loc(x, lo=None, hi=None):
    """Lọc dải bằng FFT (lo/hi Hz)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    if lo:
        m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))


def _formant(x, fs, bw=1.0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = sum(a * np.exp(-0.5 * ((f - fc) / (fc * 0.09 * bw)) ** 2) for fc, a in fs) + 0.02
    return np.fft.irfft(X * m, len(x))


def _giong(f0, dur, nguyen_am='a', run=0.0, mo=0.03):
    """Giọng hoạt hình: răng cưa có cao độ trượt f0(t) qua 3 formant nguyên âm, rung nhẹ."""
    t = _t(dur); f = f0(t) * (1 + 0.025 * np.sin(2 * np.pi * 6 * t) + run * np.sin(2 * np.pi * 28 * t))
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1) - 1
    F = {'a': [(800, 1), (1250, 0.6), (2600, 0.25)], 'o': [(500, 1), (900, 0.6), (2400, 0.15)],
         'e': [(450, 1), (2100, 0.55), (2800, 0.25)], 'i': [(300, 1), (2600, 0.5), (3300, 0.3)]}[nguyen_am]
    s = _formant(saw, F)
    env = np.minimum(1, t / mo) * np.minimum(1, (dur - t) / 0.06)
    s = s * env
    return s / (np.max(np.abs(s)) + 1e-9)


def cheo():
    t = _t(0.32); n = R.normal(0, 1, len(t))
    tom = np.sin(2 * np.pi * np.cumsum(260 * np.exp(-t * 9) + 90) / SR) * np.exp(-t * 16)
    xi = _loc(n, 900, 5000) * np.exp(-t * 11) * (1 - np.exp(-t * 200))
    return 0.55 * tom + 0.5 * xi


def bom():
    t = _t(1.1); n = R.normal(0, 1, len(t))
    s = _loc(n, 300, 7000) * (np.exp(-t * 4.5) * (1 - np.exp(-t * 90)))
    s += 0.9 * np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 6) + 50) / SR) * np.exp(-t * 9)
    for k in range(10):   # giọt rơi lách tách
        i = int(R.uniform(0.25, 0.95) * SR); d = _t(0.05)
        if i + len(d) < len(s):
            s[i:i + len(d)] += 0.25 * np.sin(2 * np.pi * R.uniform(900, 1800) * d * (1 + 3 * d)) * np.exp(-d * 90)
    return s / np.max(np.abs(s))


def go():
    t = _t(0.25)
    s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((420, 1, 30), (1030, 0.5, 45), (2210, 0.25, 70)))
    return s / np.max(np.abs(s))


def rung_cay():
    t = _t(0.7); f = 180 * (1 + 0.08 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.8


def vut():
    t = _t(0.38); n = R.normal(0, 1, len(t))
    env = np.sin(np.pi * t / 0.38) ** 2
    return _loc(n, 600, 3500) * env * 0.9


def roi():
    t = _t(0.6); f = 1500 * np.exp(-t * 2.2)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.03) * np.minimum(1, (0.6 - t) / 0.05) * 0.45


def oa():
    return _giong(lambda t: 280 + 520 * np.clip(t / 0.4, 0, 1) ** 1.5, 0.6, 'o') * 0.8


def hayza():
    return np.concatenate([_giong(lambda t: 380 + 80 * t, 0.12, 'a'), np.zeros(int(0.02 * SR)),
                           _giong(lambda t: 460 + 200 * np.clip(t / 0.2, 0, 1), 0.26, 'a')]) * 0.85


def hoang():
    """"Hả?!" – lên giọng gắt, run."""
    return _giong(lambda t: 260 + 820 * np.clip(t / 0.3, 0, 1) ** 0.7, 0.5, 'a', run=0.025, mo=0.01)


def hihi():
    out = []
    for i in range(4):
        out += [_giong(lambda t, i=i: 700 - 40 * i + 900 * t, 0.09, 'i') * (1 - 0.12 * i), np.zeros(int(0.06 * SR))]
    return np.concatenate(out) * 0.7


def haha():
    out = []
    for i in range(5):
        out += [_giong(lambda t, i=i: 520 - 30 * i - 600 * t, 0.11, 'a') * (1 - 0.1 * i), np.zeros(int(0.07 * SR))]
    return np.concatenate(out) * 0.75


def ting():
    t = _t(0.9)
    s = np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 2349 * t) * np.exp(-t * 3)
    return s * np.exp(-t * 4) * (1 - np.exp(-t * 400)) * 0.5


def pop():
    t = _t(0.12); f = 380 + 1400 * (t / 0.12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38) * 0.8


def e():
    return _giong(lambda t: 240 + 220 * np.clip(t / 0.15, 0, 1), 0.3, 'e') * 0.6


BANK = dict(cheo=cheo, bom=bom, go=go, rung_cay=rung_cay, vut=vut, roi=roi, oa=oa, hayza=hayza, hoang=hoang,
            hihi=hihi, haha=haha, ting=ting, pop=pop, e=e)
AM_GIONG = ('oa', 'hayza', 'hoang', 'hihi', 'haha', 'e')

# Giọng riêng từng nhân vật (Xưởng 19/12): hệ số cao độ. Đọc lại mẫu nhanh/chậm hơn nên giọng cao thì
# cũng nói nhanh hơn, giọng trầm nói chậm hơn – hợp tính cách nhân vật.
GIONG_NV = dict(gao=1.0,      # Hạt Gạo: giọng chuẩn, trong
                nep=0.86,     # Hạt Nếp: trầm hơn, chậm rãi
                caphe=0.74,   # Hạt Cà Phê: trầm, lừ đừ buồn ngủ
                giot=1.3)     # Giọt Mưa: cao, lanh lảnh, nhanh


def am(ten):
    """Lấy âm theo tên, hỗ trợ 'hihi@nep' (giọng riêng nhân vật)."""
    goc, _, nv = ten.partition('@')
    s = BANK[goc]()
    if nv and goc in AM_GIONG and GIONG_NV[nv] != 1.0:
        s = np.interp(np.arange(0, len(s) - 1, GIONG_NV[nv]), np.arange(len(s)), s)
    return s


# ---------------------------------------------------------------- nền không gian
def _chim(s, dur, thua=2.5, to=0.03):
    n = len(s)
    for k in range(int(dur / thua)):
        i = int(R.uniform(0, max(0.01, dur - 0.4)) * SR); d = _t(0.09)
        for j in range(2):
            ii = i + j * int(0.12 * SR)
            ch = np.sin(2 * np.pi * np.cumsum(3200 + 900 * np.sin(np.pi * d / 0.09)) / SR) * np.sin(np.pi * d / 0.09)
            m = max(0, min(len(d), n - ii)); s[ii:ii + m] += to * ch[:m]
    return s


def nen_cho_noi(dur):
    """Nền không gian: nước vỗ mạn (nhiễu trầm nhấp nhô), chợ xa (rì rầm dải giữa), chim hót thưa."""
    n = int(dur * SR); t = np.arange(n) / SR
    nuoc = _loc(R.normal(0, 1, n), 80, 700) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.45 * t + 1) ** 2)
    cho = _loc(R.normal(0, 1, n), 300, 1600)
    cho *= np.clip(np.convolve(R.normal(0.5, 0.6, n // 2000 + 2), np.ones(3) / 3, 'same'), 0, 1).repeat(2000)[:n] * 0.5
    s = nuoc / np.std(nuoc) * 0.06 + cho / (np.std(cho) + 1e-9) * 0.018
    return _chim(s, dur)


def nen_dong_que(dur):
    """Đồng quê: gió lùa lúa (nhiễu dải giữa, phồng xẹp chậm) + chim thưa."""
    n = int(dur * SR); t = np.arange(n) / SR
    gio = _loc(R.normal(0, 1, n), 250, 2500)
    gio *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.18 * t + 0.7) ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t))
    return _chim(gio / (np.std(gio) + 1e-9) * 0.04, dur, thua=1.8, to=0.035)


def nen_mua(dur):
    """Mưa: rào đều dải cao + hạt nước lộp độp ngẫu nhiên."""
    n = int(dur * SR)
    rao = _loc(R.normal(0, 1, n), 1500, 9000); s = rao / (np.std(rao) + 1e-9) * 0.035
    for k in range(int(dur * 14)):
        i = int(R.uniform(0, dur) * SR); d = _t(0.03)
        m = max(0, min(len(d), n - i))
        s[i:i + m] += 0.05 * R.uniform(0.3, 1) * np.sin(2 * np.pi * R.uniform(1200, 3000) * d[:m]) * np.exp(-d[:m] * 160)
    return s


def nen_bep(dur):
    """Bếp: lửa củi tí tách + ù nhẹ của nồi."""
    n = int(dur * SR); t = np.arange(n) / SR
    s = 0.012 * np.sin(2 * np.pi * 110 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t))
    s += _loc(R.normal(0, 1, n), 200, 1200) * 0.01
    for k in range(int(dur * 9)):
        i = int(R.uniform(0, dur) * SR); L = int(0.004 * SR); m = max(0, min(L, n - i))
        s[i:i + m] += 0.08 * R.uniform(0.2, 1) * R.normal(0, 1, m) * np.exp(-np.arange(m) / (0.0008 * SR))
    return s * 4.0          # đưa về cùng mức với các nền khác (~0,03 RMS)


NEN = dict(cho_noi=nen_cho_noi, dong_que=nen_dong_que, mua=nen_mua, bep=nen_bep)


def _doc(p):
    with wave.open(p, 'rb') as w:
        ch, n = w.getnchannels(), w.getnframes()
        d = np.frombuffer(w.readframes(n), np.int16).astype(np.float32).reshape(-1, ch) / 32767
    return d.mean(axis=1)


def tron(out_wav, dur, su_kien, nhac_wav=None, lang=(), nhac=0.32, nen=1.0, dong=0.8, nhac_mang=None, ne=0.6, nen_kieu='cho_noi'):
    """nhac_mang: mảng nhạc mono (vd. nhac_hatgao.tao) thay cho nhac_wav. ne: nhạc tự hạ khi nhân vật 'nói' (0,4 = còn 60 %).
    nen_kieu: 'cho_noi' | 'dong_que' | 'mua' | 'bep' | None."""
    n = int(dur * SR); L = np.zeros(n); Rr = np.zeros(n)
    if nen_kieu:
        b = NEN[nen_kieu](dur)[:n] * nen
        L += b; Rr += np.roll(b, 300)
    if nhac_wav is not None or nhac_mang is not None:
        m = (nhac_mang if nhac_mang is not None else _doc(nhac_wav))[:n]; m = np.pad(m, (0, n - len(m)))
        g = np.ones(n)
        for a, z in lang:   # khoảng lặng: tắt nhạc nhanh (60 ms), mở lại mềm (250 ms)
            i, j = int(a * SR), int(z * SR)
            g[i:j] = 0; f1 = int(0.06 * SR); g[max(0, i - f1):i] = np.linspace(1, 0, min(f1, i))
            f2 = int(0.25 * SR); g[j:j + f2] = np.linspace(0, 1, len(g[j:j + f2]))
        ne_g = np.ones(n)          # né giọng nhân vật: hạ nhạc (ne=0,6 ≈ -8 dB), dốc vào 30 ms, ra 150 ms
        for ev in su_kien:
            if ev[1].partition('@')[0] in AM_GIONG:
                i, j = int(ev[0] * SR), int((ev[0] + len(am(ev[1])) / SR) * SR); ne_g[max(0, i):j] = 1 - ne
        blk = SR // 1000; nb = n // blk + 1; muc = ne_g[::blk][:nb]; ra_ = np.ones(len(muc)); cur = 1.0
        for q in range(len(muc)):            # bám đường bao theo khối 1 ms: hạ trong 30 ms, trả lại trong 150 ms
            cur += (muc[q] - cur) * (1 / 30 if muc[q] < cur else 1 / 150); ra_[q] = cur
        ne_g = np.interp(np.arange(n), np.arange(len(ra_)) * blk, ra_)
        g *= ne_g
        L += m * g * nhac; Rr += m * g * nhac
    for ev in su_kien:
        at, ten = ev[0], ev[1]; gain = ev[2] if len(ev) > 2 else 1.0; pan = ev[3] if len(ev) > 3 else 0.0
        s = am(ten) * dong * gain * (0.7 if ten in ('go', 'pop', 'cheo', 'ting') else 1.0); i = int(at * SR)
        if i >= n:
            continue
        j = min(n, i + len(s))
        L[i:j] += s[:j - i] * (1 - max(0, pan)); Rr[i:j] += s[:j - i] * (1 + min(0, pan))
    st = np.stack([L, Rr], 1); st *= 0.9 / (np.max(np.abs(st)) + 1e-9)
    with wave.open(out_wav, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
