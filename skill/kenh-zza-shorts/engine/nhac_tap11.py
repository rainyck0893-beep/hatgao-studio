"""NHẠC NGHE THỬ TẬP 11 "Hạt Gạo học bơi" – ba bài mới, nhẹ nhàng mà vui nhộn. Tự soạn, tự tổng hợp bằng code; không dùng mẫu thu, không giọng thật.
    python3 nhac_tap11.py 1|2|3 ra.wav
Mỗi phách là số khung hình chẵn (30 khung/giây) để hình bám nhịp:
  1 "Huýt Sáo Bãi Biển"  4/4 lắc lư (swing), 100 BPM, 1 phách = 18 khung, giọng Fa   – ukulele, huýt sáo, vỗ tay đôi
  2 "Phao Vịt Bập Bềnh"  3/4 điệu van,       150 BPM, 1 phách = 12 khung, giọng Sol  – dây gảy, mộc cầm, kèn gỗ, tiếng bong bóng "bụp"
  3 "Trống Thép Lắc Lư"  4/4 đảo phách,      112,5 BPM, 1 phách = 16 khung, giọng Rê – trống thép (steel pan), sáo, gõ gỗ "lóc cóc"
Bố cục đổi được: bai1(['A','B','A2','K']) … A = câu nhạc chính, B = đoạn mỏng (chừa chỗ cho thoại), A2 = câu chính đủ nhạc cụ, K = kết.
"""
import sys, numpy as np, scipy.signal as sg
import nhac_nhay as N
from nhac_nhay import SR, mf, T_, loc, dinh, ra
RR = np.random.default_rng(1123)


# ================================================================ nhạc cụ
def day(m, d=1.2, toi=5200, tat=2.2, diem=.18, giu=.4985):
    """Dây gảy ni lông (ukulele, dây gảy trầm). Lên dây chính xác bằng cách lấy mẫu lại."""
    f = mf(m); L = max(8, int(SR / f)); n = int(d * SR * 1.05) + 8
    x = loc(RR.normal(0, 1, L * 3), None, toi)[L:2 * L]; x = x - x.mean(); k = max(1, int(diem * L)); x = x - np.roll(x, k)
    b = np.zeros(n); b[:L] = x; y = sg.lfilter([1], np.r_[1, np.zeros(L - 1), -giu, -giu], b)
    r = f / (SR / (L + .5)); t = np.arange(int(d * SR)) / SR; y = np.interp(t * SR * r, np.arange(n), y)
    y = y + .5 * loc(y, 330, 620) + .25 * loc(y, 180, 300)                       # thùng đàn
    return ra(dinh(loc(y, 90)) * np.exp(-t * tat), .03)
def quat(nots, xuong=True, d=.55, nhan=1.0, cham=.011):
    """Quạt ukulele, trả về (2, n)."""
    o = np.zeros((2, int((d + .03 + 4 * cham) * SR)))
    for q, m in enumerate(nots if xuong else nots[::-1]):
        s = day(m, d, 4600 if xuong else 6000, 3.6) * (1 if xuong else .8); i = int(q * cham * SR); p = (q - 1.5) * .12
        o[0, i:i + len(s)] += s * (1 - p); o[1, i:i + len(s)] += s * (1 + p)
    return o / (np.abs(o).max() + 1e-9) * nhan
