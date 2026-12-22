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
        o = s.k['trong'] * muc['trong'] + s.k['bass'] * g * muc['bass'] + s.k['nhac'] * g * muc['nhac'] + s.k['giong'] * muc['giong'] + s.k['sfx'] * muc['sfx'] + vang * (.5 + .5 * g)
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
