"""NHẠC NHẢY HẠT GẠO (Duet 22/12) – bộ nhạc cụ điện tử + dân gian tự tổng hợp cho các tập có nhảy. Không dùng mẫu thu hay nhạc của ai.
120 BPM: 1 phách = 0,5 s = 15 khung; 1 ô nhịp = 2,0 s; lưới móc kép 0,125 s.
Giai điệu gốc là CHỮ KÝ Hạt Gạo (Sol–Đô–Rê–SOL–Mi–Rê) đổi sang nhịp nhảy đảo phách.
    import nhac_nhay as NN
    m = NN.Ban(32.0)                         # bản phối dài 32 s, 5 kênh con: trong, bass, nhac, giong, sfx
    m.them('trong', NN.kick(), 2.0, 0.9)     # thêm âm ở giây 2,0
    NN.la(...)                               # giọng "la" em bé hát theo nốt; NN.hat_cau(...) câu cửa miệng hát đúng nốt
    L = m.tron(kick_moc=[...])               # sidechain theo trống, vang, nén nhẹ → mảng (2, n)
Giọng hát (la, hat_cau, cau, hey, reo) lấy phổ từ file giọng cửa miệng NGOÀI kho (HATGAO_GIONG_GOC, mặc định trong /mnt/project-files)
và cần pyworld. Thiếu một trong hai thì tự hát bằng giọng tổng hợp am_thanh2: đúng nốt, đúng nhịp, chỉ khác chất giọng. co_giong() cho biết.
Bản nhạc có giọng thật không được commit lên kho công khai."""
import numpy as np, scipy.signal as sg, scipy.io.wavfile as wf, warnings, os
warnings.filterwarnings('ignore')
SR = 44100
P = 0.5; O = 2.0; K = 0.125          # phách, ô nhịp, móc kép
R = np.random.default_rng(22)
GIONG = os.environ.get('HATGAO_GIONG_GOC', '/mnt/project-files/hatgao/giong/cua_mieng/goc/')


def mf(m): return 440.0 * 2 ** ((m - 69) / 12)
def T_(d): return np.arange(int(d * SR)) / SR
def loc(x, lo=None, hi=None, bac=2):
    if lo: x = sg.sosfilt(sg.butter(bac, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = sg.sosfilt(sg.butter(bac, min(hi, 20000), 'lp', fs=SR, output='sos'), x)
    return x
def dinh(x, a=1.0): return a * x / (np.max(np.abs(x)) + 1e-9)
def ra(x, d=0.01):
    n = min(len(x), int(d * SR)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); return x


# ------------------------------------------------------------------ trống
def kick(nang=1.0):
    t = T_(0.36 + 0.25 * (nang - 1)); f = 46 + 120 * np.exp(-t * 34) + 260 * np.exp(-t * 180)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8.5 / nang) + 0.25 * R.normal(0, 1, len(t)) * np.exp(-t * 420)
    return ra(dinh(np.tanh(2.2 * s)), 0.03)
def bum():
    """Cú dậm của Trâu: trống cái + đất rung."""
    t = T_(1.5); f = 34 + 95 * np.exp(-t * 9) + 200 * np.exp(-t * 90)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6)
    s = np.tanh(2.6 * s) + 0.5 * loc(R.normal(0, 1, len(t)), 60, 900) * np.exp(-t * 7) + 0.35 * loc(R.normal(0, 1, len(t)), 1500, 6000) * np.exp(-t * 22)
    return ra(dinh(s), 0.1)
def vo_tay():
    t = T_(0.28); n = R.normal(0, 1, len(t)); e = np.zeros(len(t))
    for d in (0, .011, .021, .033): i = int(d * SR); e[i:] = np.maximum(e[i:], np.exp(-(t[:len(t) - i]) * (260 if d < .03 else 17)))
    return dinh(loc(loc(n, 850), None, 5200) * e)
def snare():
    t = T_(0.2); return dinh(loc(R.normal(0, 1, len(t)), 1200, 9000) * np.exp(-t * 24) + 0.8 * np.sin(2 * np.pi * np.cumsum(190 + 90 * np.exp(-t * 60)) / SR) * np.exp(-t * 26))
def hat(mo=False):
    t = T_(0.24 if mo else 0.05); return dinh(loc(R.normal(0, 1, len(t)), 7200, 14000, 3) * np.exp(-t * (13 if mo else 75)))
def lac_tay():
    t = T_(0.09); return dinh(loc(R.normal(0, 1, len(t)), 4200, 9500) * np.sin(np.pi * np.clip(t / 0.09, 0, 1)) ** 1.5)
def bup():      # búng tay
    t = T_(0.12); return dinh(loc(R.normal(0, 1, len(t)), 1700, 3600) * np.exp(-t * 70) + 0.3 * np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 90))
def tom(m=48):
    t = T_(0.34); return dinh(np.sin(2 * np.pi * np.cumsum(mf(m) * (1 + 0.6 * np.exp(-t * 26))) / SR) * np.exp(-t * 11) + .15 * R.normal(0, 1, len(t)) * np.exp(-t * 200))
def chuong_trau(cao=1.0):
    """Chuông tre đeo cổ Trâu, dùng như cowbell: "lốc cốc"."""
    t = T_(0.24); s = sum(a * np.sin(2 * np.pi * f * cao * t) * np.exp(-t * d) for f, a, d in ((587, 1, 24), (880, .8, 27), (1490, .35, 40), (2310, .15, 60)))
    return dinh(s * (1 - np.exp(-t * 3000)))
def chum(d=1.8):
    t = T_(d); s = loc(R.normal(0, 1, len(t)), 3800, 15000) * np.exp(-t * 2.6)
    s += .25 * sum(np.sin(2 * np.pi * f * t + R.uniform(0, 6)) for f in (4120, 5310, 6177, 7433)) / 4 * np.exp(-t * 4); return ra(dinh(s), .2)


# ------------------------------------------------------------------ nhạc cụ
def bass(m, d, loe=1.0):
    t = T_(d); ph = np.cumsum(np.full(len(t), mf(m))) / SR
    s = (2 * (ph % 1) - 1) * .7 + np.sign(np.sin(2 * np.pi * ph)) * .3
    lo = loc(s, None, 260, 2); hi = loc(s, 200, 1900, 2) * np.exp(-t * 13)          # thân trầm + "bật" lọc mở nhanh
    x = lo * 1.1 + hi * .8 * loe + .5 * np.sin(2 * np.pi * ph)
    return ra(np.tanh(1.5 * x) * np.minimum(1, t / .004) * np.exp(-t * 1.6), .012)
def trung(m, amp=1.0):
    """Đàn t'rưng (ống tre gõ): hoạ âm gỗ lệch, tắt nhanh, có tiếng dùi."""
    t = T_(0.55); f = mf(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .42 * np.sin(2 * np.pi * 2.99 * f * t) * np.exp(-t * 22) + .22 * np.sin(2 * np.pi * 5.1 * f * t) * np.exp(-t * 45)
    return amp * dinh(s + .22 * loc(R.normal(0, 1, len(t)), 700, 5000) * np.exp(-t * 260))
def tranh(m, d=1.0, nhan=0.0):
    """Đàn tranh: dây gảy Karplus–Strong, nhấn luyến lên từ dưới `nhan` cung."""
    n = int(d * SR); f = mf(m); N = int(SR / f)
    x = loc(R.normal(0, 1, N), None, 7500); b = np.zeros(n); b[:N] = x - x.mean()
    y = sg.lfilter([1], np.r_[1, np.zeros(N - 1), -.4985, -.4985], b)
    t = np.arange(n) / SR
    if nhan:
        w = np.cumsum(2 ** (-nhan / 12 * np.exp(-t * 28))); y = np.interp(w, np.arange(n), y)
    return ra(dinh(loc(y, 180)) * np.exp(-t * 2.4), .02)
def sao(cac_not, rung=.014):
    """Sáo trúc điện tử: [(midi, giây)], luyến liền."""
    f = np.concatenate([np.full(int(d * SR), mf(m)) for m, d in cac_not]); n = len(f); t = np.arange(n) / SR
    k = int(.03 * SR); f = np.convolve(np.pad(f, (k, k), 'edge'), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), 'valid')[:n]
    e = np.concatenate([np.minimum(1, T_(d) / .018) * np.minimum(1, (d - T_(d)) / .035) * (.75 + .25 * np.exp(-T_(d) * 5)) for _, d in cac_not])[:n]
    ph = 2 * np.pi * np.cumsum(f * (1 + rung * np.sin(2 * np.pi * 5.6 * t))) / SR
    s = np.sin(ph) + .33 * np.sin(2 * ph) + .16 * np.sin(3 * ph) + .05 * np.sin(4 * ph)
    return dinh((s + .16 * loc(R.normal(0, 1, n), 2000, 7000)) * e)