def huyt(cac, seed=0):
    """Huýt sáo: [(midi, dài giây, kiểu)], luyến mềm, rung nhẹ, có hơi. kiểu 'len' = vuốt lên từ dưới 1 quãng tám; 'nay' = ngắt gọn; None = nghỉ."""
    F, E = [], []; tr = None
    for m, d, k in cac:
        n = int(round(d * SR)); t = np.arange(n) / SR
        if m is None: F.append(np.full(n, tr or 1000.)); E.append(np.zeros(n)); continue
        f = mf(m); g = np.full(n, f)
        if k == 'len': g = f * 2 ** (-(1 - np.clip(t / (d * .6), 0, 1)) ** 1.5)
        elif tr is None: g = f * 2 ** (-1.2 / 12 * np.exp(-t * 28))
        rung = .0075 * np.clip((t - .16) / .2, 0, 1); g = g * (1 + rung * np.sin(2 * np.pi * 5.6 * t))
        dai = d * (.62 if k == 'nay' else .94)
        e = np.minimum(1, t / .028) * np.clip((dai - t) / .05, 0, 1) * (.82 + .18 * np.exp(-t * 5)); F.append(g); E.append(e); tr = f
    f, e = np.concatenate(F), np.concatenate(E); w = np.hanning(int(.034 * SR)); w /= w.sum(); f = np.exp(np.convolve(np.pad(np.log(f), len(w), 'edge'), w, 'same')[len(w):-len(w)])
    ph = 2 * np.pi * np.cumsum(f) / SR; s = np.sin(ph) + .06 * np.sin(2 * ph) + .025 * np.sin(3 * ph)
    r = np.random.default_rng(seed); h = loc(r.normal(0, 1, len(s)), 1500, 7000); q = r.normal(0, 1, len(s)); q = loc(q, None, 60); q /= np.abs(q).max()
    return dinh((s * (1 + .1 * q) + .035 * h) * e)
def ken(cac, toi=2300):
    """Kèn gỗ mềm (giữa clarinet và bassoon): [(midi, dài giây)], hoạ âm lẻ trội, có hơi."""
    F, E = [], []
    for m, d in cac:
        n = int(round(d * SR)); t = np.arange(n) / SR; F.append(np.full(n, mf(m or 60))); E.append(np.zeros(n) if m is None else np.minimum(1, t / .035) * np.clip((d * .95 - t) / .06, 0, 1) * (.8 + .2 * np.sin(np.pi * np.clip(t / d, 0, 1))))
    f, e = np.concatenate(F), np.concatenate(E); w = np.hanning(int(.026 * SR)); w /= w.sum(); f = np.convolve(np.pad(f, len(w), 'edge'), w, 'same')[len(w):-len(w)]; t = np.arange(len(f)) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + .005 * np.sin(2 * np.pi * 5.1 * t))) / SR
    s = np.sin(ph) + .14 * np.sin(2 * ph) + .42 * np.sin(3 * ph) + .08 * np.sin(4 * ph) + .2 * np.sin(5 * ph) + .08 * np.sin(7 * ph)
    return dinh(loc(s + .03 * loc(np.random.default_rng(3).normal(0, 1, len(s)), 800, 5000), None, toi) * e)
def moc(m, d=.7):
    """Mộc cầm marimba: thanh gỗ, dùi mềm."""
    t = T_(d); f = mf(m); s = np.sin(2 * np.pi * f * t) * np.exp(-t * (5 + f / 260)) + .28 * np.sin(2 * np.pi * 3.98 * f * t) * np.exp(-t * 26) + .07 * np.sin(2 * np.pi * 9.6 * f * t) * np.exp(-t * 60)
    return ra(dinh((s + .05 * loc(RR.normal(0, 1, len(t)), 500, 3500) * np.exp(-t * 220)) * np.minimum(1, t / .0015)), .03)
def kalimba(m, d=1.1):
    t = T_(d); f = mf(m); s = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.2) + .20 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 7) + .16 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 32)
    return ra(dinh(s * np.minimum(1, t / .002)), .04)
def chuong(m, d=1.3):
    t = T_(d); f = mf(m); s = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.4) + .3 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 8); return ra(dinh(s * np.minimum(1, t / .001)), .05)
def thep(m, d=.9, manh=1.0):
    """Trống thép (steel pan): hoạ âm 2 nở ra sau khi gõ, hai âm đơn lệch nhẹ tạo óng ánh."""
    t = T_(d); f = mf(m); no = 1 - np.exp(-t * 70)
    s = (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 1.004 * t)) * np.exp(-t * 4.6)
    s = s + .55 * manh * no * np.sin(2 * np.pi * 2.003 * f * t + .4) * np.exp(-t * 6.2) + .20 * manh * no * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 9) + .12 * manh * np.sin(2 * np.pi * 4.03 * f * t) * np.exp(-t * 13)
    return ra(dinh((s + .06 * loc(RR.normal(0, 1, len(t)), 900, 5000) * np.exp(-t * 300)) * np.minimum(1, t / .003)), .05)
