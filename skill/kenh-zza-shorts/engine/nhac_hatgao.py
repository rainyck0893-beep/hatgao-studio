"""Nhạc chủ đề Hạt Gạo (19/12, bản 2 sau kiểm duyệt; Duet viết, ĐX05) – dấu ấn âm thanh của series, tự soạn, tự tổng hợp.

CHỮ KÝ NHẠC (1,8 giây, dễ nhớ nhờ cú nhảy quãng 8 rồi ngân rung ở đỉnh, kết về Hò):
    Sol4 – Đô5 – Rê5 ↗ SOL5 (ngân, rung) – Mi5 – Rê5 – Sol4      (Hò = Sol: Hò–Xự–Xang–Xê–Cống = Sol–La–Đô–Rê–Mi)
Nhạc cụ tổng hợp: ĐÀN BẦU (luyến, rung tăng dần, có tiếng gảy), ĐÀN KÌM gảy móc đen, BASS ngân quãng 5 Sol–Rê
(xen Đô–Sol), SONG LANG chỉ gõ cuối câu. Không dùng nốt Fa, không vòng hợp âm kiểu pop. 120 BPM.
Mỗi tập dùng chữ ký 3 lần: MỞ (đầy đủ), GAG (bị cắt ngay trước nốt đỉnh + tiếng dây "tưng"), KẾT (đầy đủ, ngân Sol).

    import nhac_hatgao as NH
    NH.tao(dur, [(0.0, 'nhan'), (0.8, 'chu_ky'), (2.6, 'nen', 7.1), (7.15, 'chu_ky_cat'),
                 (8.75, 'truot', 9.35), (10.0, 'ket')], 'ra.wav')
Đoạn: 'nhan' 1 nốt đàn bầu nhấn | 'chu_ky' chữ ký đầy đủ | 'nen' đệm nhẹ tới giây t1 (mảnh 3 nốt nhắc chữ ký mỗi 4 s)
      | 'chu_ky_cat' 3 nốt đầu rồi "tưng" (0,7 s) | 'truot' đàn bầu trượt Sol5 → Sol4 từ t0 tới t1 (vẽ theo cú rơi)
      | 'ket' chữ ký + ngân Sol, bass, song lang "cốc cốc" (2,8 s). Giữa các đoạn là im lặng (khoảng lặng hài).
      | 'chu_ky_hut' (ĐX12) 3 nốt + đàn bầu vuốt lên nhưng hụt đỉnh, tắt cụt bằng TIẾNG ĐỒ VẬT của áo (Noel: chuông rơi
        lạch cạch; Tết: pháo tép lẹt đẹt; mưa: giọt nước tí tách; không áo: "tưng") (~1,8 s).

ÁO NHẠC THEO DỊP (ĐX12, Xưởng 21/12) – NH.tao(dur, doan, ra, ao='noel'|'tet'|'mua'|None). Lõi 7 nốt KHÔNG đổi (nhận diện
series); áo chỉ thêm lớp nhạc cụ quanh 'chu_ky', 'ket' và 'nen':
    'noel': chuông xe trượt lắc theo móc đơn + chuông ngân (glockenspiel) nhân đôi nốt đỉnh Sol6.
    'tet' : trống lân "tùng – tùng – cắc" theo phách + chũm chọe ở nốt đỉnh + pháo tép ở cuối 'ket'.
    'mua' : giọt nước tí tách (gảy cao, ngẫu nhiên) + tiếng mưa rì rào rất nhỏ dưới 'nen'.
Trong file tập: AO_NHAC = 'noel' (am_thanh_lop.py tự truyền vào). Không khai báo thì như cũ.
"""
import numpy as np, wave

SR = 44100
BPM = 120; B = 60 / BPM          # 1 phách = 0,5 s; móc đơn 0,25 s
D8 = B / 2