def hop_am(nots, d, sang=3800, tat=0.0):
    """Hợp âm răng cưa dày (7 lớp lệch tông), trả về (2, n)."""
    t = T_(d); o = np.zeros((2, len(t)))
    for m in nots:
        for q, dt in enumerate((-.11, -.06, -.025, 0, .03, .07, .12)):
            ph = mf(m + dt) * t + R.random(); s = 2 * (ph % 1) - 1; pn = (q - 3) / 3 * .8
            o[0] += s * (1 - pn) / 2; o[1] += s * (1 + pn) / 2
    o = np.stack([loc(x, 220, sang) for x in o]); e = np.minimum(1, t / .006) * np.minimum(1, (d - t) / .02) * np.exp(-t * tat)
    return o / (np.max(np.abs(o)) + 1e-9) * e
def bau_buon(cac=((79, .5), (76, .35), (74, .35), (67, .9))):
    """Đàn bầu than: các nốt luyến chậm, nốt cuối trượt hụt xuống."""
    f = np.concatenate([np.full(int(d * SR), mf(m)) for m, d in cac]); n = len(f); k = int(.09 * SR)
    f = np.convolve(np.pad(f, (k, k), 'edge'), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), 'valid')[:n]; t = np.arange(n) / SR
    c = n - int(cac[-1][1] * SR); f[c:] *= 2 ** (-6 / 12 * np.linspace(0, 1, n - c) ** 2.2)
    ph = 2 * np.pi * np.cumsum(f * (1 + .02 * np.sin(2 * np.pi * 5 * t))) / SR
    return dinh((np.sin(ph) + .3 * np.sin(2 * ph) + .1 * np.sin(3 * ph)) * np.minimum(1, t / .02) * np.minimum(1, (n / SR - t) / .25))


# ------------------------------------------------------------------ giọng hát (WORLD, từ giọng cửa miệng của Hạt Gạo)
_W = {}; _BAO = []
def co_giong():
    """True nếu hát được bằng giọng cửa miệng thật (có file giọng và pyworld)."""
    if not os.path.exists(os.path.join(GIONG, '01_ua.wav')): ly = 'không có file giọng'
    else:
        try: import pyworld; return True
        except ImportError: ly = 'chưa có thư viện pyworld'
    if not _BAO: _BAO.append(ly); print(f'nhac_nhay: {ly}, hát bằng giọng tổng hợp.')
    return False
def _hat_tong_hop(cac_not, am='a', vuot=1.2, k=1.0):
    """Giọng hát tổng hợp (am_thanh2._giong): [(midi, giây)], mỗi nốt luyến nhẹ từ dưới lên. k: đọc lại nhanh hơn (sáng giọng), giữ đúng nốt và độ dài."""
    import am_thanh2 as A2
    o = []
    for m, d in cac_not:
        n = int(round(d * 200)) * SR // 200; x = A2._giong(lambda t, m=m: mf(m) / k * 2 ** (-vuot / 12 * np.exp(-t * 34)), max(.09, d * k), am)
        x = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x) if k != 1 else x
        x = np.pad(x, (0, max(0, n - len(x))))[:n]; e = min(n, int(.02 * SR)); x[-e:] *= np.linspace(1, 0, e); o.append(x)
    return dinh(loc(np.concatenate(o), 220))
def _phan_tich(ten):
    if ten not in _W:
        import pyworld as pw
        sr, x = wf.read(os.path.join(GIONG, ten + '.wav')); x = x.astype(float) / 32768; x = x if x.ndim == 1 else x.mean(1)
        x = np.ascontiguousarray(loc(x, 70)); f0, tt = pw.harvest(x, sr, f0_floor=65, f0_ceil=500, frame_period=5.0)
        _W[ten] = (f0, pw.cheaptrick(x, f0, tt, sr), pw.d4c(x, f0, tt, sr))
    return _W[ten]
def _formant(sp, k):
    n = sp.shape[1]; i = np.clip(np.arange(n) / k, 0, n - 1); lo = i.astype(int); hi = np.minimum(lo + 1, n - 1); w = i - lo
    return np.ascontiguousarray(np.exp(np.log(sp[:, lo] + 1e-16) * (1 - w) + np.log(sp[:, hi] + 1e-16) * w))