def tram(m, d=.6, tat=3.2):
    """Bass gỗ gảy ngón, tròn tiếng; có hoạ âm 2–4 để loa điện thoại vẫn nghe."""
    t = T_(d); ph = 2 * np.pi * np.cumsum(mf(m) * (1 + .012 * np.exp(-t * 40))) / SR
    s = np.sin(ph) + .55 * np.sin(2 * ph) * np.exp(-t * 3) + .32 * np.sin(3 * ph) * np.exp(-t * 6) + .14 * np.sin(4 * ph) * np.exp(-t * 9)
    return ra(dinh((s + .04 * loc(RR.normal(0, 1, len(t)), 400, 2500) * np.exp(-t * 180)) * np.minimum(1, t / .005) * np.exp(-t * tat)), .05)
def sao_mem(cac):
    F, E = [], []
    for m, d in cac:
        n = int(round(d * SR)); t = np.arange(n) / SR; F.append(np.full(n, mf(m or 74))); E.append(np.zeros(n) if m is None else np.minimum(1, t / .05) * np.clip((d * .96 - t) / .07, 0, 1))
    f, e = np.concatenate(F), np.concatenate(E); w = np.hanning(int(.03 * SR)); w /= w.sum(); f = np.convolve(np.pad(f, len(w), 'edge'), w, 'same')[len(w):-len(w)]; t = np.arange(len(f)) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + .007 * np.sin(2 * np.pi * 5.3 * t))) / SR
    return dinh((np.sin(ph) + .2 * np.sin(2 * ph) + .06 * np.sin(3 * ph) + .06 * loc(np.random.default_rng(6).normal(0, 1, len(f)), 1500, 6000)) * e)
def bup(f=420, d=.15):
    """Bong bóng nước nổi "bụp"."""
    t = T_(d); return ra(dinh(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * (t / d) ** 1.3)) / SR) * np.exp(-t * 17) * np.minimum(1, t / .004)), .02)
def vo(seed=0):
    r = np.random.default_rng(seed); t = T_(.16); s = sum(loc(r.normal(0, 1, len(t)), 700 + 150 * q, 3800) * np.exp(-np.clip(t - .006 * q, 0, 1) * 42) * (t > .006 * q) for q in range(3)); return dinh(s)
def lac(d=.075):
    t = T_(d); return dinh(loc(RR.normal(0, 1, len(t)), 5000, 11000) * np.sin(np.pi * t / d) ** 1.4)
def choi(d=.16):
    t = T_(d); return dinh(loc(RR.normal(0, 1, len(t)), 2500, 8500) * np.minimum(1, t / .02) * np.exp(-t * 24))
def trong_mem():
    t = T_(.24); return ra(dinh(np.sin(2 * np.pi * np.cumsum(58 + 55 * np.exp(-t * 38)) / SR) * np.exp(-t * 15) + .1 * loc(RR.normal(0, 1, len(t)), 200, 1800) * np.exp(-t * 90)), .03)
def go(f=880):
    t = T_(.12); return dinh((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * 1.51 * f * t) * np.exp(-t * 30)) * np.exp(-t * 48) * np.minimum(1, t / .0008))
def song(d, seed=2):
    """Sóng biển xa, rất nhỏ."""
    t = T_(d); r = np.random.default_rng(seed).normal(0, 1, len(t)); return dinh(loc(r, 350, 3200) * (.2 + .8 * np.sin(np.pi * t / d) ** 2) * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .6))
def ng(a=.005): return float(RR.normal(0, a))