def mf(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(d):
    return np.arange(int(d * SR)) / SR


# ---------------------------------------------------------------- nhạc cụ
def dan_bau(cac_not, amp=0.32, rung=True):
    """Đàn bầu: một dây, LUYẾN liền giữa các nốt (trượt cao độ 60 ms), rung (vibrato) tăng dần cuối mỗi nốt.
    cac_not: [(midi, dài giây, kiểu)], kiểu: '' | 'luyen_len' (vuốt lên từ dưới 2 cung) | 'nhan' (nhấn rung mạnh) | 'truot_xuong'."""
    n = sum(int(d * SR) for _, d, _ in cac_not)
    f = np.zeros(n); env = np.zeros(n); i = 0; f_truoc = mf(cac_not[0][0])
    for m, d, kieu in cac_not:
        k = int(d * SR); t = np.arange(k) / SR
        if m is None:              # nghỉ
            f[i:i + k] = f_truoc; i += k; continue
        ft = mf(m)
        g = np.full(k, ft)
        L = min(k, int(0.06 * SR))
        g[:L] = f_truoc + (ft - f_truoc) * (1 - np.cos(np.pi * np.arange(L) / L)) / 2
        if kieu == 'luyen_len':
            L2 = min(k, int(0.16 * SR)); g[:L2] = ft * 2 ** (-2 / 12 * (1 - np.arange(L2) / L2) ** 2)
        if kieu == 'truot_xuong':
            g = ft * 2 ** (-7 / 12 * np.clip(t / d, 0, 1) ** 1.6)
        if kieu == 'truot_xuong8':      # trượt xuống 1 quãng 8, nhanh dần như vật rơi
            g = ft * 2 ** (-1.0 * np.clip(t / d, 0, 1) ** 2)
        sau = np.clip((t - 0.1) / 0.3, 0, 1) * (0.012 if kieu != 'nhan' else 0.029)   # nhấn: rung ±50 cent
        if rung:
            g = g * (1 + sau * np.sin(2 * np.pi * (5.8 if kieu != 'nhan' else 4.8) * t))
        f[i:i + k] = g
        e = np.minimum(1, t / 0.015) * (0.55 + 0.45 * np.exp(-t * 3.5))
        e *= np.minimum(1, (d - t) / 0.04)
        env[i:i + k] = e
        f_truoc = ft; i += k
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph) + 0.04 * np.sin(5 * ph)
    hoi = np.random.default_rng(4).normal(0, 1, len(s))      # hơi dây: nhiễu rất nhỏ đi theo đường bao, bớt chất "điện tử"
    hoi = np.convolve(hoi, np.ones(6) / 6, 'same') * 0.05 * (1 + 0.5 * np.sin(ph * 0.5))
    s = s + hoi + 0.06 * np.sin(4 * ph) * np.sin(0.7 * ph)
    # tiếng gảy (que gảy chạm dây) ở đầu mỗi nốt: nhiễu 5 ms, khoảng -18 dB
    i = 0; rng = np.random.default_rng(9)
    for m, d, _ in cac_not:
        k = int(d * SR)
        if m is not None:
            L = int(0.006 * SR); s[i:i + L] += 0.25 * rng.normal(0, 1, L) * np.exp(-np.arange(L) / (0.0015 * SR))
        i += k
    return amp * s * env


def dan_kim(m, d=0.6, amp=0.16):
    """Đàn kìm (nguyệt): gảy sáng, tắt nhanh, hơi rè."""
    t = _t(d); f = mf(m) * (1 + 0.01 * np.exp(-t * 30))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.55 * np.sin(2 * ph) * np.exp(-t * 6) + 0.3 * np.sin(3 * ph) * np.exp(-t * 10) + 0.15 * np.sin(4.02 * ph) * np.exp(-t * 14)
    return amp * s * np.exp(-t * 7) * (1 - np.exp(-t * 900))


def bass(m, d=0.9, amp=0.22):
    t = _t(d); ph = 2 * np.pi * mf(m) * t
    return amp * (np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph)) * np.exp(-t * 3.2) * (1 - np.exp(-t * 300))   # hoạ âm 2–3: nghe được trên loa điện thoại


def song_lang(amp=0.5, cao=1.0):
    """Song lang: tiếng gỗ "cốc" khô, ngắn."""
    t = _t(0.09)
    s = np.sin(2 * np.pi * 1650 * cao * t) * 0.8 + np.sin(2 * np.pi * 2750 * cao * t) * 0.35
    return amp * s * np.exp(-t * 85)


