"""Bài "Trâu Dậm" – nhạc tập đặc biệt Tiệc âm nhạc ngoài trời (34 s, 120 BPM, 17 ô nhịp). Chạy: python3 bai_tiec.py ra.wav"""
import numpy as np, sys
import nhac_nhay as N
from nhac_nhay import K, P, O, SR
MUC = dict(trong=.74, bass=1.0, nhac=1.95, giong=1.25, sfx=1.0)
T_DAM = [20.0, 23.0, 25.0, 27.0, 33.5]          # các cú dậm của Trâu (hình dùng chung mốc này)
A = [(0, 67, 2), (2, 72, 2), (4, 74, 3), (7, 79, 3), (10, 76, 2), (12, 74, 2), (14, 72, 2)]          # Sol Đô Rê SOL Mi Rê Đô
B = [(0, 74, 3), (3, 76, 3), (6, 74, 2), (8, 72, 2), (10, 69, 2), (12, 67, 4)]
B2 = [(0, 74, 3), (3, 76, 3), (6, 79, 2), (8, 81, 2), (10, 79, 2), (12, 84, 4)]
HA = {'A': ((48, (60, 64, 67, 74)), (45, (60, 64, 69, 72))), 'B': ((41, (57, 60, 65, 74)), (43, (59, 62, 67, 74)))}