# ================================================================ Bài 1 – Huýt Sáo Bãi Biển (Fa trưởng, 4/4 lắc lư, 100 BPM)
P1 = .6
UKU = {'F': (69, 60, 65, 69), 'Dm': (69, 62, 65, 69), 'Bb': (70, 62, 65, 70), 'C7': (67, 60, 64, 70), 'Am': (69, 60, 64, 72), 'Gm': (67, 62, 67, 70)}
GOC = {'F': 41, 'Dm': 38, 'Bb': 46, 'C7': 36, 'Am': 45, 'Gm': 43}
# (phách, midi, dài phách, kiểu)
H1A = [(0, 84, .5, ''), (.5, 81, .5, ''), (1, 77, 1, 'nay'), (2, 84, .5, ''), (2.5, 81, .5, ''), (3, 86, 1, 'nay'), (4, 84, 1.5, ''), (5.5, 81, .5, ''), (6, 77, 1, 'nay')]
H1B = [(0, 86, .5, ''), (.5, 84, .5, ''), (1, 82, 1, 'nay'), (2, 81, .5, ''), (2.5, 79, .5, ''), (3, 77, 1, 'nay'), (4, 79, 1.5, ''), (5.75, 84, 1.25, 'len')]
H1C = [(0, 86, .5, ''), (.5, 84, .5, ''), (1, 82, 1, 'nay'), (2, 79, .5, ''), (2.5, 76, .5, ''), (3, 79, 1, 'nay'), (4, 77, 2, '')]
K1B = [(0, 77, .5), (1, 81, .5), (1.5, 84, .5), (2.5, 82, .5), (3, 81, .5), (4, 79, .5), (5, 77, .5), (5.5, 74, .5), (6.5, 77, .5), (8, 74, .5), (9, 77, .5), (9.5, 82, .5), (10.5, 81, .5), (11, 79, .5), (12, 76, .5), (12.5, 79, .5), (13, 82, .5), (14, 84, 1)]
def bai1(bo_cuc=('A', 'B', 'A2', 'K')):
    dai = {'A': 16, 'B': 16, 'A2': 16, 'K': 2}; m = N.Ban(sum(dai[q] for q in bo_cuc) * P1); moc_ = []; T0 = 0.0
    def g(b):                                                       # phách → giây, nửa phách sau lùi lại (lắc lư)
        i = np.floor(b); r = b - i; return T0 + (i + (r / .5 * .62 if r <= .5 else .62 + (r - .5) / .5 * .38)) * P1
    def sao1(cau, b0, a=.19):
        c = []; q = 0.
        for b, n, d, k in cau:
            if b > q: c.append((None, g(b0 + b) - g(b0 + q), ''))
            c.append((n, g(b0 + b + d) - g(b0 + b), k)); q = b + d
        m.them('nhac', huyt(c, int(b0)), g(b0), a, .08, .42)
    def dem(b0, hoa, a=.23, kieu='du'):
        for i, h in enumerate(hoa):
            for b, x, v in (((0, 1, 1.), (1, 1, .72), (1.5, 0, .55), (2.5, 0, .7), (3, 1, .8), (3.5, 0, .5)) if kieu == 'du' else ((1, 1, .7), (3, 1, .7))):
                m.them('nhac', quat(UKU[h], bool(x), .62 if kieu == 'du' else .3), g(b0 + 4 * i + b) + ng(), a * v * (1 + ng(.05)), -.25, .16)
    def tr(b0, hoa, a=.42):
        for i, h in enumerate(hoa):
            r = GOC[h]; q5 = r + 7 if r < 43 else r - 5
            for b, n, d in ((0, r, 1.4), (1.5, r, .4), (2, q5, 1.3), (3.5, q5 + 2 if h != 'C7' else q5, .4)): m.them('bass', tram(n, d * P1 + .1), g(b0 + 4 * i + b), a * (1 if b in (0, 2) else .55))
    def go_(b0, so, a=1.0, trong=True):
        for i in range(so):
            for b in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5): m.them('trong', lac(), g(b0 + 4 * i + b) + ng(.003), a * (.085 if b % 1 else .05), .35)
            if trong:
                for b in (0, 2): m.them('trong', trong_mem(), g(b0 + 4 * i + b), .36 * a)
                for b in (1, 3): m.them('trong', choi(), g(b0 + 4 * i + b), .11 * a, -.2, .1)
    def vo2(b, a=.34): m.them('trong', vo(1), g(b), a, -.3, .22); m.them('trong', vo(2), g(b + .5), a * .9, .3, .22)     # "chát chát"
    for q in bo_cuc:
        if q in ('A', 'A2'):
            day2 = q == 'A2'; moc_.append(T0); H = ('F', 'Dm', 'Bb', 'C7'); H2 = ('F', 'Dm', 'Bb', 'F') if day2 else H
            dem(0, H2, .78); sao1(H1A, 0); sao1(H1C if day2 else H1B, 8); vo2(7); vo2(15) if not day2 else vo2(14.5)
            if day2:
                tr(0, H2); go_(0, 4)
                for b, n, d, k in H1A: m.them('nhac', kalimba(n - 12), g(b), .20, -.35, .25)
                for b, n in ((8, 74), (9, 70), (10, 67), (11, 67), (12, 69), (13, 72)): m.them('nhac', kalimba(n), g(b), .19, -.35, .25)
                for b, n in ((7, 89), (7.5, 93), (13.5, 89), (14, 93)): m.them('nhac', chuong(n), g(b), .07, .4, .4)
            else: tr(8, H[2:], .40); go_(0, 4, .8, False)
        elif q == 'B':
            H = ('F', 'Dm', 'Bb', 'C7'); dem(0, H, .46, 'thua'); tr(0, H, .40); go_(0, 4, .85)
            for b, n, d in K1B: m.them('nhac', kalimba(n), g(b), .27, -.2, .28)
            sao1([(6.5, 89, .5, 'nay'), (7, 86, .5, 'nay')], 0, .16); vo2(7.5 - .5, .2); sao1([(14.5, 84, 1.3, 'len')], 0, .20)
        else:
            m.them('nhac', quat((65, 60, 69, 77), True, 1.1, 1, .03), g(0), .30, -.1, .3); m.them('bass', tram(41, 1.0, 2.4), g(0), .45); m.them('trong', trong_mem(), g(0), .4)
            sao1([(0, 77, .5, 'nay'), (.5, 89, 1.2, 'len')], 0, .24); m.them('nhac', chuong(89), g(.5), .08, .3, .4)
        T0 += dai[q] * P1
    m.them('sfx', song(min(6.5, m.n / SR)), 0, .028); m.them('sfx', song(7, 5), 9.4, .022, .3)
    return m, moc_


