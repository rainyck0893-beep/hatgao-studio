"""Âm thanh lớp (ĐX05; Duet viết 19/12, Xưởng thêm nền khác và giọng riêng từng nhân vật):
NỀN KHÔNG GIAN + TIẾNG ĐỘNG khớp hình + "GIỌNG" nhân vật tổng hợp + NHẠC nhỏ, có KHOẢNG LẶNG ở cú gag.
Không dùng giọng người thật hay nhạc của ai: mọi âm tự tổng hợp bằng numpy.

    import am_thanh2 as A2
    A2.tron(out_wav, dur, su_kien=[(giây, 'cheo'), (giây, 'hoang@nep'), ...], nhac_wav='music.wav',
            lang=[(6.95, 8.5)], nen_kieu='cho_noi')     # lang: các đoạn tắt nhạc (khoảng lặng hài)
Âm có: cheo, bom (nước bắn lớn), go (gõ gỗ), rung_cay, vut (nhảy), roi (huýt rơi), oa, hayza, hoang, hihi, haha, ting, pop, e (khách gọi).
Tiếng động nhiều lớp (23/12, nghe rõ trên loa điện thoại): l_am, l_bich, l_bep, l_boing, l_tom, l_vut, l_poc, l_rop, l_bot, l_sap, l_keng, l_toe, l_phut, l_leng.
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


# ---------------------------------------------------------------- TIẾNG ĐỘNG NHIỀU LỚP (Lớp âm thanh 23/12), tên bắt đầu bằng 'l_'
# Mỗi tiếng ghép 4 lớp, mỗi lớp một dải để không đè nhau: CHẠM (2–8 kHz, vài mili giây) + THÂN (150–700 Hz, đẩy cao hơn bình thường để loa
# điện thoại phát được) + NÉT (500–4000 Hz, cái làm người nghe nhận ra vật gì) + ĐUÔI (mảnh rơi, tiếng vọng); tiếng to có thêm lớp NẶNG dưới 120 Hz cho tai nghe.
# Đỉnh các lớp đặt trùng nhau. Mỗi lần gọi khác nhau một chút (nguồn ngẫu nhiên riêng RL, không đụng R của tiếng cũ).
RL = np.random.default_rng(2312)


def _d(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def _nh(t, lo, hi, tat, vao=0.0):
    s = _d(_loc(RL.normal(0, 1, len(t)), lo, hi)) * np.exp(-t * tat)
    return s * (1 - np.exp(-t / vao)) if vao else s


def _tr(t, f0, f1, k, tat):
    """Âm trượt f0 → f1 (nhanh theo k), tắt theo tat."""
    return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * k)) / SR) * np.exp(-t * tat)


def _hat(x, so, t0, t1, ham):
    """Rắc `so` hạt âm nhỏ vào x, dày lúc đầu, thưa dần."""
    for _ in range(so):
        g = ham(); i = int((t0 + (t1 - t0) * RL.beta(1.0, 2.2)) * SR); j = min(len(x), i + len(g))
        if i < len(x):
            x[i:j] += g[:j - i]
    return x


def _xong(x, d=0.03):
    k = min(len(x), int(d * SR)); x[-k:] *= np.linspace(1, 0, k)
    return _d(x) * 0.95


def l_am():
    """ẦM! cú va lớn (sóng đập, núi đổ, dậm đất): nghe rõ cả trên loa điện thoại."""
    t = _t(1.25); v = RL.uniform(0.94, 1.06)
    nang = np.tanh(2.2 * _tr(t, 190, 38, 12, 3.2)); than = np.tanh(2.0 * (_tr(t, 760 * v, 190 * v, 13, 15) + 0.6 * _tr(t, 1100 * v, 330 * v, 18, 18))) + 0.9 * _nh(t, 210, 720, 6.5)      # thân là tiếng ồn, không ngân thành nốt
    x = np.tanh(1.5 * (0.32 * nang + 0.95 * than + 1.0 * _nh(t, 420, 2600, 7.0) + 0.75 * _nh(t, 2200, 8000, 50))) + 0.30 * _nh(t, 600, 4500, 3.0, 0.03)
    x = _hat(x, 16, 0.10, 0.95, lambda: 0.22 * RL.uniform(0.3, 1) * _nh(_t(0.05), RL.uniform(500, 1500), 4500, 90))
    return _xong(x, 0.2)


def l_bich():
    """BỊCH: vật mềm rơi xuống (cục bột, bao gạo): trầm vừa, có hơi phụt."""
    t = _t(0.42); v = RL.uniform(0.93, 1.07)
    return _xong(0.34 * _tr(t, 150, 52, 30, 14) + 1.0 * _tr(t, 720 * v, 285 * v, 42, 19) + 0.7 * _nh(t, 380, 1900, 30) + 0.35 * _nh(t, 1800, 6000, 110) + 0.16 * _nh(t, 900, 4200, 11, 0.03), 0.06)


def l_bep():
    """BẸP: bị ép dẹp: chạm + tiếng ướt chụt + hơi xì."""
    t = _t(0.5); v = RL.uniform(0.92, 1.08); uot = _loc(np.sign(np.sin(2 * np.pi * np.cumsum(v * (240 + 520 * np.exp(-t * 16) + 60 * np.sin(2 * np.pi * 31 * t))) / SR)), 350, 2600) * np.exp(-t * 13)
    return _xong(0.7 * _tr(t, 520, 190, 40, 20) + 0.6 * _d(uot) + 0.4 * _nh(t, 1500, 7000, 85) + 0.22 * _nh(t, 700, 3000, 9, 0.05), 0.08)


def l_boing(cao=1.0):
    """BOING: lò xo nhiều hoạ âm rung chậm dần + tiếng bật gỗ."""
    t = _t(0.85); v = cao * RL.uniform(0.95, 1.05); rung = 1 + 0.30 * np.sin(2 * np.pi * np.cumsum(17 - 9 * t / 0.85) / SR) * np.exp(-t * 3.2); ph = 2 * np.pi * np.cumsum(v * (235 + 210 * (1 - np.exp(-t * 7))) * rung) / SR
    s = (np.sin(ph) + 0.6 * np.sin(2.01 * ph) * np.exp(-t * 2) + 0.42 * np.sin(3.03 * ph) * np.exp(-t * 3.5) + 0.25 * np.sin(4.98 * ph) * np.exp(-t * 6)) * np.exp(-t * 4.2)
    return _xong(s + 0.8 * _tr(t, 900, 420, 60, 55) + 0.35 * _nh(t, 2000, 7000, 200), 0.12)


def l_tom():
    """TÕM: rơi xuống nước: cú vỗ mặt nước + bọt khí trượt lên + mưa giọt rơi lại."""
    t = _t(1.05); x = 0.45 * _tr(t, 200, 60, 16, 9) + 0.75 * _tr(t, 700, 240, 26, 16) + 0.85 * _nh(t, 500, 5200, 9, 0.004) + 0.4 * _nh(t, 2500, 9000, 42)
    d = _t(0.07); x = _hat(x, 30, 0.10, 0.95, lambda: 0.42 * RL.uniform(0.3, 1) * np.sin(2 * np.pi * np.cumsum(RL.uniform(480, 1500) * (1 + RL.uniform(1.0, 2.4) * d / 0.07)) / SR) * np.exp(-d * 55))
    return _xong(x, 0.1)


def l_vut(d=0.42):
    """VÚT: bay ngang: gió có cao độ trượt lên rồi xuống (tới gần, đi xa)."""
    t = _t(d); q = t / d; f = 420 + 1500 * np.sin(np.pi * q ** 0.8) ** 1.6; ph = 2 * np.pi * np.cumsum(f) / SR; n = _loc(RL.normal(0, 1, len(t)), None, 260); m = _loc(RL.normal(0, 1, len(t)), None, 260)
    s = _d(n * np.cos(ph) - m * np.sin(ph)) + 0.35 * _d(_loc(RL.normal(0, 1, len(t)), 2500, 9000)) * np.sin(np.pi * q) ** 3
    return _xong(s * np.sin(np.pi * q ** 0.75) ** 2, 0.02)


def l_poc():
    """PỐC: nút bật, trái bung: "póc" có khoang rỗng."""
    t = _t(0.24); v = RL.uniform(0.92, 1.1); s = np.sin(2 * np.pi * np.cumsum(v * (430 + 780 * (t / 0.24) ** 0.7)) / SR) * np.exp(-t * 30)
    return _xong(s + 0.45 * np.sin(2 * np.pi * np.cumsum(v * (980 + 1200 * t / 0.24)) / SR) * np.exp(-t * 48) + 0.5 * _nh(t, 1800, 7000, 260), 0.03)


def l_rop(so=16):
    """RỐP: vỏ bánh mì nứt giòn: chùm tiếng gãy rất ngắn 1,2–7 kHz, mỗi tiếng có khoang vỏ rỗng."""
    t = _t(0.36); x = 0.5 * _nh(t, 700, 3200, 38) + 0.35 * _tr(t, 640, 330, 70, 40)
    def gay():
        d = _t(0.022); f = RL.uniform(1200, 4200); return RL.uniform(0.35, 1.0) * (_nh(d, 1500, 8000, 330) + 0.6 * np.sin(2 * np.pi * f * d) * np.exp(-d * 300))
    x = _hat(x, 5, 0.0, 0.02, gay); return _xong(_hat(x, so, 0.012, 0.30, gay), 0.04)


def l_bot():
    """PHỤP: bụi bột tung lên: cú vỗ mềm rồi hơi mịn toả ra."""
    t = _t(0.6); return _xong(0.75 * _tr(t, 420, 210, 40, 26) + 0.6 * _nh(t, 400, 2200, 24) + 0.42 * _nh(t, 1800, 8000, 6.5, 0.035), 0.15)


def l_sap():
    """SẬP: cửa lò, nắp nồi đóng: kim loại mỏng rung + tiếng khoá."""
    t = _t(0.75); s = sum(a * np.sin(2 * np.pi * f * RL.uniform(0.985, 1.015) * t + RL.uniform(0, 6)) * np.exp(-t * k) for f, a, k in ((318, 1, 11), (497, .8, 13), (742, .8, 12), (1123, .6, 15), (1690, .45, 19), (2540, .32, 24), (3870, .2, 32)))
    x = 0.8 * _d(s) + 0.45 * _tr(t, 170, 62, 25, 14) + 0.6 * _nh(t, 900, 6000, 65); i = int(0.075 * SR); x[i:] += 0.4 * _nh(t[:-i], 1500, 6000, 170); return _xong(x, 0.1)


def l_keng(cao=1.0):
    """LENG KENG: chuông tay xe bánh mì, hai tiếng lệch nhau."""
    t = _t(1.1); x = np.zeros(len(t))
    for t0, f, a in ((0, 2093, 1), (0.085, 2349, 0.85)):
        i = int(t0 * SR); u = t[:len(t) - i]; f = f * cao * RL.uniform(0.997, 1.003)
        x[i:] += a * (sum(b * np.sin(2 * np.pi * r * f * u) * np.exp(-u * k) for r, b, k in ((0.5, .45, 3.2), (1, 1, 4), (1.006, .5, 3.6), (1.51, .3, 6), (2.02, .42, 8), (2.74, .25, 13))) + 0.35 * _nh(u, 3000, 9000, 260))
    return 0.6 * _xong(x, 0.2)


def l_toe():
    """TOE TOE: kèn bóp cao su của xe đẩy."""
    def mot(d, f):
        t = _t(d); p = np.minimum(1, t / 0.012) * np.minimum(1, (d - t) / 0.03); ph = np.cumsum(f * (1 + 0.05 * np.exp(-t * 40) - 0.10 * np.clip((t - d + 0.06) / 0.06, 0, 1))) / SR
        s = (ph % 1 < 0.28).astype(float) - 0.28; return _d(_formant(s, [(620, 1), (1250, .9), (2400, .55), (3600, .25)], 1.6)) * p + 0.05 * _nh(t, 1000, 5000, 6)
    return 0.5 * _xong(np.concatenate([mot(0.13, 311), np.zeros(int(0.05 * SR)), mot(0.24, 311)]))


def l_phut():
    """PHỤT: phụt mạnh (hơi, nước, bột) rồi rít tắt dần."""
    t = _t(0.7); return _xong(0.9 * _nh(t, 450, 3200, 9) + 0.5 * _nh(t, 2600, 9000, 13) + 0.7 * _tr(t, 260, 720, 9, 13), 0.12)


def l_leng():
    """LẤP LÁNH: chùm chuông nhỏ chạy lên, dùng lúc bánh vàng ươm, phép màu."""
    x = np.zeros(int(1.3 * SR))
    for q, m in enumerate((84, 86, 91, 93, 96, 98, 103)):
        t = _t(0.7); f = 440 * 2 ** ((m - 69) / 12) * RL.uniform(0.998, 1.002); i = int((0.055 * q + RL.uniform(0, 0.008)) * SR); s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 9)) * np.exp(-t * 6.5) * (0.5 + 0.08 * q); x[i:i + len(s)] += s[:len(x) - i]
    return 0.5 * _xong(x, 0.2)


# mức bù (dB) để các tiếng nghe to ngang nhau SAU loa điện thoại khi gọi bằng tên trong SU_KIEN; riêng ẦM to hơn hẳn
_BU = dict(l_am=0, l_bich=4, l_bep=3.5, l_boing=2.7, l_tom=2.6, l_vut=-4.5, l_poc=4.3, l_rop=-0.8, l_bot=4, l_sap=5, l_keng=-1.4, l_toe=-2.3, l_phut=0.8, l_leng=-1.5)
BANK_LOP = {k: (lambda f=globals()[k], b=10 ** (b / 20): f() * b) for k, b in _BU.items()}
BANK = dict(cheo=cheo, bom=bom, go=go, rung_cay=rung_cay, vut=vut, roi=roi, oa=oa, hayza=hayza, hoang=hoang,
            hihi=hihi, haha=haha, ting=ting, pop=pop, e=e, **BANK_LOP)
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


# ---------------------------------------------------------------- không gian hai kênh, nhiều lớp gần xa (Xưởng 24/12, SKILL.md 3p)
# Dùng: NN.phoi_cuoi(m, canh='vuon'). Nguồn ngẫu nhiên riêng nên không làm lệch tiếng của tập cũ.
def _khong_gian(dur, seed):
    """Trả về (n, t, r, dat): dat(x, giây, to, trái phải -1..1, xa 0..1) đặt một tiếng vào cảnh; xa thì mờ dải cao và có vang."""
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); O = np.zeros((2, n + SR)); V = np.zeros((2, n + SR))
    def dat(x, t0, to=1.0, pan=0.0, xa=0.0):
        i = int(t0 * SR); x = _loc(x, None, 9000 - 6200 * xa) if xa > .05 else x; m = min(len(x), n + SR - i)
        if m > 0 and i >= 0:
            g = to * np.array([[min(1, 1 - pan)], [min(1, 1 + pan)]]); O[:, i:i + m] += g * x[:m] * (1 - .5 * xa); V[:, i:i + m] += g * x[:m] * xa
    return n, t, r, dat, O, V
def _dong_kg(n, r, O, V):
    ir = np.stack([_loc(np.random.default_rng(q).normal(0, 1, int(.9 * SR)), 300, 4200) * np.exp(-np.arange(int(.9 * SR)) / SR * 6.5) for q in (31, 32)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    import scipy.signal as sg
    o = O + .55 * np.stack([sg.fftconvolve(V[c], ir[c])[:V.shape[1]] for c in (0, 1)]); o = o[:, :n]; k = min(n, int(.05 * SR)); o[:, :k] *= np.linspace(0, 1, k); o[:, -k:] *= np.linspace(1, 0, k)
    return o / (np.sqrt((o ** 2).mean()) + 1e-9) * .04
def _gio(n, r, lo, hi, hz=.35, sau=.6):
    """Gió hai kênh: nhiễu phồng xẹp không đều, hai tai khác nhau."""
    k = max(6, int(n / SR * hz * 3) + 5); e = np.interp(np.arange(n), np.linspace(0, n, k), r.uniform(1 - sau, 1, k)) ** 1.6
    return np.stack([_loc(r.normal(0, 1, n), lo, hi) * np.roll(e, int(q * .22 * SR)) for q in (0, 1)])
def _hot(r, not_, dt=.11, tru=.03):
    """Một câu chim: not_ = [(Hz đầu, Hz cuối, giây)], có hoạ âm nhẹ và cách quãng."""
    o = []
    for a, b, d in not_:
        u = _t(d); f = a + (b - a) * (u / d) ** .8 + 60 * np.sin(2 * np.pi * 28 * u); ph = 2 * np.pi * np.cumsum(f) / SR; o += [(np.sin(ph) + .18 * np.sin(2 * ph)) * np.sin(np.pi * u / d) ** .7, np.zeros(int(max(.01, r.normal(dt, tru)) * SR))]
    return np.concatenate(o)
def _chim_vuon(r):
    k = r.integers(4); c = r.uniform(.92, 1.1)
    if k == 0: return _hot(r, [(2100 * c, 2700 * c, .09), (2750 * c, 2300 * c, .10), (2450 * c, 3050 * c, .13), (2900 * c, 2050 * c, .16)], .05)       # chào mào: bốn tiếng lên xuống
    if k == 1: return _hot(r, [(3600 * c, 4300 * c, .035)] * int(r.integers(3, 6)), .085, .02)                                                        # sẻ ríu rít
    if k == 2: return _hot(r, [(1750 * c, 1900 * c, .12), (1900 * c, 2500 * c, .20)], .06)                                                               # tu hú non: hai tiếng hỏi
    return _hot(r, [(4800 * c, 3900 * c, .05), (4700 * c, 3700 * c, .05), (4600 * c, 3300 * c, .11)], .035)
def _cu_gay(r):
    c = r.uniform(.95, 1.05); return _hot(r, [(520 * c, 500 * c, .16), (610 * c, 560 * c, .30), (520 * c, 490 * c, .22)], .07, .01)
def _ga_xa(r):
    u = _t(1.25); f = np.interp(u, (0, .12, .25, .34, .55, .95, 1.25), (520, 760, 640, 700, 1050, 980, 620)) * (1 + .012 * np.sin(2 * np.pi * 17 * u)); e = np.interp(u, (0, .03, .14, .17, .28, .32, .5, 1.0, 1.25), (0, .8, .7, .1, .7, .15, 1, .8, 0)); ph = 2 * np.pi * np.cumsum(f) / SR
    return _loc(sum(np.sin(k * ph) / k ** .8 for k in range(1, 7)), 500, 5000) * e / 2
def _noi_xa(r, d):
    """Một người nói ở xa: chuỗi âm tiết nguyên âm, không ra chữ."""
    o = np.zeros(int(d * SR)); i = 0; f0 = r.uniform(130, 330); A = ((750, 1250), (520, 1850), (330, 2200), (480, 900), (620, 1500))
    while i < len(o) - 2000:
        L = r.uniform(.09, .26); u = _t(L); f = f0 * r.uniform(.85, 1.25) * (1 + r.uniform(-.2, .15) * u / L); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; a, b = A[r.integers(5)]; x = _loc(s, a * .75, a * 1.3) + .6 * _loc(s, b * .85, b * 1.18); x *= np.sin(np.pi * u / L) ** .6 * r.uniform(.5, 1)
        m = min(len(x), len(o) - i); o[i:i + m] += x[:m]; i += int((L + (r.uniform(.25, .9) if r.random() < .16 else r.uniform(0, .04))) * SR)
    return o
def canh(kieu, dur, seed=2412):
    """Không gian của bối cảnh, mảng (2, n) mức chuẩn 0,04 RMS. kieu:
    'vuon' sân vườn trưa: gió qua lá, chim nhiều loài gần xa, gà gáy xa | 'ruong' đồng lúa: gió dài, cu gáy, côn trùng
    'bien' sóng xô rồi rút, hải âu | 'bep' lửa củi, nồi sôi lục bục | 'san_khau' đám đông làng rì rầm, tiếng hắng, gà cục tác | 'dem' dế, ếch, gió nhẹ."""
    n, t, r, dat, O, V = _khong_gian(dur, seed + sum(map(ord, kieu))); them = lambda x, a: O.__setitem__((slice(None), slice(0, n)), O[:, :n] + a * x / (np.sqrt((x ** 2).mean()) + 1e-9))
    rai = lambda tb: np.sort(r.uniform(0, max(.05, dur - .3), r.poisson(dur / tb) + 1))
    if kieu == 'vuon':
        them(_gio(n, r, 350, 2600), .020); them(_gio(n, r, 2800, 8000, .6, .9), .012)
        [dat(_chim_vuon(r), a, r.uniform(.03, .10), r.uniform(-.9, .9), r.uniform(.15, .9)) for a in rai(.85)]; dat(_ga_xa(r), r.uniform(.3, max(.4, min(6, dur * .4))), .07, -.7, .95)
    elif kieu == 'ruong':
        them(_gio(n, r, 220, 1500, .22, .8), .030); them(_gio(n, r, 2200, 6500, .3, .9), .012); them(np.stack([np.sin(2 * np.pi * f * t) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 21 * t + f))) * (.6 + .4 * np.sin(2 * np.pi * .31 * t + f)) for f in (5200, 5480)]), .004)
        [dat(_cu_gay(r), a, .10, r.uniform(-.8, .8), r.uniform(.5, .95)) for a in rai(3.2)]; [dat(_chim_vuon(r), a, r.uniform(.02, .06), r.uniform(-.9, .9), r.uniform(.4, .95)) for a in rai(2.2)]
    elif kieu == 'bien':
        q = np.zeros((2, n)); a = -1.5
        while a < dur:
            L = r.uniform(3.4, 5.2); u = np.clip((t - a) / L, 0, 1); e = np.where(u < .32, (u / .32) ** 2.2, np.exp(-(u - .32) * 4.6)) * (u > 0) * (u < 1); p = r.uniform(-.4, .4)
            for c in (0, 1): z = r.normal(0, 1, n); q[c] += e * (1 + p * (2 * c - 1)) * (_loc(z, 180, 1100) * 1.3 + _loc(z, 1500, 7000) * np.clip(u * 3, 0, 1) * .8)
            a += L * r.uniform(.55, .8)
        them(q, .038); them(_gio(n, r, 120, 600), .008); [dat(_hot(r, [(1500, 2100, .14), (2050, 1350, .34)] + [(1900, 1300, .22)] * int(r.integers(1, 4)), .08), a, .05, r.uniform(-.9, .9), .8) for a in rai(5)]
    elif kieu == 'bep':
        them(_gio(n, r, 120, 900, .8, .5), .014)
        for _ in range(int(dur * 11)): L = r.uniform(.002, .010); u = _t(L * 4); dat(r.normal(0, 1, len(u)) * np.exp(-u / L), r.uniform(0, dur), .16 * r.random() ** 2.5, r.uniform(-.6, .2), .1)
        for _ in range(int(dur * 9)): u = _t(.05); f = r.uniform(260, 620); dat(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * u / .05)) / SR) * np.exp(-u * 70), r.uniform(0, dur), .05 * r.uniform(.3, 1), r.uniform(0, .6), .1)
    elif kieu == 'san_khau':
        for q in range(13): dat(_noi_xa(r, dur), 0, .05 * r.uniform(.4, 1), r.uniform(-1, 1), r.uniform(.45, 1))
        them(_gio(n, r, 200, 900, .4, .4), .006); [dat(_hot(r, [(900, 700, .06), (1150, 700, .09)][:int(r.integers(1, 3))], .05), a, .05, r.uniform(-.8, .8), .5) for a in rai(1.6)]                              # gà cục tác
        for a in rai(4.5): u = _t(.11); dat(_loc(r.normal(0, 1, len(u)), 500, 2200) * np.exp(-u * 34), a, .05, r.uniform(-.8, .8), .6)                                                                           # tiếng hắng, ghế kéo
    elif kieu == 'dem':
        them(np.stack([np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 27 * t + f) > 0) * np.clip(4 * np.sin(2 * np.pi * h * t + f), 0, 1) for f, h in ((4350, 1.35), (4020, 1.1))]), .012); them(_gio(n, r, 150, 800, .25, .7), .012)
        for a in rai(1.5): u = _t(.22); dat(sum(np.sin(2 * np.pi * f * u) for f in (310, 620, 930)) * (.5 + .5 * np.sin(2 * np.pi * 38 * u)) * np.sin(np.pi * u / .22), a, .035, r.uniform(-.9, .9), .7)
    else: raise ValueError(f'canh: chưa có không gian {kieu!r}, chọn vuon, ruong, bien, bep, san_khau, dem')
    return _dong_kg(n, r, O, V)


def _doc(p):
    with wave.open(p, 'rb') as w:
        ch, n = w.getnchannels(), w.getnframes()
        d = np.frombuffer(w.readframes(n), np.int16).astype(np.float32).reshape(-1, ch) / 32767
    return d.mean(axis=1)


def tron(out_wav, dur, su_kien, nhac_wav=None, lang=(), nhac=0.32, nen=1.0, dong=0.8, nhac_mang=None, ne=0.6, nen_kieu='cho_noi', phoi=None):
    """nhac_mang: mảng nhạc mono (vd. nhac_hatgao.tao) thay cho nhac_wav. ne: nhạc tự hạ khi nhân vật 'nói' (0,4 = còn 60 %).
    nen_kieu: 'cho_noi' | 'dong_que' | 'mua' | 'bep' | None.
    phoi: None = cách trộn cũ; 'day' (23/12) = bộ phối cuối nhac_nhay.phoi_cuoi, cân theo loa điện thoại, ra thẳng -14 LUFS (cần scipy)."""
    if phoi == 'day':
        return _tron_day(out_wav, dur, su_kien, nhac_wav, lang, nhac, nen, dong, nhac_mang, nen_kieu)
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


def _tron_day(out_wav, dur, su_kien, nhac_wav, lang, nhac, nen, dong, nhac_mang, nen_kieu):
    """Trộn kiểu mới: tách kênh rồi đưa vào phoi_cuoi. nhac, nen giữ nghĩa cũ (tương đối: 0,55 và 0,7 là mức chuẩn)."""
    import nhac_nhay as NN
    global RL
    RL = np.random.default_rng(2312); NN.lam_moi(); n = int(dur * SR); B = NN.Ban(dur)
    m = nhac_mang if nhac_mang is not None else (_doc(nhac_wav) if nhac_wav else np.zeros(n))
    if m.ndim == 1:
        m = np.stack([m, m])          # độ rộng lấy từ phòng vang, không trễ một bên (trễ sẽ khoét tiếng khi loa điện thoại cộng một kênh)
    m = np.pad(m[:, :n], ((0, 0), (0, max(0, n - m.shape[1])))).astype(float); g = np.ones(n)
    for a, z in lang:
        i, j = int(a * SR), int(z * SR); g[i:j] = 0; f1 = min(i, int(0.06 * SR)); g[i - f1:i] = np.linspace(1, 0, f1); r = np.linspace(0, 1, int(0.25 * SR)); g[j:j + len(r)] = r[:len(g[j:j + len(r)])]
    B.k['nhac'][:] = m * g; B.gui += m * g * 0.22
    for ev in su_kien:
        at, ten = ev[0], ev[1]; gain = ev[2] if len(ev) > 2 else 1.0; pan = ev[3] if len(ev) > 3 else 0.0; giong = ten.partition('@')[0] in AM_GIONG
        B.them('giong' if giong else 'sfx', am(ten) * dong * gain * (0.7 if ten in ('go', 'pop', 'cheo', 'ting') else 1.0), at, 1.0, pan, 0.12 if giong else 0.18)
    if nen_kieu:
        b = NEN[nen_kieu](dur)[:n] * nen; B.k['trong'] += np.stack([b, np.roll(b, 300)])
    NN.ghi(NN.phoi_cuoi(B, muc=dict(nhac=nhac / 0.55, trong=1.0), can=False), out_wav)