def hat_cau(ten, am_tiet, formant=1.34, rung=.012, vuot=2.0):
    """Hát một câu cửa miệng: am_tiet = [(giây đầu, giây cuối trong bản gốc, midi, độ dài hát)]. Mỗi âm tiết co giãn vừa ô nhịp, giữ phụ âm đầu."""
    if not co_giong(): return _hat_tong_hop([(m, d) for _, _, m, d in am_tiet], vuot=vuot, k=1.15)
    import pyworld as pw
    f0, sp, ap = _phan_tich(ten); S, A, F = [], [], []; truoc = None
    for a, b, m, d in am_tiet:
        i0, i1 = int(a * 200), int(b * 200); n = max(4, int(round(d * 200))); dau = min(12, (i1 - i0) // 3)      # 60 ms phụ âm đầu giữ tốc độ
        idx = np.r_[i0 + np.arange(min(dau, n)), np.linspace(i0 + dau, i1 - 1, max(0, n - dau))].astype(int)[:n]; idx = np.clip(idx, 0, len(f0) - 1)
        S.append(sp[idx]); A.append(ap[idx]); t = np.arange(n) / 200
        f = mf(m) * 2 ** (-vuot / 12 * np.exp(-t * 30)) * (1 + rung * np.sin(2 * np.pi * 5.8 * t) * np.clip((t - .12) / .15, 0, 1))
        if (f0[idx][:dau] == 0).any(): f = np.where(np.arange(n) < dau, np.where(f0[idx] == 0, 0, f), f)
        F.append(f); truoc = m
    S, A, F = _formant(np.concatenate(S), formant), _formant(np.concatenate(A), formant), np.concatenate(F)
    y = pw.synthesize(np.ascontiguousarray(F), S, np.clip(A, 0, 1), SR, 5.0); y = loc(y, 200)
    # san đều từng âm tiết
    o = np.zeros(len(y)); i = 0
    for *_, d in am_tiet:
        n = int(round(d * 200)) * SR // 200; z = y[i:i + n].copy(); r = np.sqrt(np.mean(z ** 2)) + 1e-6; z *= .2 / r
        k = min(len(z), int(.02 * SR)); z[-k:] *= np.linspace(1, 0, k); o[i:i + len(z)] = z; i += n
    return dinh(o)
def la(cac_not, formant=1.36, seed=0, chu='l', nguon=('01_ua', .22, .34)):
    """Giọng "la" em bé hát: cac_not [(midi, dài giây)]. Phổ nguyên âm a lấy từ giọng Hạt Gạo; đầu mỗi nốt có âm l mềm."""
    if not co_giong(): return _hat_tong_hop(cac_not, k=formant / 1.18)
    import pyworld as pw
    rr = np.random.default_rng(seed); f0, sp, ap = _phan_tich(nguon[0]); a, b = int(nguon[1] * 200), int(nguon[2] * 200)
    s0 = np.exp(np.log(sp[a:b] + 1e-16).mean(0)); a0 = ap[a:b].mean(0); fr = np.linspace(0, SR / 2, len(s0)); s0 = s0 * (1 + 5 * np.clip((fr - 600) / 900, 0, 1)) ** 2 / 6      # sáng hơn, đỡ 'ù'
    S, A, F, E = [], [], [], []
    for m, d in cac_not:
        n = int(round(d * 200)); t = np.arange(n) / 200
        F.append(mf(m + rr.normal(0, .06)) * 2 ** (-1.2 / 12 * np.exp(-t * 34)) * (1 + .012 * np.sin(2 * np.pi * (5.4 + rr.random()) * t + rr.random() * 6) * np.clip((t - .1) / .2, 0, 1)))
        q = np.clip(t / .055, 0, 1)[:, None]                 # l → a: phổ tối rồi mở
        toi = 1 / (1 + (fr / 700) ** 4); g = toi * (1 - q) + q; S.append(s0[None] * np.maximum(g, 1e-3) ** 2); A.append(np.repeat(a0[None], n, 0))
        E.append(np.minimum(1, (.35 + .65 * t / .05)) * np.minimum(1, (d - t) / .04) * (.8 + .2 * np.exp(-t * 6)))
    y = pw.synthesize(np.concatenate(F), _formant(np.concatenate(S), formant), np.clip(_formant(np.concatenate(A), formant), 0, 1), SR, 5.0)
    e = np.concatenate(E); y = y[:len(e) * SR // 200] * np.interp(np.arange(min(len(y), len(e) * SR // 200)) / SR * 200, np.arange(len(e)), e)
    return dinh(loc(y, 220))
def cau(ten, k=1.0):
    """Câu cửa miệng (nói) của Hạt Gạo, giọng em bé mức 1; k > 1 cao và nhanh hơn, < 1 trầm và chậm hơn."""
    p = os.path.join(GIONG, '..', 'hatgao', ten + '.wav')
    if os.path.exists(p): x = wf.read(p)[1].astype(float) / 32768
    else:
        import giong_cua_mieng as GC; x = GC._tong_hop(GC._ten(ten))
    return dinh(x if k == 1 else np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x))
def hey(cao=0, seed=0):
    """Cả nhóm hô "HÂY!": 4 giọng la ngắn hơi trượt xuống."""
    o = np.zeros(int(.4 * SR))
    for q, (m, fm) in enumerate(((60, 1.12), (64, 1.3), (67, 1.42), (72, 1.55))):
        s = la([(m + cao, .3)], fm, seed + q); s = s * np.exp(-np.arange(len(s)) / SR * 5); i = int(.006 * q * SR); o[i:i + len(s)] += s[:len(o) - i] * .5
    n = loc(R.normal(0, 1, len(o)), 1200, 5000) * np.exp(-np.arange(len(o)) / SR * 14); return dinh(o + .12 * n)
def reo(d=1.6, seed=3):
    """Khán giả reo: đám đông giọng a lệch nhau + hơi."""
    rr = np.random.default_rng(seed); n = int(d * SR); o = np.zeros(n)
    for q in range(16):
        m0 = rr.uniform(60, 77); L = rr.uniform(.4, .95) * d; s = la([(m0, L * .4), (m0 + rr.uniform(1, 5), L * .6)], rr.uniform(1.05, 1.55), seed + q); i = int(rr.uniform(0, .25) * d * SR)
        k = min(len(s), n - i); o[i:i + k] += s[:k] * rr.uniform(.4, 1)
    t = np.arange(n) / SR; h = loc(rr.normal(0, 1, n), 900, 5500); return dinh((dinh(o) + .35 * dinh(h)) * np.minimum(1, t / .12) * np.minimum(1, (d - t) / (d * .55)))
def de(d=1.9, seed=5):
    """Dế kêu trong đêm vắng."""
    t = T_(d); s = np.sin(2 * np.pi * 4350 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * (np.sin(2 * np.pi * 1.35 * t + .3) > .1); return loc(s, 2500) * np.minimum(1, t / .1) * np.minimum(1, (d - t) / .15)
def len_day(d, f0=300, f1=4200):
    """Tiếng dâng: nhiễu + còi trượt lên."""
    t = T_(d); q = t / d; n = R.normal(0, 1, len(t)); o = np.zeros(len(t)); B = 1024
    for i in range(0, len(t), B):
        c = f0 * (f1 / f0) ** q[i]; sos = sg.butter(1, [c * .7, min(c * 1.5, 19000)], 'bp', fs=SR, output='sos'); a = max(0, i - 2000); o[i:i + B] = sg.sosfilt(sos, n[a:i + B])[i - a:]
    return dinh((dinh(o) + .25 * np.sin(2 * np.pi * np.cumsum(180 * (6 ** q)) / SR)) * q ** 1.6)
def tua(x, ra_d=.62):
    """Tua lại: đoạn âm chạy ngược, nhanh dần (đưa vào mảng (2, n))."""
    n = int(ra_d * SR); L = x.shape[1]; w = L - 1 - (np.linspace(0, 1, n) ** 1.5) * (L - 1); return np.stack([np.interp(w, np.arange(L), c) for c in x]) * np.minimum(1, np.linspace(1, 0, n) * 8)
def dung_dia(x, d=.45):
    """Đĩa dừng: âm chậm dần, trầm dần rồi tắt."""
    n = int(d * SR); q = np.arange(n) / n; w = np.cumsum((1 - q) ** 1.4); w = np.clip(w, 0, x.shape[1] - 1); return np.stack([np.interp(w, np.arange(x.shape[1]), c) for c in x]) * (1 - q ** 3)


# ------------------------------------------------------------------ bản phối
class Ban:
    KENH = ('trong', 'bass', 'nhac', 'giong', 'sfx')
    def __init__(s, dur):
        s.n = int(dur * SR); s.k = {q: np.zeros((2, s.n)) for q in s.KENH}; s.gui = np.zeros((2, s.n))
    def them(s, kenh, x, t, a=1.0, pan=0.0, vang=0.0):
        x = np.stack([x, x]) if x.ndim == 1 else x; i = int(round(t * SR))
        if i >= s.n: return
        x = x[:, max(0, -i):s.n - i] * a; i = max(0, i); g = np.array([[min(1, 1 - pan)], [min(1, 1 + pan)]]); y = x * g
        if kenh == 'giai' and kenh not in s.k: s.k[kenh] = np.zeros((2, s.n))      # kênh giai điệu riêng (24/12): phoi_cuoi giữ nó nổi trên phần đệm
        s.k[kenh][:, i:i + y.shape[1]] += y
        if vang: s.gui[:, i:i + y.shape[1]] += y * vang
    def tron(s, kick_moc=(), muc=None, bom=.62):
        """kick_moc: giây các cú trống cái → bass và nhạc 'thở' theo (sidechain). muc: hệ số từng kênh."""
        muc = dict(trong=1, bass=1, nhac=1, giong=1, sfx=1) | (muc or {}); g = np.ones(s.n); L = int(.26 * SR)
        d = 1 - bom * (1 - np.clip(np.arange(L) / L, 0, 1) ** .7)
        for t in kick_moc:
            i = int(t * SR); j = min(s.n, i + L)
            if i < s.n: g[i:j] = np.minimum(g[i:j], d[:j - i])
        t = T_(1.1); ir = np.stack([loc(np.random.default_rng(q).normal(0, 1, len(t)), 350, 7500) * np.exp(-t * 5.2) for q in (1, 2)]); ir[:, :int(.012 * SR)] = 0
        vang = np.stack([sg.fftconvolve(s.gui[q], ir[q])[:s.n] for q in (0, 1)]); vang *= .9 / 40
        o = s.k['trong'] * muc['trong'] + s.k['bass'] * g * muc['bass'] + (s.k['nhac'] + s.k.get('giai', 0)) * g * muc['nhac'] + s.k['giong'] * muc['giong'] + s.k['sfx'] * muc['sfx'] + vang * (.5 + .5 * g)
        return o
def sang_tran(o, db=2.5, f=4500, giua=5.0):
    """Nâng dải cao (kệ cao): bài nghe sáng, rõ hơn trên loa điện thoại."""
    o = o + np.stack([loc(c, 1700, 5200) for c in o]) * (10 ** (giua / 20) - 1)      # dải giữa cao: giai điệu không chìm trên loa nhỏ
    return o + np.stack([loc(c, f) for c in o]) * (10 ** (db / 20) - 1)
def hoan_thien(o, tran=.92, day=1.0):
    """Nén bus nhẹ + bão hoà mềm; đỉnh = tran."""
    o = np.stack([loc(c, 28) for c in o]); e = np.sqrt(sg.lfilter([1 - .9995], [1, -.9995], (o ** 2).mean(0))) + 1e-4
    th = np.percentile(e, 70); gg = np.minimum(1, (th / e) ** .45); o = o * gg; o = o / (np.percentile(np.abs(o), 99.7) + 1e-9) * .95 * day
    o = np.tanh(o * 1.05); return o / np.max(np.abs(o)) * tran
def ghi(o, p): wf.write(p, SR, (np.clip(o.T, -1, 1) * 32767).astype(np.int16))


# ================================================================== BỘ DÀY (Lớp âm thanh 23/12)
# Nhạc cụ giàu hoạ âm, phòng vang và bộ phối cuối cân theo loa điện thoại. Bài cũ không gọi tới thì âm ra y như trước.
# Bộ này có nguồn ngẫu nhiên riêng (_RD): thêm nốt mới không làm lệch chuỗi ngẫu nhiên R của các bài cũ.
# Bài mới: NN.lam_moi(12) ở đầu → m.them('nhac', NN.day2(67, .8, .7), t, …) → o = NN.phoi_cuoi(m) → NN.ghi(o, 'nhac.wav')
# nang (0..1) là lực đánh: mạnh hơn thì SÁNG hơn chứ không chỉ to hơn. Mỗi lần gọi khác nhau một chút như người chơi.
_RD = np.random.default_rng(2312); _VANG = {}
def lam_moi(seed=2312):
    """Đặt lại nguồn ngẫu nhiên của bộ dày: gọi ở đầu bài để mỗi lần xuất ra giống nhau."""
    global _RD; _RD = np.random.default_rng(seed)
def lech(a=.004): return float(_RD.normal(0, a))                       # lệch nhịp tự nhiên, giây
def _mode(F, A, D, tw, t):
    """Tổng các mode tắt dần: tần số F, biên A, tốc độ tắt D (1/giây). tw: thời gian đã uốn (nhấn, luyến)."""
    o = np.zeros(len(t))
    for f, a, k in zip(F, A, D):
        if f < 17000 and a > 1e-4: o += a * np.sin(2 * np.pi * f * tw + _RD.uniform(0, .6)) * np.exp(-t * k)
    return o
THAN = {      # mode của thùng đàn (Hz, biên, tốc độ tắt): lệch nhau, không theo hoạ âm, nên tiếng "có gỗ"
    'guitar': ((98, .8, 16), (171, .75, 22), (277, .7, 28), (412, .6, 36), (585, .5, 45), (830, .42, 58), (1160, .36, 75), (1710, .28, 95), (2450, .22, 125), (3300, .16, 160)),
    'tranh': ((215, .5, 26), (338, .65, 32), (515, .7, 40), (770, .6, 52), (1130, .55, 66), (1640, .45, 85), (2310, .36, 110), (3250, .28, 150), (4400, .18, 190)),
    'kim': ((190, .5, 34), (305, .7, 44), (450, .75, 55), (690, .6, 70), (980, .55, 90), (1480, .5, 115), (2150, .36, 150), (3050, .24, 190))}
_IR = {}
def _than(x, ten, k=.9):
    if ten not in _IR:
        t = T_(.12); r = np.random.default_rng(len(ten)); _IR[ten] = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t * q) for f, a, q in THAN[ten]) * np.minimum(1, t / .0006)
    y = sg.fftconvolve(x, _IR[ten])[:len(x)]; return x + k * y * np.sqrt((x ** 2).sum() / ((y ** 2).sum() + 1e-12))