# ================================================================ Bài 2 – Phao Vịt Bập Bềnh (Sol trưởng, 3/4, 150 BPM)
P2 = .4
V2A = [(0, 71, 1), (1, 74, 1), (2, 79, 1), (3, 78, 2), (5, 76, 1), (6, 76, 1), (7, 75, 1), (8, 76, 1), (9, 72, 1), (12, 69, 1), (13, 72, 1), (14, 78, 1), (15, 76, 2), (17, 74, 1), (18, 74, 1), (19, 73, 1), (20, 74, 1), (21, 71, 1)]
V2K = V2A[:10] + [(12, 69, 1), (13, 72, 1), (14, 78, 1), (15, 76, 1), (16, 74, 1), (17, 78, 1), (18, 79, 1), (19, 74, 1), (20, 71, 1), (21, 67, 1)]
V2B = [(0, 76, 2), (2, 79, 1), (3, 75, 2), (5, 79, 1), (6, 74, 3), (9, 71, 1), (10, 74, 1), (11, 76, 1), (12, 79, 2), (14, 76, 1), (15, 78, 1), (16, 76, 1), (17, 72, 1), (18, 71, 3)]
HA2 = {'G': (43, (59, 62, 67)), 'Am': (45, (60, 64, 69)), 'D7': (38, (60, 66, 69)), 'C': (36, (60, 64, 67)), 'Cm': (36, (60, 63, 67)), 'E7': (40, (59, 62, 68)), 'A7': (45, (61, 64, 67)), 'G2': (38, (59, 62, 67))}
VA2 = ('G', 'G2', 'Am', 'D7', 'Am', 'D7', 'G', 'G2'); VB2 = ('C', 'Cm', 'G', 'E7', 'A7', 'D7', 'G', 'D7')
def bai2(bo_cuc=('A', 'B', 'A2', 'K')):
    dai = {'A': 24, 'B': 24, 'A2': 24, 'K': 3}; m = N.Ban(sum(dai[q] for q in bo_cuc) * P2); moc_ = []; T0 = 0.0
    g = lambda b: T0 + b * P2
    def dem(hoa, a=1.0, b0=0):
        for i, h in enumerate(hoa):
            r, c = HA2[h]; m.them('bass', day(r, .7, 1500, 4.5, .3), g(b0 + 3 * i) + ng(.003), .34 * a, -.05, .15); m.them('bass', tram(r, .34, 5), g(b0 + 3 * i), .30 * a)
            for b in (1, 2):
                for q, n in enumerate(c): m.them('nhac', day(n, .3, 3000, 11, .25), g(b0 + 3 * i + b) + q * .004 + ng(.003), 0.155 * a * (1 if b == 1 else .82), .3 - .15 * q, .2)
    def goc(so, a=1.0, b0=0):
        for i in range(so):
            m.them('trong', trong_mem(), g(b0 + 3 * i), .22 * a)
            for b in (1, 2): m.them('trong', choi(.1), g(b0 + 3 * i + b), .06 * a, .3, .1)
    def bong(b, f, a=.40, p=0): m.them('nhac', bup(f), g(b), a, p, .25)
    for q in bo_cuc:
        if q in ('A', 'A2'):
            day2 = q == 'A2'; moc_.append(T0); cau = V2K if day2 else V2A; dem(VA2 if not day2 else VA2[:7] + ('G',)); goc(8, 1.0 if day2 else .0) if day2 else None
            for b, n, d in cau:
                m.them('nhac', moc(n), g(b) + ng(.002), .36, -.12, .22); m.them('nhac', day(n, .4, 4200, 7, .2), g(b), .13, .15, .2)
                if day2: m.them('nhac', chuong(n + 12, .9), g(b), .045, .4, .35)
            if day2: m.them('nhac', ken([(n - 12, d * P2 * .75 if d == 1 else d * P2) if x else (None, d * P2 * .25) for b, n, d in cau[:9] for x in ((1, 0) if d == 1 else (1,))], 1900), g(0), .12, .3, .2)
            bong(10, 400, .42, -.2); bong(11, 560, .30, .2) if day2 else None
            if day2: bong(22, 380, .40, -.3); bong(22.5, 480, .34, 0); bong(23, 620, .34, .3)
            else: bong(22, 380, .42, -.25); bong(23, 540, .38, .25)
        elif q == 'B':
            dem(VB2, .85); goc(8, .8); c = []; k = 0
            for b, n, d in V2B: c.append((n, d * P2))
            m.them('nhac', ken(c), g(0), .185, -.05, .3)
            for b, n in ((7, 83), (8, 86), (19, 83), (20, 79)): m.them('nhac', moc(n, .5), g(b), .16, .4, .3)                  # mộc cầm đáp lời ở chỗ kèn ngân
            for i, n in enumerate((62, 64, 66, 69, 72, 74)): m.them('nhac', moc(n), g(21 + i * .5), .20 + .025 * i, -.3 + .12 * i, .2)   # leo thang về câu chính
        else:
            for i, n in enumerate((55, 62, 67, 71, 79)): m.them('nhac', day(n, 1.0, 3800, 3, .2), g(0) + i * .022, .17, -.3 + .15 * i, .3)
            m.them('bass', tram(43, .9, 3), g(0), .4); m.them('nhac', chuong(91, 1.1), g(0), .07, .3, .4); bong(1.5, 340, .5)
        T0 += dai[q] * P2
    return m, moc_