# ---------------------------------------------------------------- giai điệu (Hò = Sol)
CHU_KY = [(67, 0.2, ''), (72, 0.2, ''), (74, 0.3, 'luyen_len'), (79, 0.45, 'nhan'), (76, 0.12, ''), (74, 0.12, ''), (67, 0.45, 'nhan')]   # 1,84 s


class _Ghep:
    def __init__(self, dur):
        self.n = int(dur * SR); self.o = np.zeros(self.n)

    def them(self, s, t0):
        i = int(t0 * SR)
        if i >= self.n or i + len(s) <= 0:
            return
        a = max(0, -i); j = min(self.n, i + len(s))
        self.o[max(0, i):j] += s[a:a + j - max(0, i)]


def tung():
    """Tiếng dây bị chặn "tưng": nốt cao tắt cụt."""
    t = _t(0.18); ph = 2 * np.pi * mf(86) * t
    return 0.25 * (np.sin(ph) + 0.4 * np.sin(2.01 * ph)) * np.exp(-t * 28) * (1 - np.exp(-t * 2000))


# ---------------------------------------------------------------- áo nhạc theo dịp (ĐX12)
_RNG_AO = np.random.default_rng(12)


def chuong_lac(d=0.12, amp=0.32):
    """Chuông xe trượt: 6 quả chuông nhỏ lệch tần 4,2–7,8 kHz va nhau, tắt nhanh."""
    t = _t(d); s = np.zeros_like(t)
    for f in _RNG_AO.uniform(4200, 7800, 6):
        t0 = _RNG_AO.uniform(0, 0.02); m = t >= t0
        s[m] += np.sin(2 * np.pi * f * (t[m] - t0)) * np.exp(-(t[m] - t0) * 45)
    return amp * s / 6


def chuong_ngan(m, d=0.9, amp=0.12):
    """Glockenspiel: hoạ âm không điều hoà 1 : 2,76 : 5,4, tắt chậm."""
    t = _t(d); f = mf(m)
    return amp * (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 6)
                  + 0.2 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 12)) * np.exp(-t * 3.5) * (1 - np.exp(-t * 3000))


def chuong_roi():
    """Chuông rơi lạch cạch: 4 cú va thưa dần, nhỏ dần (quả chuông rơi xuống sàn)."""
    o = np.zeros(int(0.9 * SR)); t = 0.0
    for k, gap in enumerate([0.0, 0.22, 0.16, 0.11]):
        t += gap; s = chuong_lac(0.15, 0.35 * 0.6 ** k); i = int(t * SR); o[i:i + len(s)] += s[:len(o) - i]
    return o


def trong_lan(cao=1.0, amp=0.5):
    """Trống lân "tùng": màng trống trầm 95 Hz trượt xuống + tiếng dùi."""
    t = _t(0.35); f = 95 * cao * (1 + 0.6 * np.exp(-t * 25))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 9) + 0.3 * _RNG_AO.normal(0, 1, len(t)) * np.exp(-t * 120)
    return amp * s


def cac_trong(amp=0.35):
    """Tiếng "cắc" gõ vành trống: gỗ khô cao."""
    return song_lang(amp, 1.45)


def chum_choe(amp=0.07):
    """Chũm chọe (não bạt): nhiễu sáng lọc cao, ngân 0,6 s."""
    t = _t(0.6); n = _RNG_AO.normal(0, 1, len(t)); n = n - np.convolve(n, np.ones(4) / 4, 'same')
    return amp * n * np.exp(-t * 6) * (1 - np.exp(-t * 800))


def phao_tep(n=6, amp=0.14):
    """Pháo tép lẹt đẹt: n tiếng nổ nhỏ, khoảng cách ngẫu nhiên 50–110 ms."""
    o = np.zeros(int((n * 0.12 + 0.1) * SR)); t = 0.0
    for k in range(n):
        L = int(0.03 * SR); s = _RNG_AO.normal(0, 1, L) * np.exp(-np.arange(L) / (0.004 * SR)) * amp * (0.7 + 0.3 * _RNG_AO.random())
        i = int(t * SR); o[i:i + L] += s[:len(o) - i]; t += _RNG_AO.uniform(0.05, 0.11)
    return o