def lam(dur=34.0):
    m = N.Ban(dur); kk = []
    kick, clap, hh, ho, shk, snap, cb = N.kick(), N.vo_tay(), N.hat(), N.hat(True), N.lac_tay(), N.bup(), N.chuong_trau()
    hey = N.hey(); hgn = N.hat_cau('02_hat_gao_ne', [(.075, .25, 72, .24), (.285, .47, 74, .24), (.485, .80, 79, .42)])
    hgn2 = N.hat_cau('02_hat_gao_ne', [(.075, .25, 67, .24), (.285, .47, 69, .24), (.485, .80, 76, .42)], 1.5)

    def giai_dieu(t, nots, ds, amp=1.0):
        for k, n, d in nots:
            tt = t + k * K
            if 'trung' in ds: m.them('nhac', N.trung(n), tt, .34 * amp, -.18, .25); m.them('nhac', N.trung(n + 12), tt, .10 * amp, .3, .3)
            if 'tranh' in ds: m.them('nhac', N.tranh(n, .7, 2 if k == 7 else 0), tt, .30 * amp, .22, .3)
        if 'sao' in ds:
            c = []; q = 0
            for k, n, d in nots:
                if k > q: c.append((c[-1][0] if c else n, (k - q) * K))
                c.append((n, d * K)); q = k + d
            m.them('nhac', N.sao([(a + 12, b) for a, b in c]), t, .17 * amp, 0, .4)
        if 'la' in ds:
            for fm, dn, pan, a in ((1.36, 0, 0, .34), (1.52, 0, -.55, .17), (1.2, -12, .55, .15), (1.44, 0, .4, .15)):
                c = []; q = 0
                x = N.la([(n + dn, d * K) for k, n, d in nots], fm, int(fm * 100)); m.them('giong', x, t, a * amp, pan, .35)

    def bas(t, hoa, amp=1.0, kieu='nhay'):
        for h in (0, 1):
            g = hoa[h][0] - 12
            buoc = ((2, 0, 1.6), (3, 12, .9), (6, 0, 1.6), (7, 7, .9)) if kieu == 'nhay' else ((0, 0, 3), (3, 0, .9), (4, 12, 1.5), (6, 0, 1.5))
            for k, q, d in buoc: m.them('bass', N.bass(g + q, d * K), t + (8 * h + k) * K, .50 * amp)

    def dem(t, hoa, amp=1.0, kieu='cat'):
        for h in (0, 1):
            if kieu == 'cat':
                for k in (2, 5, 6): m.them('nhac', N.hop_am(hoa[h][1], .16, 3400, 9), t + (8 * h + k) * K, .20 * amp, 0, .25)
            else: m.them('nhac', N.hop_am(hoa[h][1], 8 * K, 4600), t + 8 * h * K, .20 * amp, 0, .15)

    def trong_nen(t, day=1.0, hat_=True, vt=True, k4=(0, 1, 2, 3)):
        for b in range(4):
            if b in k4: m.them('trong', kick, t + b * P, .82 * day); kk.append(t + b * P)
            if vt and b % 2: m.them('trong', clap, t + b * P, .46 * day, 0, .18)
            if hat_:
                m.them('trong', ho, t + (b + .5) * P, .15 * day, .1)
                for q in (0, 1, 3): m.them('trong', hh, t + b * P + q * K, (.10, .06, 0, .075)[q] * day, .25)
                for q in range(4): m.them('trong', shk, t + b * P + q * K, (.05, .03, .07, .04)[q] * day, -.35)

    # ô 0 (0–2 s): móc câu – đang bay giữa điệp khúc, rồi tua lại (ghép sau cùng)
    # ô 1–2 (2–6 s): vào tiệc
    for i, (gd, h) in enumerate(((A, 'A'), (B, 'B'))):
        t = 2 + 2 * i; trong_nen(t); bas(t, HA[h]); dem(t, HA[h], .9); giai_dieu(t, gd, ('trung',) if i == 0 else ('trung', 'tranh'))
    m.them('trong', N.chum(), 2.0, .30, 0, .2)
    m.them('giong', hgn, 3.0, .62, 0, .22); m.them('giong', hgn2, 3.0, .26, .4, .25); m.them('giong', hey, 4.0, .42, 0, .3)
    # ô 3–5 (6–12 s): từng bạn trổ tài
    trong_nen(6); bas(6, HA['A']); dem(6, HA['A']); giai_dieu(6, A, ('trung', 'tranh'))
    for q in range(4):          # Hạt Nếp dẻo: tiếng dây cao su kéo giãn theo phách
        t_ = N.T_(.42); s_ = np.sin(2 * np.pi * np.cumsum(230 * 2 ** (1.1 * np.sin(np.pi * t_ / .42) * (1 if q % 2 == 0 else .7))) / SR) * np.sin(np.pi * t_ / .42) ** .6
        m.them('sfx', N.dinh(np.tanh(2 * s_)), 6 + q * P, .15, -.2 if q % 2 else .2, .2)
    trong_nen(8); bas(8, HA['B']); dem(8, HA['B']); giai_dieu(8, B2, ('trung', 'tranh', 'sao'))
    for q in range(16):         # Giọt Mưa xoay: giọt nước tí tách theo móc kép
        t_ = N.T_(.07); m.them('sfx', np.sin(2 * np.pi * np.cumsum((1500 + 180 * (q * 5 % 7)) * (1 + 1.3 * t_ / .07)) / SR) * np.exp(-t_ * 55), 8 + q * K, .13, np.sin(q * .8) * .7, .35)
    trong_nen(10, 1, True, True, (0, 1, 2)); bas(10, HA['A'], .9); dem(10, HA['A'], .7)
    for q, (t0, f0, f1, d) in enumerate(((10.0, 700, 260, .12), (10.125, 260, 900, .12), (10.375, 900, 250, .1), (10.5, 300, 1100, .13), (10.75, 1000, 300, .2), (11.0, 600, 240, .12), (11.125, 260, 1000, .12))):
        t_ = N.T_(d); ph = np.cumsum(np.linspace(f0, f1, len(t_))) / SR; x = (2 * (ph % 1) - 1) + .5 * N.loc(N.R.normal(0, 1, len(t_)), 1000, 5000)      # quẹt đĩa
        m.them('sfx', N.loc(x, 300, 4500) * np.hanning(len(t_)), t0, .20, (-1) ** q * .3)
    for q, t0 in enumerate((10.0, 11.0)):                                    # tiếng ngáy khò khò của DJ (lên cao, dễ thương)
        t_ = N.T_(.55); x = np.sin(2 * np.pi * np.cumsum(330 + 190 * np.sin(np.pi * t_ / .55)) / SR) * (.55 + .45 * np.sin(2 * np.pi * 26 * t_)) * np.sin(np.pi * t_ / .55); m.them('sfx', x, t0 + .3, .16, .1, .2)
    m.them('giong', hey, 6.0 - P / 2 * 0, .30, 0, .3); m.them('giong', hey, 8.0, .30, 0, .3)
    cuoi = N.hop_am((60, 64, 69, 72), .5, 3500); m.them('nhac', N.dung_dia(np.tile(cuoi, 2), .5), 11.5, .34); m.them('bass', N.dung_dia(np.tile(np.stack([N.bass(33, .5)] * 2), 2), .5), 11.5, .5)
    # ô 6 (12–14 s): "Tui… đâu có biết nhảy" – chỉ còn dế và đàn bầu
    m.them('sfx', N.de(2.1), 11.95, .055, .5, .2); m.them('nhac', N.bau_buon(), 12.0, .15, 0, .5)
    # ô 7 (14–16 s): "Để tui! Để tui!" – búng tay, chỉ bước
    for b in range(4): m.them('trong', snap, 14 + b * P, .62, .2, .25); m.them('trong', kick, 14 + b * P, .30)
    m.them('giong', N.hat_cau('04_de_tui', [(.115, .30, 67, .2), (.36, .60, 72, .28)] + [(.63, .81, 69, .2), (.885, 1.12, 76, .30)]), 14.0, .92, -.1, .18)
    for k, n in ((0, 67), (2, 72), (4, 74), (8, 79), (12, 60)): m.them('nhac', N.trung(n), 14 + k * K, .38, -.1, .3)
    m.them('bass', N.bass(36, .3), 14, .4); m.them('bass', N.bass(43, .3), 15, .4); m.them('trong', N.tom(50), 15.5, .32, 0, .2)
    # ô 8 (16–18 s): Trâu thử LẮC… LẮC… (chuông cổ kêu)
    for t0 in (16.0, 17.0):
        for q, c in enumerate((1.0, .84, 1.0, .84)): m.them('sfx', N.chuong_trau(c), t0 + q * K, .52 - .08 * q, .15 * (-1) ** q, .25)
    for b in range(4): m.them('trong', kick, 16 + b * P, .5 + .06 * b); kk.append(16 + b * P)
    for q in range(8): m.them('trong', snare_ := N.snare(), 16 + q * 2 * K, .07 + .014 * q, 0, .1)
    m.them('nhac', N.hop_am((60, 64, 67, 72), 2.0, 900), 16, .12, 0, .2)
    # ô 9 (18–20 s): nhấc chân cao dần, trống dồn, rồi IM
    for q in range(10): m.them('trong', N.snare(), 18 + q * K, .17 + .022 * q, 0, .1)
    for b in range(3): m.them('trong', kick, 18 + b * P, .6 + .05 * b)
    m.them('nhac', N.hop_am((60, 65, 69, 74), 1.25, 2400), 18, .17, 0, .2); m.them('sfx', N.len_day(1.25), 18, .34)
    # ô 10 (20–22 s): DẬM!!! cả nhóm bay chậm
    m.them('sfx', N.bum(), 20.0, 1.25); m.them('trong', N.chum(2.0), 20.0, .42, 0, .4)
    m.them('nhac', N.hop_am((48, 60, 67, 74, 79), .35, 5200, 3), 20.0, .4, 0, .5)
    for q, n in enumerate((67, 69, 72, 74, 76, 79, 81, 84, 86, 88)): m.them('nhac', N.tranh(n, .9), 20.25 + q * K * .5, .16 + .008 * q, -.6 + .13 * q, .6)     # vuốt đàn tranh lên trời
    for q, n in enumerate((88, 84, 81, 79, 76, 74, 72)): m.them('nhac', N.tranh(n, .9), 21.0 + q * K * .5, .16, .6 - .17 * q, .6)
    for q in range(4): m.them('trong', N.tom((55, 52, 48, 43)[q]), 21.5 + q * K, .42 + .06 * q, -.4 + .27 * q, .15)
    m.them('sfx', N.len_day(1.0), 21.0, .20)
    # ô 11–13 (22–28 s): ĐIỆP KHÚC – mỗi ô LẮC · LẮC · DẬM · BAY
    for i, (gd, h) in enumerate(((A, 'A'), (B, 'B'), (B2, 'B'))):
        t = 22 + 2 * i; trong_nen(t, 1.05, True, False, (0, 1, 2)); bas(t, HA[h], 1.05, 'day'); dem(t, HA[h], 1.0, 'dai'); dem(t, HA[h], .55); giai_dieu(t, gd, ('trung', 'tranh', 'sao', 'la'), 1.0)
        for b in (0, 1): m.them('trong', clap, t + b * P, .62, 0, .22); m.them('trong', N.snare(), t + b * P, .2)
        m.them('sfx', N.bum()[:int(.62 * SR)] * np.linspace(1, 0, int(.62 * SR)) ** .6, t + 2 * P, .85); m.them('trong', clap, t + 2 * P, .4, 0, .3)
        x = N.len_day(.46, 700, 5200)[::1]; m.them('sfx', x, t + 3 * P, .16); m.them('giong', hey, t + 3 * P, .50, 0, .4)
        for k in (0, 3, 6, 8, 11): m.them('trong', cb, t + k * K, .20, .3, .15)
        m.them('trong', N.chum(1.6), t, .26, 0, .2)
    m.them('giong', N.reo(1.5, 9), 21.9, .30, 0, .3); m.them('giong', N.reo(1.2, 5), 11.9 - 8.0, .16, 0, .3)
    # ô 14 (28–30 s): chốt, tạo dáng
    m.them('trong', kick, 28, .95); kk.append(28.0); m.them('trong', N.chum(2.2), 28, .4, 0, .4); m.them('nhac', N.hop_am((48, 55, 64, 72, 79, 84), 1.0, 5200, 2.2), 28, .42, 0, .5)
    m.them('bass', N.bass(36, .7), 28, .6); m.them('giong', N.reo(1.7), 28.02, .34, 0, .3); m.them('giong', hey, 28.0, .5, 0, .4)
    for k, n in ((0, 84), (1, 79), (2, 84)): m.them('nhac', N.trung(n), 28 + k * K, .3, 0, .4)
    # ô 15 (30–32 s): DJ vừa hỏi "tiệc bắt đầu chưa vậy?" → cả nhóm đứng hình → "ba-đùm-chíu" → cười
    for t0, nn, v in ((30.75, 55, .75), (30.875, 47, .85)): m.them('trong', N.tom(nn), t0, v, 0, .15)
    m.them('trong', kick, 31.0, .9); kk.append(31.0); m.them('trong', N.chum(1.0), 31.0, .42, 0, .3); m.them('giong', N.reo(1.0, 7), 31.05, .24, 0, .3); m.them('giong', hey, 31.0, .3, 0, .3)
    for k, n in ((0, 72), (1, 76), (2, 79), (3, 84)): m.them('nhac', N.trung(n), 31.0 + k * K, .30, 0, .3); m.them('nhac', N.tranh(n, .6), 31.0 + k * K, .18, .2, .3)
    m.them('bass', N.bass(36, .3), 31.0, .5); m.them('bass', N.bass(43, .3), 31.5, .5); m.them('trong', clap, 31.5, .5, 0, .2)
    # ô 16 (32–34 s): Trâu nhấc chân, DẬM lần nữa ở 33,5 s (nối khung đầu)
    for k, n in ((0, 67), (2, 72), (4, 74)): m.them('nhac', N.trung(n), 32 + k * K, .32, 0, .3); m.them('nhac', N.tranh(n, .6), 32 + k * K, .2, .2, .3)
    for q in range(8): m.them('trong', N.snare(), 32.25 + q * K, .10 + .028 * q, 0, .1)
    for t0 in (32.0, 32.5, 33.0): m.them('trong', kick, t0, .7)
    m.them('sfx', N.len_day(1.1), 32.2, .26); m.them('sfx', N.bum(), 33.5, 1.2); m.them('trong', N.chum(.5), 33.5, .4)
    # câu cửa miệng (giọng anh Minh, em bé mức 1)
    m.them('giong', N.cau('01_ua'), 19.32, .62, 0, .15); m.them('giong', N.cau('03_troi_dat_oi'), 20.42, .75, 0, .25)
    y = N.cau('01_ua', .86); m.them('sfx', N.bup(), 29.2, .5); m.them('giong', y, 29.34, .60, 0, .2)                       # DJ Cà Phê ngái ngủ: "Ủa?"
    return m, kk


if __name__ == '__main__':
    m, kk = lam(); o = m.tron(kk, MUC); a = o[:, int(22 * SR):int(23.35 * SR)].copy()          # móc câu mượn điệp khúc
    a[:, -400:] *= np.linspace(1, 0, 400); o[:, :a.shape[1]] = a * .9
    h = N.cau('11_a_a_a')[int(.1 * SR):] * .6; o[:, :len(h)] += h * (np.linspace(1, 0, len(h)) ** .3)
    r = N.tua(o[:, int(22 * SR):int(25 * SR)], .62); i = int(1.36 * SR); o[:, i:i + r.shape[1]] = r * .7; o[:, i + r.shape[1]:int(2 * SR)] = 0
    N.ghi(N.hoan_thien(N.sang_tran(o)), sys.argv[1]); print('ok', sys.argv[1], np.sqrt((o ** 2).mean()))