def day2(m, d=1.2, nang=.7, diem=.17, than='guitar', tat=1.0, nhan=0.0, cung=1.0):
    """Dây gảy theo mode: vị trí gảy `diem` khoét hoạ âm, dây cứng làm hoạ âm cao hơi lệch, hai phương rung tắt nhanh chậm khác nhau, có thùng đàn.
    than: 'guitar' | 'tranh' | 'kim'. nhan: luyến từ dưới lên bao nhiêu nửa cung. tat > 1: ngắt tiếng nhanh. cung: móng cứng (sáng)."""
    f = mf(m); t = T_(d); k = np.arange(1, max(3, int(min(46, 10500 / f))) + 1); B = 1.1e-4 * 2 ** ((m - 52) / 20); fk = k * f * np.sqrt(1 + B * k * k); dm = diem * (1 + _RD.normal(0, .06))
    A = np.abs(np.sin(np.pi * k * dm)) / k ** .85 / (1 + (k * f / ((900 + 5600 * nang ** 1.5) * cung)) ** 2); q = fk / 1000; D = tat * (1.5 + 1.0 * q + .30 * q * q); e = 2 ** ((.10 * nang * np.exp(-t * 22) - nhan * np.exp(-t * 26)) / 12)
    tw = np.cumsum(e) / SR; ce = 1 + _RD.normal(0, 2.0) / 1731; y = _mode(fk * ce, .62 * A, D * .62, tw, t) + _mode(fk * ce * 1.00045, .85 * A, D * 2.3, tw, t)
    y = _than(y, than); y = y / (np.abs(y).max() + 1e-9) + .16 * nang * loc(_RD.normal(0, 1, len(t)), 1800, 7000) * np.exp(-t * 420); return ra(dinh(loc(y, 70), .55 + .45 * nang), min(.05, d * .3))
def quat2(nots, xuong=True, d=.5, nang=.7, cham=.010, than='guitar', tat=2.4):
    """Quạt chả hợp âm, trả về (2, n). d ngắn + tat lớn = quạt chặn tiếng."""
    n = nots if xuong else nots[::-1]; o = np.zeros((2, int((d + cham * len(n) + .03) * SR)))
    for q, m in enumerate(n):
        s = day2(m, d, nang * (1 if xuong else .85) * _RD.uniform(.88, 1.05), .13, than, tat); i = int(q * cham * _RD.uniform(.8, 1.2) * SR); p = (q - len(n) / 2) * .12; o[0, i:i + len(s)] += s * (1 - p); o[1, i:i + len(s)] += s * (1 + p)
    return o / (np.abs(o).max() + 1e-9) * (.55 + .45 * nang)
def moc2(m, d=.8, nang=.7, dui=.5):
    """Mộc cầm: thanh gỗ hoạ âm 1 : 4 : 10, ống cộng hưởng nuôi nốt gốc vào chậm hơn, dùi mềm (0) đến cứng (1), tiếng gỗ khi chạm."""
    t = T_(d); f = mf(m) * (1 + _RD.normal(0, .0009)); h = np.clip(.25 + .5 * dui + .45 * (nang - .5), .08, 1.2); v = _RD.uniform(.75, 1.25, 4); k = 3.6 + f / 230
    s = _mode((f, 3.99 * f, 9.85 * f, 5.6 * f), (1, .42 * h * v[0], .20 * h * h * v[1], .06 * h * v[2]), (k * 1.7, 17 + f / 70, 48 + f / 40, 60), t, t); ong = .75 * np.sin(2 * np.pi * f * 1.0012 * t + .5) * np.exp(-t * k * .8) * (1 - np.exp(-t * 95))
    go_ = loc(_RD.normal(0, 1, len(t)), 260, 1400 + 3800 * h); return ra(dinh((s + ong) * np.minimum(1, t / .0009) + (.10 + .16 * h) * go_ * np.exp(-t * (150 + 160 * h)), .5 + .5 * nang), .04)
def thep2(m, d=.9, nang=.8):
    """Trống thép: hoạ âm 2, 3, 4 nở ra sau cú gõ, hai âm đơn sát nhau trao đổi năng lượng nên tiếng óng ánh và luôn đổi màu; các nốt bên cạnh ngân theo."""
    t = T_(d); f = mf(m) * (1 + .004 * nang * np.exp(-t * 30)); ph = 2 * np.pi * np.cumsum(f) / SR; r = _RD.uniform; no = 1 - np.exp(-t * r(38, 60)); s = np.sin(ph) * np.exp(-t * 4.4) + .30 * np.sin(1.0035 * ph + 1) * np.exp(-t * 3.4)
    for h, a, k, w in ((2.004, .72, 5.0, 5.5), (3.013, .34, 6.8, 7.5), (4.02, .26, 8.5, 9.), (5.07, .12, 13, 11.), (6.1, .08, 17, 13.)): s += a * (.55 + .6 * nang) * no * (1 + .45 * np.sin(2 * np.pi * w * r(.8, 1.2) * t + r(0, 6))) * np.sin(h * ph + r(0, 6)) * np.exp(-t * k)
    for q in (-5, 7, 12): s += .045 * np.sin(2 * np.pi * mf(m + q) * t + r(0, 6)) * (1 - np.exp(-t * 14)) * np.exp(-t * 3)
    go_ = .30 * np.sin(2 * np.pi * 4.6 * mf(m) * t) * np.exp(-t * 75) + .45 * loc(_RD.normal(0, 1, len(t)), 900, 6000) * np.exp(-t * 170); return ra(dinh(s * np.minimum(1, t / .0012) * (1 + .5 * np.exp(-t * 28)) + nang * go_, .5 + .5 * nang), .05)