def giot_nuoc(amp=0.22):
    """Giọt nước "tách": cao độ vuốt lên nhanh (bọt khí), tắt rất nhanh."""
    t = _t(0.08); f = _RNG_AO.uniform(1400, 2600) * (1 + 1.2 * t / 0.08)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 60)


def mua_ri_rao(d, amp=0.03):
    n = _RNG_AO.normal(0, 1, int(d * SR)); n = np.convolve(n, np.ones(3) / 3, 'same')
    return amp * n


def _ao_chu_ky(G, t0, ao, ket=False):
    """Lớp áo quanh một lần chữ ký (đầy đủ) bắt đầu ở t0."""
    if ao == 'noel':
        for q in range(8 if not ket else 11):
            G.them(chuong_lac(), t0 + q * D8)
        G.them(chuong_ngan(91), t0 + 0.7)
        if ket:
            G.them(chuong_ngan(79, 1.6, 0.1), t0 + 1.84)
    elif ao == 'tet':
        for q, (k, a) in enumerate([('t', 1), ('t', 0.7), ('c', 1), ('t', 1)]):
            G.them(trong_lan(1.0, 0.45 * a) if k == 't' else cac_trong(), t0 + q * B)
        G.them(chum_choe(), t0 + 0.7)
        if ket:
            G.them(phao_tep(8), t0 + 1.9)
    elif ao == 'mua':
        for q in range(7):
            G.them(giot_nuoc(0.18), t0 + q * D8 + _RNG_AO.uniform(0, 0.08))


def _do_vat_hut(ao):
    if ao == 'noel':
        return chuong_roi() * 1.8
    if ao == 'tet':
        return phao_tep(6, 0.28)
    if ao == 'mua':
        o = np.zeros(int(0.6 * SR))
        for k, t in enumerate([0.0, 0.17, 0.3]):
            s = giot_nuoc(0.5 * 0.7 ** k); i = int(t * SR); o[i:i + len(s)] += s
        return o
    return tung()


def _dem(G, t0, t1, nhe=1.0):
    """Đệm: bass ngân quãng 5 Sol2–Rê3 (ô nhịp lẻ xen Đô3–Sol3), đàn kìm móc đen, song lang 2 ô nhịp một lần ở cuối câu."""
    t = t0; k = 0
    while t < t1 - 0.05:
        o = int((t - t0) / (4 * B) + 1e-6); b = round((t - t0) / B) % 4
        r = (43, 50) if o % 4 != 3 else (48, 55)
        if b == 0:
            G.them(bass(r[0], 1.9, 0.22 * nhe) + np.pad(bass(r[1], 1.9, 0.12 * nhe), (0, 0)), t)
        G.them(dan_kim([r[1] + 12, r[0] + 24, r[1] + 12, r[0] + 26][b], 0.5, 0.07 * nhe), t)
        if o % 2 == 1 and b == 3:
            G.them(song_lang(0.3 * nhe), t + B / 2)
        t += B; k += 1