# ================================================================ Bài 3 – Trống Thép Lắc Lư (Rê trưởng, 4/4 đảo phách, 112,5 BPM)
P3 = 16 / 30; K3 = P3 / 4
S3A = [(0, 78, 3), (3, 81, 3), (6, 78, 2), (8, 74, 2), (10, 76, 2), (12, 78, 4), (16, 79, 3), (19, 83, 3), (22, 81, 6), (28, 76, 2), (30, 79, 2),
       (32, 78, 3), (35, 81, 3), (38, 78, 2), (40, 74, 2), (42, 76, 2), (44, 78, 4), (48, 79, 3), (51, 78, 3), (54, 76, 2), (56, 74, 4)]
S3B = [(0, 83, 4), (4, 81, 2), (6, 79, 6), (16, 81, 4), (20, 78, 2), (22, 74, 6), (32, 76, 4), (36, 79, 2), (38, 78, 2), (40, 76, 6), (48, 78, 3), (51, 76, 3), (54, 74, 8)]
HA3 = {'D': (38, (62, 66, 69)), 'G': (43, (62, 67, 71)), 'A7': (45, (61, 67, 69)), 'Bm': (47, (62, 66, 71)), 'A': (45, (61, 64, 69)), 'Em': (40, (64, 67, 71))}
def bai3(bo_cuc=('A', 'B', 'A2', 'K')):
    dai = {'A': 64, 'B': 64, 'A2': 64, 'K': 33}; m = N.Ban(sum(dai[q] for q in bo_cuc) * K3); moc_ = []; T0 = 0.0
    g = lambda k: T0 + k * K3
    def dem(hoa, a=1.0):                                            # hoa: mỗi nửa ô nhịp 1 hợp âm
        for i, h in enumerate(hoa):
            c = HA3[h][1]
            for k, v in ((2, 1.), (6, .8), (7, .4)):
                for q, n in enumerate(c): m.them('nhac', day(n, .24, 3800, 13, .15), g(8 * i + k) + q * .005 + ng(.002), .14 * a * v, -.35 + .1 * q, .15)
    def tr(hoa, a=1.0):
        for i, h in enumerate(hoa):
            r = HA3[h][0]; r2 = r + 7 if r < 43 else r - 5
            for k, n, d in ((0, r, 2.6), (3, r2, 2.4), (6, r, 1.6)): m.them('bass', tram(n, d * K3 + .08, 4), g(8 * i + k), .31 * a * (1 if k != 3 else .75))
    def nhip(o, a=1.0, trong=True):
        for i in range(o):
            for k in range(16): m.them('trong', lac(.06), g(16 * i + k) + ng(.002), a * (.03, .02, .075, .03)[k % 4], .3)
            for k in (0, 3, 6, 10, 12): m.them('trong', go(1150), g(16 * i + k), .055 * a, -.4, .2)
            if trong:
                for k in (0, 8): m.them('trong', trong_mem(), g(16 * i + k), .27 * a)
                for k in (4, 12): m.them('trong', choi(.12), g(16 * i + k), .10 * a, .15, .1)
    def loc_coc(k, a=.34):                                          # "lóc cóc lóc!"
        for q, f, v in ((0, 760, 1.), (1, 980, .8), (2, 760, 1.), (4, 1240, 1.1)): m.them('trong', go(f), g(k + q), a * v, -.2 + .1 * q, .25)
    HOA = ('D', 'D', 'G', 'A7', 'D', 'Bm', 'A7', 'D')
    for q in bo_cuc:
        if q in ('A', 'A2'):
            day2 = q == 'A2'; moc_.append(T0); dem(HOA, 1.0 if day2 else .8); tr(HOA) if day2 else tr(HOA, .9); nhip(4, 1.0 if day2 else .75, day2)
            for k, n, d in S3A:
                x = thep(n, d * K3 + .45); m.them('nhac', x, g(k) + ng(.002), .33, .05, .28)
                if d >= 6: [m.them('nhac', thep(n, .3, .7), g(k + 2 + r * .5), .10 + .012 * r, .05, .28) for r in range(6)]         # vê
                if day2: m.them('nhac', moc(n - 12), g(k), .17, -.35, .2)
            loc_coc(59 if not day2 else 59)
        elif q == 'B':
            H = ('G', 'G', 'D', 'Bm', 'Em', 'A7', 'D', 'D'); dem(H, .7); tr(H, .85); nhip(4, .8); c = []; k0 = 0
            for k, n, d in S3B:
                if k > k0: c.append((None, (k - k0) * K3))
                c.append((n, d * K3)); k0 = k + d
            m.them('nhac', sao_mem(c), g(0), .20, .1, .35)
            for i, cc in enumerate(((67, 71, 74), (66, 69, 74), (67, 71, 76), (66, 69, 74))):
                for k, j in ((0, 0), (3, 1), (6, 2), (8, 1), (11, 2), (14, 1)): m.them('nhac', thep(cc[j], .45, .6), g(16 * i + k), .115, -.3, .25)
            for i, n in enumerate((69, 73, 76, 81)): m.them('nhac', thep(n, .4), g(60 + i), .16 + .03 * i, 0, .25)
        else:
            m.them('nhac', thep(74, 1.0), g(0), .3, 0, .3); m.them('bass', tram(38, .5), g(0), .42); m.them('trong', trong_mem(), g(0), .36)
            for k, n in ((4, 78), (7, 81), (10, 78), (12, 74), (14, 76), (16, 78), (19, 81), (22, 86)): m.them('nhac', thep(n, .8), g(k), .30, .05, .3); m.them('nhac', thep(n - 12, .5, .6), g(k), .12, -.3, .3)
            for q_, n in enumerate((62, 66, 69, 74)): m.them('nhac', day(n, .9, 3800, 3), g(22) + .012 * q_, .15, -.3 + .15 * q_, .3)
            m.them('bass', tram(38, .9, 2.6), g(22), .45); m.them('trong', trong_mem(), g(22), .4); loc_coc(26, .3)
            for k in range(0, 22, 2): m.them('trong', lac(.06), g(k), .07 if k % 4 else .04, .3)
        T0 += dai[q] * K3
    return m, moc_