def tram2(m, d=.5, nang=.8, tat=1.0, giat=0.0):
    """Bass dây có hoạ âm: gảy gần cần đàn, thêm nhánh bão hoà lệch để loa nhỏ nghe ra nốt. giat: tiếng giật dây kiểu funk (0..1)."""
    t = T_(d); f = mf(m); k = np.arange(1, 17); fk = k * f * np.sqrt(1 + 6e-5 * k * k); A = np.abs(np.sin(np.pi * k * .23)) / k ** (.75 if giat else .95) / (1 + (fk / (700 + 1500 * nang + 1800 * giat)) ** 2); D = tat * (2.2 + 2.0 * fk / 1000 + .6 * (fk / 1000) ** 2)
    y = _mode(fk, A, D, np.cumsum(2 ** (.18 * nang / 12 * np.exp(-t * 30))) / SR, t); y = y / (np.abs(y).max() + 1e-9); z = np.tanh(3.2 * y + .35) - np.tanh(.35); y = y + .42 * loc(z, 3.0 * f, 2600)
    if giat: y = y + .30 * giat * loc(_RD.normal(0, 1, len(t)), 1500, 6000) * np.exp(-t * 260) + .22 * giat * np.sin(2 * np.pi * 7.03 * f * t) * np.exp(-t * 38)
    return ra(dinh(y * np.minimum(1, t / .003), .55 + .45 * nang), min(.03, d * .25))
def xep(nots, d=.5, nang=.7, lech_cent=11.0, day_=False, mo=.016, that=False):
    """Đàn xếp (accordion) ba lưỡi gà kiểu musette: một đúng nốt, một cao, một thấp hơn `lech_cent`, nên tiếng rung óng. Kéo mạnh thì sáng hơn. nots: số midi hoặc danh sách hợp âm. Trả về (2, n).
    that=True (24/12): từng lưỡi gà lên tiếng lệch nhau, hơi tay kéo không đều, thùng gỗ, tiếng phím và hơi gió."""
    if that: return _xep_that(nots, d, nang, lech_cent, day_)
    nots = [nots] if np.isscalar(nots) else list(nots); t = T_(d); o = np.zeros((2, len(t))); p = np.minimum(1, t / mo) * np.minimum(1, (d - t) / .035) * (.80 + .20 * np.sin(np.pi * np.clip(t / max(d, .25), 0, 1))) * (1 + .03 * np.sin(2 * np.pi * 4.3 * t + _RD.uniform(0, 6)))
    for m in nots:
        for c, a, pan in ((0, 1, 0), (lech_cent, .8, .45), (-lech_cent, .8, -.45)) + (((-1200, .5, 0),) if day_ else ()):
            f = mf(m + (c + _RD.normal(0, .8)) / 100); k = np.arange(1, int(min(26, 8500 / f)) + 1); fk = k * f; E = k ** -.45 / (1 + (fk / 2700) ** 2) ** .8 * (1 + .5 * np.exp(-((fk - 900) / 350) ** 2) + .6 * np.exp(-((fk - 2100) / 600) ** 2)); pg = 2 * np.pi * f * (t - .0009 * np.exp(-t * 60)); f0 = _RD.uniform(0, 6)
            toi = np.zeros(len(t)); sg_ = np.zeros(len(t))
            for kk, e in zip(k, E): (toi if kk * f < 1300 else sg_).__iadd__(e * np.sin(kk * pg + kk * f0 + .3 * kk * kk))
            s = a * (toi * p + sg_ * p ** 2.4 * (.45 + .75 * nang)); o[0] += s * (1 - pan) / 1.4; o[1] += s * (1 + pan) / 1.4
    o /= np.abs(o).max() + 1e-9; return o * (.5 + .5 * nang) + .03 * nang * loc(_RD.normal(0, 1, len(t)), 900, 4500) * np.exp(-t * 170)
def _troi(n, hz, a):
    """Đường trôi ngẫu nhiên chậm (như hơi thở, tay người): n mẫu, đổi hướng khoảng `hz` lần mỗi giây, biên khoảng `a`."""
    k = max(4, int(n / SR * hz) + 4); return a * np.interp(np.arange(n), np.linspace(0, n, k), _RD.normal(0, 1, k))
def _thung(x, dinh_):
    """Thùng đàn, loa kèn: cộng các đỉnh cộng hưởng cố định [(Hz, độ rộng Hz, mức)]."""
    return x + sum(a * sg.lfilter(*sg.iirpeak(f, f / b, fs=SR), x) for f, b, a in dinh_)
def _xep_that(nots, d, nang, lech_cent, day_):
    nots = [nots] if np.isscalar(nots) else list(nots); t = T_(d); n = len(t); o = np.zeros((2, n))
    keo = (.78 + .22 * np.sin(np.pi * np.clip(t / max(d, .3), 0, 1)) + .16 * np.exp(-t * 16)) * (1 + _troi(n, 7, .07)); keo = np.maximum(keo, .05)             # lực kéo hộp hơi
    for m in nots:
        for c, a, pan in ((0, 1, 0), (lech_cent, .75, .5), (-lech_cent * .8, .7, -.5)) + (((-1200, .55, 0),) if day_ else ()):
            tre = _RD.uniform(0, .014); u = np.maximum(0, t - tre); mo = _RD.uniform(.010, .026); p = keo * (1 - np.exp(-u / mo)) ** 1.6 * np.minimum(1, (d - t) / .028)
            f = mf(m + (c + _RD.normal(0, 1.6)) / 100) * (1 - .0035 * (p - .8) - .006 * np.exp(-u * 45)) * (1 + _troi(n, 6, .0005)); ph = np.cumsum(f) / SR; f1 = f.mean(); k = np.arange(1, int(min(34, 9500 / f1)) + 1)
            E = k ** -.62 * (1 + .35 * np.cos(np.pi * k)) * _RD.uniform(.72, 1.28, len(k)); s = np.zeros(n)                                                        # lưỡi gà: hoạ âm lẻ chẵn không đều, mỗi lưỡi một khác
            for kk, e in zip(k, E): s += e * p ** (1 + .10 * (kk - 1) * (1.25 - nang)) * np.sin(2 * np.pi * kk * ph + .3 * kk * kk)
            o[0] += a * s * (1 - pan) / 1.4; o[1] += a * s * (1 + pan) / 1.4
    o = np.stack([loc(_thung(c, ((520, 260, .5), (1150, 420, .6), (2200, 800, .25))), 130, 5600) for c in o]); o /= np.abs(o).max() + 1e-9
    phim = loc(_RD.normal(0, 1, n), 700, 3800) * np.exp(-t * 260) + .7 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 90); gio = loc(_RD.normal(0, 1, n), 900, 5000) * keo * np.minimum(1, (d - t) / .03)
    return o * (.5 + .5 * nang) + .075 * phim + .010 * gio
LOA_KEN = {'ken_that': ((1150, 420, .9), (2350, 800, .8), (3600, 1200, .35)), 'tram_bong': ((480, 200, .7), (780, 300, .7), (1700, 700, .4))}
def _ken_that(cac_not, kieu, nang, so, tru):
    """Dàn kèn `so` người thổi cùng bè: mỗi người vào nhịp, cao độ, rung, hơi khác nhau; thổi mạnh thì hoạ âm cao bùng ra ở đầu nốt. Trả về (2, n)."""
    n = sum(int(round(d * SR)) for _, d in cac_not); o = np.zeros((2, n)); dau = next((m for m, _ in cac_not if m is not None), 60)
    for q in range(so):
        pan = 0 if so == 1 else (q / (so - 1) - .5) * 1.1; F, E, X = [], [], []; tr = dau; cent = _RD.normal(0, 5) * (q > 0)
        for i, (m, d) in enumerate(cac_not):
            L = int(round(d * SR)); t = np.arange(L) / SR
            if m is None: F.append(np.full(L, mf(tr))); E.append(np.zeros(L)); X.append(np.zeros(L)); continue
            tre = max(0, _RD.normal(.006, .005)) * (so > 1); u = np.maximum(0, t - tre); cuoi = d * (.80 if d < .3 else .93); lien = i > 0 and cac_not[i - 1][0] is not None and kieu == 'tram_bong'
            rung = .0065 * np.sin(2 * np.pi * _RD.uniform(4.9, 5.7) * t + _RD.uniform(0, 6)) * np.clip((t - .20) / .25, 0, 1); vuot = ((tr - m) * np.exp(-u * 38) if lien else -_RD.uniform(.5, 1.2) * np.exp(-u * 42)) + .22 * np.exp(-((u - .035) / .018) ** 2)
            f = mf(m + cent / 100) * 2 ** (vuot / 12) * (1 + rung); 
            if tru and i == len(cac_not) - 1: f = f * 2 ** (-tru / 12 * np.clip((t - cuoi * .55) / (cuoi * .45), 0, 1) ** 1.7)                                     # nốt cuối rơi xuống
            e = (1 - np.exp(-u / _RD.uniform(.010, .017))) * (.70 + .42 * np.exp(-u * 13) + .16 * np.clip(u / max(.2, d), 0, 1)) * np.clip((cuoi + .03 - t) / .045, 0, 1) * _RD.uniform(.9, 1.06)
            F.append(f); E.append(e); X.append(np.exp(-u * 120) * (u > 0)); tr = m
        f, e, x = np.concatenate(F), np.concatenate(E), np.concatenate(X); f = f * (1 + _troi(n, 9, .0011)); e = e * (1 + _troi(n, 11, .045)); e = np.maximum(e, 0); ph = 2 * np.pi * np.cumsum(f) / SR; f1 = float(np.median(f[e > .1])) if (e > .1).any() else float(f.mean())
        s = np.zeros(n); sac = (1450 if kieu == 'ken_that' else 620) * (.55 + .75 * nang)                                                                            # tần số gãy của phổ: thổi mạnh thì cao lên
        for k in range(1, int(min(30, 10500 / f1)) + 1):
            g = sac * (.45 + .75 * e); s += e / (1 + (k * f / g) ** 2) ** .85 * k ** .35 * np.sin(k * ph + .25 * k * k + q)
        s = _thung(s, LOA_KEN[kieu]); s = s / (np.abs(s).max() + 1e-9) + .07 * x * loc(_RD.normal(0, 1, n), 700, 4500) + .012 * e * loc(_RD.normal(0, 1, n), 1200, 7000); o[0] += s * min(1, 1 - pan); o[1] += s * min(1, 1 + pan)
    o = np.stack([loc(c, 160 if kieu == 'ken_that' else 70, 9500) for c in o]); return o / (np.abs(o).max() + 1e-9) * (.55 + .45 * nang)