def tao(dur, doan, ra=None, ao=None):
    """doan: [(giây, ten) hoặc (giây, ten, giây_kết)] – xem đầu file. ao: None | 'noel' | 'tet' | 'mua' (ĐX12).
    Trả về mảng mono (ghi wav nếu có ra)."""
    if ao not in (None, 'noel', 'tet', 'mua'):
        raise ValueError("ao phải là None, 'noel', 'tet' hoặc 'mua'")
    global _RNG_AO
    _RNG_AO = np.random.default_rng(12)      # mỗi lần tạo ra giống nhau (gọi lại cùng áo cho cùng kết quả)
    G = _Ghep(dur)
    for d in doan:
        t0, ten = d[0], d[1]; t1 = d[2] if len(d) > 2 else None
        if ten == 'nhan':
            G.them(dan_bau([(79, 0.6, 'nhan')], 0.3), t0)
        elif ten == 'chu_ky':
            G.them(dan_bau(CHU_KY, 0.36), t0); G.them(bass(43, 1.9, 0.2), t0); G.them(bass(50, 1.9, 0.1), t0)
            G.them(song_lang(0.4), t0 + 1.35); G.them(song_lang(0.3, 1.1), t0 + 1.6)
            _ao_chu_ky(G, t0, ao)
        elif ten == 'chu_ky_hut':     # ĐX12: hụt đỉnh, tắt cụt bằng tiếng đồ vật của áo
            G.them(dan_bau(CHU_KY[:3] + [(79, 0.25, 'luyen_len')], 0.36), t0)
            G.them(_do_vat_hut(ao), t0 + 0.95)
        elif ten == 'nen':      # to hơn, tăng dần về cú gag, mỗi ô nhịp có câu đàn kìm ngũ cung (La, Mi) lấp chỗ trống
            tt = t0; o = 0
            while tt < t1 - 0.05:
                p = (tt - t0) / max(1e-6, t1 - t0); nhe = 2.8 + 0.9 * p
                _dem(G, tt, min(t1, tt + 4 * B), nhe)
                cau = [(76, 69), (74, 72), (69, 67), (72, 76)][o % 4]
                for q, m in enumerate((64, 67) + cau):
                    if tt + 2.5 * B + q * D8 < t1 - 0.1:
                        G.them(dan_kim(m + 12, 0.45, 0.11 * nhe), tt + 2 * B + q * B / 2)
                if ao == 'noel':
                    for q in range(0, 8, 2):
                        G.them(chuong_lac(0.1, 0.22), tt + q * D8)
                elif ao == 'tet':
                    G.them(trong_lan(1.0, 0.2), tt); G.them(trong_lan(1.0, 0.14), tt + 2 * B)
                elif ao == 'mua':
                    G.them(mua_ri_rao(min(4 * B, t1 - tt)), tt)
                    G.them(giot_nuoc(0.1), tt + _RNG_AO.uniform(0, 4 * B))
                tt += 4 * B; o += 1
        elif ten == 'chu_ky_cat':
            G.them(dan_bau(CHU_KY[:3], 0.36), t0); G.them(tung(), t0 + 0.7)
        elif ten == 'truot':
            G.them(dan_bau([(79, t1 - t0, 'truot_xuong8')], 0.36), t0)
        elif ten == 'ket':
            G.them(dan_bau(CHU_KY[:-1] + [(67, 1.0, 'nhan')], 0.36), t0)
            G.them(bass(43, 2.8, 0.24), t0); G.them(bass(50, 2.8, 0.12), t0)
            G.them(dan_kim(67, 1.2, 0.1), t0 + 1.35); G.them(dan_kim(74, 1.2, 0.07), t0 + 1.35)
            G.them(song_lang(0.45), t0 + 1.35); G.them(song_lang(0.45), t0 + 1.6)
            _ao_chu_ky(G, t0, ao, ket=True)
    o = G.o
    # san mức: đường bao RMS 0,4 s, chỗ có nhạc thì kéo về cùng mức (tăng tối đa +9 dB), chỗ im giữ im
    k = int(0.4 * SR); rms = np.sqrt(np.convolve(o ** 2, np.ones(k) / k, 'same')) + 1e-9
    muc = np.median(rms[rms > 1e-3]) if np.any(rms > 1e-3) else 1.0
    gain = np.clip(muc / rms, 1.0, 2.8) * (rms > 2e-3)
    gain = np.convolve(gain, np.ones(k // 2) / (k // 2), 'same') + (rms <= 2e-3) * 1.0
    o = o * np.maximum(gain, 1.0)
    ir = np.random.default_rng(3).normal(0, 1, int(0.35 * SR)) * np.exp(-_t(0.35) * 11); ir[0] = 0
    N = 1 << (len(o) + len(ir)).bit_length()
    wet = np.fft.irfft(np.fft.rfft(o, N) * np.fft.rfft(ir, N), N)[:len(o)]
    o = o + wet / (np.max(np.abs(wet)) + 1e-9) * np.max(np.abs(o)) * 0.18
    o = o / (np.max(np.abs(o)) + 1e-9) * 0.8
    if ra:
        st = np.stack([o, np.concatenate([np.zeros(500), o[:-500]])], 1)
        with wave.open(ra, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
    return o