BAI = {1: (bai1, dict(trong=1, bass=1, nhac=1, sfx=1)), 2: (bai2, dict(trong=1, bass=1, nhac=1, sfx=1)), 3: (bai3, dict(trong=1, bass=1, nhac=1, sfx=1))}
def hoan(m, muc):
    """Trộn nhẹ tay: không 'thở' theo trống, chỉ nén 2:1 phần vượt ngưỡng, giữ độ mềm."""
    o = N.sang_tran(m.tron((), muc), 4.0, 4500, 1.5); o = np.stack([loc(c, 38) for c in o]); e = np.sqrt(sg.lfilter([1 - .9996], [1, -.9996], (o ** 2).mean(0))) + 1e-5
    th = np.percentile(e, 75); o = o * np.minimum(1, (th / e) ** .35); o = o / np.percentile(np.abs(o), 99.9) * .8; o = np.where(np.abs(o) > .7, np.sign(o) * (.7 + .3 * np.tanh((np.abs(o) - .7) / .3)), o)
    k = int(.25 * SR); o[:, -k:] *= np.linspace(1, 0, k) ** .7; return o * .9
def xuat(so, p):
    global RR; RR = np.random.default_rng(1123); f, muc = BAI[so]; m, moc_ = f(); o = hoan(m, muc); N.ghi(o, p); return m, moc_, o


if __name__ == '__main__':
    m, moc_, o = xuat(int(sys.argv[1]), sys.argv[2]); print('ok', sys.argv[2], round(o.shape[1] / SR, 2), 's; câu nhạc chính ở giây', [round(x, 2) for x in moc_])