def dong(cac_not, kieu='tuba', nang=.75, wah=0.0, so=3, tru=0.0):
    """Kèn đồng một bè: [(midi hoặc None, giây)]. Hơi mạnh thì hoạ âm cao nở ra. kieu 'tuba' (trầm, có hoạ âm cho loa nhỏ) | 'ken' (trumpet chặn tiếng). wah 0..1: "oa oa".
    24/12: 'ken_that' (dàn trumpet mở loa) | 'tram_bong' (trombone, luyến giữa các nốt): `so` người thổi lệch nhau, trả về (2, n); tru: nốt cuối rơi xuống bao nhiêu nửa cung."""
    if kieu in LOA_KEN: return _ken_that(cac_not, kieu, nang, so, tru)
    F, E = [], []; tr = next((m for m, _ in cac_not if m is not None), 48)
    for m, d in cac_not:
        n = int(round(d * SR)); t = np.arange(n) / SR
        if m is None: F.append(np.full(n, mf(tr))); E.append(np.zeros(n)); continue
        F.append(mf(m) * 2 ** (-.7 / 12 * np.exp(-t * 45))); tr = m; E.append(np.minimum(1, t / .022) * np.clip((d * .92 - t) / .035, 0, 1) * (.72 + .28 * np.exp(-t * 9)) * _RD.uniform(.92, 1.05))
    f, e = np.concatenate(F), np.concatenate(E); w = np.hanning(int(.016 * SR)); w /= w.sum(); f = np.convolve(np.pad(f, len(w), 'edge'), w, 'same')[len(w):-len(w)]; t = np.arange(len(f)) / SR; f = f * (1 + (.006 if kieu == 'ken' else .003) * np.sin(2 * np.pi * 5.2 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    ng_ = 420. if kieu == 'tuba' else 1500.; s = np.zeros(len(f)); hs = 14 if kieu == 'tuba' else 12
    for k in range(1, hs + 1): a = 1 / (1 + (k * np.median(f) / ng_) ** 2) ** .75; s += a * (e * nang * 1.25) ** (1 + .22 * (k - 1)) * np.sin(k * ph + .4 * k)
    s = s + .05 * e * loc(_RD.normal(0, 1, len(f)), 300, 2500 if kieu == 'tuba' else 6000)
    if kieu == 'ken': s = loc(s, 500) + .8 * loc(loc(s, 1100), None, 2600)
    if wah: g = .5 - .5 * np.cos(2 * np.pi * np.minimum(1, e * 1.1)); s = s * (1 - wah) + wah * (loc(s, None, 800) * (1 - g) + 1.5 * loc(s, 900, 3000) * g)
    return dinh(s, .55 + .45 * nang)
def dan_do(m, d=.9, nang=.7):
    """Đàn đồ chơi: thanh thép nhỏ hoạ âm lệch 1 : 2,76 : 5,4, búa nhựa gõ "tách", vỏ hộp gỗ."""
    t = T_(d); f = mf(m) * (1 + _RD.normal(0, .0018)); s = _mode((f, 1.004 * f, 2.76 * f, 5.4 * f, 8.9 * f), (1, .4, .38 * (.5 + nang), .20 * nang, .08 * nang), (4.2, 3.2, 8, 17, 30), t, t)
    return ra(dinh(_than(s * np.minimum(1, t / .0008) + .22 * loc(_RD.normal(0, 1, len(t)), 1200, 6500) * np.exp(-t * 330), 'kim', .35), .5 + .5 * nang), .05)
def kick2(nang=1.0):
    """Trống cái ba lớp: thân trầm cho tai nghe, "bộp" 270–680 Hz và tiếng dùi 2–4 kHz cho loa điện thoại."""
    t = T_(.34); r = _RD.normal(0, 1, len(t)); th = np.sin(2 * np.pi * np.cumsum(48 + 105 * np.exp(-t * 38)) / SR) * np.exp(-t * 10); bo = np.sin(2 * np.pi * np.cumsum(265 + 420 * np.exp(-t * 70)) / SR) * np.exp(-t * 27)
    return ra(dinh(np.tanh(1.25 * th + 1.0 * bo) + .45 * nang * loc(r, 1500, 4600) * np.exp(-t * 210), .6 + .4 * nang), .03)
def cajon(kieu='tum', nang=.8):
    """Trống hộp gỗ: 'tum' vỗ giữa mặt, 'chat' vỗ mép (dây rung rè), 'phot' chạm ngón nhẹ."""
    t = T_(.30 if kieu != 'phot' else .12); r = _RD.normal(0, 1, len(t)); v = _RD.uniform(.97, 1.03)
    if kieu == 'tum': s = np.sin(2 * np.pi * np.cumsum(v * (74 + 46 * np.exp(-t * 40))) / SR) * np.exp(-t * 13) + .55 * _mode((212 * v, 340 * v, 505 * v), (1, .6, .35), (32, 42, 60), t, t) + .25 * loc(r, 500, 3000) * np.exp(-t * 170)
    elif kieu == 'chat': s = .6 * _mode((235 * v, 418 * v, 690 * v, 1130 * v), (.8, 1, .7, .4), (40, 48, 62, 85), t, t) + .55 * loc(r, 1300, 7500) * (np.exp(-t * 55) + .22 * np.exp(-t * 15))
    else: s = .5 * _mode((430 * v, 760 * v), (1, .6), (90, 120), t, t) + .4 * loc(r, 1500, 6000) * np.exp(-t * 130)
    return ra(dinh(s * np.minimum(1, t / .0008), .5 + .5 * nang), .02)
def chat2(mo=False, nang=.7):
    """Chũm chọe nhỏ (hi-hat): sáu âm kim loại lệch tần + hơi, mỗi lần gõ khác nhau."""
    t = T_(.30 if mo else .07); s = sum(np.sign(np.sin(2 * np.pi * f * _RD.uniform(.985, 1.015) * t + _RD.uniform(0, 6))) for f in (2054, 3046, 3696, 5228, 5402, 8001)) / 6; s = loc(s + .7 * _RD.normal(0, 1, len(t)), 6200, 13500, 3)
    return ra(dinh(s * np.exp(-t * (11 if mo else _RD.uniform(48, 70))) * np.minimum(1, t / .0007), .45 + .55 * nang), .01)
def choi2(d=.20, nang=.6):
    """Chổi quét mặt trống: "xoẹt" rồi chạm."""
    t = T_(d); r = _RD.normal(0, 1, len(t)); q = np.minimum(1, t / .035) * np.exp(-t * 17); return ra(dinh(loc(r, 1500, 8000) * q + .5 * loc(r, 350, 1600) * np.exp(-t * 60), .5 + .5 * nang), .02)
def vo2(nguoi=6, nang=.8):
    """Vỗ tay tập thể: mỗi người một chất tay và lệch vài mili giây; trả về (2, n)."""
    t = T_(.26); o = np.zeros((2, len(t)))
    for _ in range(nguoi):
        c = _RD.uniform(850, 2100); i = int(abs(_RD.normal(0, .009)) * SR); x = loc(_RD.normal(0, 1, len(t) - i), c * .62, c * 1.9) * np.exp(-t[:len(t) - i] * _RD.uniform(45, 80)); p = _RD.uniform(-.7, .7); o[0, i:] += x * (1 - p); o[1, i:] += x * (1 + p)
    return o / (np.abs(o).max() + 1e-9) * (.5 + .5 * nang)


# ------------------------------------------------------------------ phòng vang: phản xạ sớm + mạng trễ hồi tiếp 8 đường (FDN)
PHONG = dict(bep=(.45, 5200, .55, 1.0), san=(.65, 6000, .35, 1.4), hoi_truong=(1.5, 5000, .22, 2.2))      # T60 giây, tắt dải cao, phần phản xạ sớm, cỡ phòng
def ir_phong(kieu='san'):
    """Đáp ứng phòng hai kênh, dài đúng T60. Làm một lần rồi nhớ."""
    if kieu in _VANG: return _VANG[kieu]
    t60, cao, som, co = PHONG[kieu]; n = int((t60 * 1.15 + .06) * SR); r = np.random.default_rng(77); D = (np.array([1021, 1237, 1429, 1583, 1777, 1949, 2131, 2347]) * co ** .5).astype(int); H = np.array([[1]])
    for _ in range(3): H = np.block([[H, H], [H, -H]])
    H = H / np.sqrt(8); g = 10 ** (-3 * D / SR / t60); a = np.exp(-2 * np.pi * cao / SR); X = np.zeros((8, n + D.max() + 1)); X[:, 0] = r.choice([-1, 1], 8); z = np.zeros((8, 1)); B = D.min(); Y = X.copy()
    for i in range(0, n, B):
        j = min(n, i + B); y = np.stack([Y[q, max(0, i - D[q]):max(0, j - D[q])] if i - D[q] >= 0 else np.r_[np.zeros(min(j - i, D[q] - i)), Y[q, 0:max(0, j - D[q])]] for q in range(8)])
        y, z = sg.lfilter([1 - a], [1, -a], y, axis=1, zi=z); Y[:, i:j] = X[:, i:j] + H @ (y * g[:, None])
    w = Y[:, :n]; o = np.stack([(w * np.array([1, -1, 1, 1, -1, 1, -1, 1])[:, None]).sum(0), (w * np.array([1, 1, -1, 1, 1, -1, -1, -1])[:, None]).sum(0)]); o[:, 0] = 0; o = np.stack([loc(c, 260, 9000) for c in o]); o /= np.sqrt((o ** 2).sum(1).mean())
    e = np.zeros((2, n))
    for c in (0, 1):
        for tt in np.sort(r.uniform(.006, .045 * co ** .5, 9)): e[c, int(tt * SR)] += r.choice([-1, 1]) * (.012 / (tt + .008))
    e = np.stack([loc(c, 200, 7500) for c in e]); e /= np.sqrt((e ** 2).sum(1).mean()); _VANG[kieu] = o * (1 - som) + e * som; return _VANG[kieu]


# ------------------------------------------------------------------ bộ phối cuối dùng chung cho mọi tập
def _db(x): return 10 ** (x / 20)
def _tron(g, vao=.03, ra_=.25):
    """Làm mềm đường tăng giảm âm lượng (mỗi điểm 5 ms): hạ TRƯỚC tiếng cần nhường, trả lại từ từ."""
    k = max(1, int(vao / .005)); g = np.minimum.reduce([np.roll(np.pad(g, (0, k), 'edge'), -i)[:len(g)] for i in range(k + 1)]); a = np.exp(-.005 / ra_); o = g.copy()
    for i in range(1, len(g)): o[i] = min(g[i], 1 - (1 - o[i - 1]) * a)
    return sg.filtfilt(np.ones(5) / 5, 1, o, padtype='constant') if len(o) > 20 else o
def _muc5(x, cua=.05):
    """Độ to từng 5 ms sau loa điện thoại (dB), cửa sổ `cua` giây."""
    import do_loa_dien_thoai as DL
    from scipy.ndimage import uniform_filter1d as uf
    y = uf(DL.k_loc(DL.loa(x)) ** 2, int(cua * SR))[::int(.005 * SR)]; return 10 * np.log10(np.maximum(y, 1e-10))
def gioi_han(o, tran=-2.2, nhin=.004):
    """Chặn đỉnh nhìn trước 4 ms, tính cả đỉnh giữa hai mẫu (đo ở 4 lần tần số lấy mẫu)."""
    from scipy.ndimage import minimum_filter1d as mf1, uniform_filter1d as uf
    p = np.abs(sg.resample_poly(o, 4, 1, axis=1)).max(0)[:o.shape[1] * 4].reshape(-1, 4).max(1); L = _db(tran - .15); g = np.minimum(1, L / (p + 1e-9)); k = int(nhin * SR); g = uf(uf(mf1(g, 2 * k + 1), k), k); return o * g
CAN = dict(nhac=0., bass=-10., trong=-8., giong=2.)     # mức mỗi kênh so với kênh nhạc, đo SAU loa điện thoại (LU). Bài Tiệc âm nhạc: trống -11, bass -25 (loa nhỏ không nghe ra)
def phoi_cuoi(m, muc=None, phong='san', vang=.5, kick_moc=(), bom=.25, noi=7.0, noi_giong=5.0, ha=10.0, nin=(), chat=-6.5, dich=-14.0, tran=-2.2, can=True, can_sfx=8.0, bao=False, canh=None, canh_muc=-17.0, giai_noi=7.0):
    """Bộ phối cuối cân theo loa điện thoại. m: Ban, hoặc dict {'trong','bass','nhac','giong','sfx': mảng (2, n)}. Trả về (2, n) đúng `dich` LUFS, đỉnh thật ≤ `tran` dBTP (-2,2: nén AAC làm đỉnh vọt thêm khoảng 1 dB).
    1 Bè trầm thêm nhánh hoạ âm 250–1000 Hz (dừng ở đó để không chen vào giai điệu) (bão hoà lệch) cho loa nhỏ. 2 can: tự kéo các kênh về mức CAN (tối đa ±8 dB), đo sau loa; muc: chỉnh thêm từng kênh (hệ số).
      can_sfx: tiếng động lớn nhất của tập được đặt cao hơn mức nhạc thường bấy nhiêu LU (None: giữ nguyên).
    3 Tiếng động (kênh sfx) được nhường chỗ: nhạc hạ xuống 30 ms TRƯỚC tiếng lớn cho tới khi tiếng đó nổi hơn nhạc `noi` LU, hạ tối đa `ha` dB, trả lại trong 0,25 s. Giọng tương tự với `noi_giong`.
      nin: các giây có cú gây cười lớn: nhạc nín 0,14 s ngay trước cú đó (hạ thêm 14 dB) để tai đang trống thì tiếng tới.
    4 Vang bằng phòng `phong` ('bep' | 'san' | 'hoi_truong'), nhỏ hơn âm khô. 5 Chỉnh sáng tối về `chat` dB (dải 2,5–5 kHz so với 500–2000 Hz sau loa; bài Tiệc âm nhạc là -5; -6,5 chừa thêm chỗ cho lời, cảnh nhạc không lời có thể đặt -5). 6 Chặn đỉnh, đưa về `dich`.
    7 (24/12) Giai điệu nổi: đưa bè chính vào kênh 'giai' (m.them('giai', …)): lúc bè chính kêu, dải giữa của phần đệm tự nhường tới khi bè chính nổi hơn `giai_noi` LU sau loa điện thoại (mức nhắm tới; nhường tối đa 7 dB nên bài dày đạt khoảng 5–6). muc['giai'] chỉnh riêng bè chính.
    8 (24/12) Không gian: canh='vuon' | 'ruong' | 'bien' | 'bep' | 'san_khau' | 'dem' (am_thanh2.canh) hoặc mảng (2, n), nhỏ hơn nhạc `canh_muc` LU, tự lớn lên 7 dB lúc nhạc tắt để khoảng lặng không bị chết tiếng."""
    import do_loa_dien_thoai as DL
    K = {q: v.copy() for q, v in (m.k if isinstance(m, Ban) else m).items()}; n = next(iter(K.values())).shape[1]; gui = m.gui.copy() if isinstance(m, Ban) else np.zeros((2, n)); muc = muc or {}; ghi_ = {}
    [K.setdefault(q, np.zeros((2, n))) for q in ('trong', 'bass', 'nhac', 'giong', 'sfx')]; co = {q: np.abs(v).max() > 1e-6 for q, v in K.items()}
    if not any(co.values()): raise ValueError('phoi_cuoi: bản phối chưa có tiếng nào')
    if co['bass']:
        b = K['bass'] / (np.percentile(np.abs(K['bass']), 99.5) + 1e-9); z = np.stack([loc(np.tanh(2.6 * c + .4) - np.tanh(.4), 250, 1000) for c in b]); K['bass'] += .4 * z * np.sqrt((K['bass'] ** 2).sum() / ((z ** 2).sum() + 1e-9))
    if co['sfx']:                                                                       # nén mềm đỉnh nhọn của tiếng động: cùng đỉnh nhưng đặc hơn
        x = K['sfx']; c = .55 * np.abs(x).max(); K['sfx'] = np.where(np.abs(x) > c, np.sign(x) * (c + .55 * c * np.tanh((np.abs(x) - c) / (.55 * c))), x)
    if kick_moc:
        g = np.ones(n); L = int(.20 * SR); dd = 1 - bom * (1 - np.arange(L) / L) ** 1.3
        for t in kick_moc: i = int(t * SR); j = min(n, i + L); g[i:j] = np.minimum(g[i:j], dd[:j - i]) if i < n else 0
        K['bass'] *= g; K['nhac'] *= .5 + .5 * g
    giai = K.pop('giai', None); giai = giai if giai is not None and np.abs(giai).max() > 1e-6 else None
    ref = DL.lufs(DL.loa(K['nhac'] + (0 if giai is None else giai))) if co['nhac'] or giai is not None else -20.
    for q in K:
        if can and co[q] and q in CAN and not (q == 'nhac' and giai is not None): x = np.clip(ref + CAN[q] - DL.lufs(DL.loa(K[q])), -8, 8); K[q] *= _db(x); ghi_['can_' + q] = round(float(x), 1)
        K[q] *= muc.get(q, 1.0)
    if giai is not None:                                                                # phần đệm nhường dải giữa cho bè chính, rồi bè chính nhập vào kênh nhạc
        giai = giai * muc.get('giai', muc.get('nhac', 1.0)); Lg, La = _muc5(giai, .12), _muc5(K['nhac'] + K['bass'] + K['trong'], .12); y = np.where(Lg > np.percentile(Lg, 95) - 16, np.clip(La + giai_noi - Lg, 0, 7), 0); gg = _tron(_db(-y), .02, .18); GG = np.interp(np.arange(n), np.arange(len(gg)) * int(.005 * SR), gg)
        for q in ('nhac', 'bass', 'trong'): b = np.stack([loc(loc(c, 450, None, 1), None, 5500, 1) for c in K[q]]); K[q] = K[q] - b * (1 - GG)
        ghi_['dem_nhuong'] = round(float(-20 * np.log10(gg.mean())), 1); keu = Lg > np.percentile(Lg, 95) - 16; Ls = _muc5(K['nhac'] + K['bass'] + K['trong'], .12); ghi_['giai_hon_dem'] = tuple(round(float(np.percentile((Lg - q)[keu], 25)), 1) for q in (La, Ls)); ghi_['giai_phan_%'] = tuple(round(float(100 * _db(Lg[keu] * 2).sum() / (_db(Lg[keu] * 2) + _db(q[keu] * 2)).sum())) for q in (La, Ls)); K['nhac'] = K['nhac'] + giai
    nen = K['nhac'] + K['bass'] + K['trong']; Ln = _muc5(nen, .30); g = np.zeros(len(Ln)); to = np.percentile(Ln, 60)
    if co['sfx'] and can_sfx is not None: x = float(np.clip(to + can_sfx - _muc5(K['sfx'], .2).max(), -5, 8)); K['sfx'] *= _db(x); ghi_['can_sfx'] = round(x, 1)
    for q, x, nguong in (('sfx', noi, -14.), ('giong', noi_giong, -14.)):                 # tiếng càng lớn nhạc càng nhường: tiếng nhỏ chỉ cần nổi hơn 0,3 × x
        if co[q]: Lq = _muc5(K[q], .06); y = np.clip((Lq - to - nguong) / 10, .3, 1); g = np.maximum(g, np.where(Lq > to + nguong, np.clip(Ln + x * y - Lq, 0, ha * y), 0))
    for t in nin:
        i = int(t / .005); g[max(0, i - 28):i] = 14; a, b = max(0, int((t - .10) * SR)), int((t - .002) * SR)                 # tiếng dâng trong kênh sfx cũng nín 0,1 s rồi mở lại đúng lúc va
        if b > a: q = np.full(b - a, _db(-16)); f = min(len(q), int(.02 * SR)); q[:f] = np.linspace(1, _db(-16), f); K['sfx'][:, a:b] *= q
    g = _tron(_db(-g)); ghi_['ha_sau_nhat'] = round(float(20 * np.log10(g.min())), 1); G = np.interp(np.arange(n), np.arange(len(g)) * int(.005 * SR), g)
    giua = np.stack([loc(loc(c, 350, None, 1), None, 5200, 1) for c in nen]); kho = nen * (.35 + .65 * G) + giua * (G - (.35 + .65 * G)); kho = kho + K['giong'] + K['sfx']                          # dải giữa nhường nhiều, trầm và rất cao nhường ít
    ir = ir_phong(phong); wet = np.stack([sg.fftconvolve(gui[c] * (.4 + .6 * G) + .10 * (K['nhac'][c] + K['giong'][c]), ir[c])[:n] for c in (0, 1)]); o = kho + vang * wet
    if canh is not None:                                                                # không gian: không bị nhạc, tiếng động kéo xuống; lớn lên khi nhạc tắt
        if isinstance(canh, str): import am_thanh2 as A2; canh = A2.canh(canh, n / SR)
        cc = np.zeros((2, n)); w = np.atleast_2d(np.asarray(canh, float))[:, :n]; cc[:, :w.shape[1]] = w; moc_ = to
        if to < -55: moc_ = DL.lufs(DL.loa(K['giong'] + K['sfx'])) - 6                      # phim không có nhạc: neo theo giọng, tiếng động
        tat = np.clip((to - 14 - _muc5(nen * G, .25)) / 10, 0, 1); lon = _tron(_db(-7 * (1 - tat)), .15, .35); cc *= _db(moc_ + canh_muc + 7 - DL.lufs(DL.loa(cc))); o = o + cc * np.interp(np.arange(n), np.arange(len(lon)) * int(.005 * SR), lon)
    o = np.stack([loc(c, 32) for c in o]); e = np.sqrt(sg.lfilter([1 - .99985], [1, -.99985], (o ** 2).mean(0))) + 1e-6; th = np.percentile(e, 80); o = o * np.minimum(1, (th / e)) ** .18            # dính nhẹ, tỉ lệ khoảng 1,2 : 1
    for _ in range(2):
        L = DL.loa(o); f, Q = sg.welch(L, SR, nperseg=4096); x = chat - 10 * np.log10(Q[(f >= 2500) & (f < 5000)].sum() / Q[(f >= 500) & (f < 2000)].sum()); x = float(np.clip(x, -5, 5)); o = np.stack([sg.sosfilt(DL.bq('dinh', 3400, x, .75), c) for c in o]); ghi_['sang'] = round(ghi_.get('sang', 0) + x, 1)
    d0 = np.abs(o).max(); l0 = DL.lufs(o)
    L = _db(tran); u = o * _db(dich - DL.lufs(o)); v = np.abs(u); o = np.where(v > .7 * L, np.sign(u) * (.7 * L + .75 * L * np.tanh((v - .7 * L) / (.75 * L))), u)      # bo tròn đỉnh rất ngắn trước, để bộ chặn đỉnh khỏi kéo cả nền nhạc xuống
    ghi_['bo_dinh_%'] = round(float((v > .9 * L).mean() * 100), 2)
    for _ in range(4): t_ = o * _db(dich - DL.lufs(o)); o = gioi_han(t_, tran)
    ghi_['chan_dinh'] = round(float(20 * np.log10(np.abs(o).max() / d0) - (dich - l0)), 1)
    k = int(.004 * SR); o[:, -k:] *= np.linspace(1, 0, k); o[:, :66] *= np.linspace(0, 1, 66)
    if bao: print('phoi_cuoi:', ghi_)
    return o
