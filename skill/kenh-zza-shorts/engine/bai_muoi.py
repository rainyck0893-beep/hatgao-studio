"""Bài "Rắc Rắc Lắc Mặn" – nhạc Tập 10 Hạt Muối (32 s, 120 BPM, 16 ô nhịp). Chạy: python3 bai_muoi.py ra.wav
Giai điệu từ chữ ký Hạt Gạo; mốc hình dùng chung với ep10_muoi. Nhạc có giọng thật: không commit file wav."""
import numpy as np, sys
import nhac_nhay as N
from nhac_nhay import K, P, SR
from bai_tiec import A, B, B2, HA
MUC = dict(trong=.74, bass=1.0, nhac=1.95, giong=1.25, sfx=1.0); DUR = 32.0


def nuoc(d=.5, seed=1, cao=1.0):
    """Nước xịt: nhiễu dải giữa + bọt lách tách."""
    r = np.random.default_rng(seed); t = N.T_(d); x = N.loc(r.normal(0, 1, len(t)), 900 * cao, 5200) * (.7 + .3 * np.sin(2 * np.pi * 17 * t))
    for _ in range(int(d * 34)):
        i = int(r.uniform(0, d - .06) * SR); q = N.T_(.05); f = r.uniform(700, 1900) * cao; x[i:i + len(q)] += 1.6 * np.sin(2 * np.pi * f * (1 + 6 * q) * q) * np.exp(-q * 70)
    return N.dinh(x) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .08)
def rac(seed=0):
    """Muối rơi lạo xạo."""
    r = np.random.default_rng(seed); t = N.T_(.34); x = np.zeros(len(t))
    for _ in range(46): i = int(r.beta(1.3, 2.4) * .3 * SR); q = N.T_(.012); x[i:i + len(q)] += r.uniform(.3, 1) * np.sin(2 * np.pi * r.uniform(5200, 9800) * q) * np.exp(-q * 420)
    return N.dinh(x)
def boing(f0=180, f1=620, d=.34):
    t = N.T_(d); return N.dinh(np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.sin(np.pi * t / d) ** 1.4 + 26 * np.sin(2 * np.pi * 19 * t)) / SR) * np.exp(-t * 5))
def vu(d=.6, f0=500, f1=1600):
    t = N.T_(d); n = np.random.default_rng(4).normal(0, 1, len(t)); q = np.sin(np.pi * t / d); return N.dinh(N.loc(n, f0, f1 * 2) * q * (.45 + .55 * np.sin(2 * np.pi * 13 * t) ** 2))
def bup_(f=520):
    t = N.T_(.16); return N.dinh(np.sin(2 * np.pi * np.cumsum(f * (1 + 2.4 * t / .16)) / SR) * np.exp(-t * 26))


def lam(dur=DUR):
    m = N.Ban(dur); kk = []; kick, clap, hh, ho, shk, snap = N.kick(), N.vo_tay(), N.hat(), N.hat(True), N.lac_tay(), N.bup(); hey = N.hey()

    def gd(t, nots, ds, amp=1.0, cao=0):
        for k, n, d in nots:
            tt = t + k * K; n = n + cao
            if 'trung' in ds: m.them('nhac', N.trung(n), tt, .34 * amp, -.18, .25); m.them('nhac', N.trung(n + 12), tt, .10 * amp, .3, .3)
            if 'tranh' in ds: m.them('nhac', N.tranh(n, .7, 2 if k == 7 else 0), tt, .30 * amp, .22, .3)
        if 'sao' in ds:
            c = []; q = 0
            for k, n, d in nots:
                if k > q: c.append((c[-1][0] if c else n + cao, (k - q) * K))
                c.append((n + cao, d * K)); q = k + d
            m.them('nhac', N.sao([(a + 12, b) for a, b in c]), t, .17 * amp, 0, .4)
        if 'la' in ds:
            for fm, dn, pan, a in ((1.36, 0, 0, .34), (1.52, 0, -.55, .17), (1.2, -12, .55, .15), (1.44, 0, .4, .15)): m.them('giong', N.la([(n + dn, d * K) for k, n, d in nots], fm, int(fm * 100)), t, a * amp, pan, .35)
    def bas(t, hoa, amp=1.0, kieu='nhay', nua=(0, 1)):
        for h in nua:
            g = hoa[h][0] - 12
            for k, q, d in (((2, 0, 1.6), (3, 12, .9), (6, 0, 1.6), (7, 7, .9)) if kieu == 'nhay' else ((0, 0, 3), (3, 0, .9), (4, 12, 1.5), (6, 0, 1.5))): m.them('bass', N.bass(g + q, d * K), t + (8 * h + k) * K, .50 * amp)
    def dem(t, hoa, amp=1.0, kieu='cat', nua=(0, 1)):
        for h in nua:
            if kieu == 'cat':
                for k in (2, 5, 6): m.them('nhac', N.hop_am(hoa[h][1], .16, 3400, 9), t + (8 * h + k) * K, .20 * amp, 0, .25)
            else: m.them('nhac', N.hop_am(hoa[h][1], 8 * K, 4600), t + 8 * h * K, .20 * amp, 0, .15)
    def tr(t, day=1.0, vt=True, k4=(0, 1, 2, 3), phach=(0, 1, 2, 3)):
        for b in phach:
            if b in k4: m.them('trong', kick, t + b * P, .82 * day); kk.append(t + b * P)
            if vt and b % 2: m.them('trong', clap, t + b * P, .46 * day, 0, .18)
            m.them('trong', ho, t + (b + .5) * P, .15 * day, .1)
            for q in (0, 1, 3): m.them('trong', hh, t + b * P + q * K, (.10, .06, 0, .075)[q] * day, .25)
            for q in range(4): m.them('trong', shk, t + b * P + q * K, (.06, .035, .08, .045)[q] * day, -.35)
    bum = N.bum(); nho = lambda d: bum[:int(d * SR)] * np.linspace(1, 0, int(d * SR)) ** .7

    # 2–6: đi vô ruộng muối; mỗi bước cục cơm là một tiếng "bịch"
    for i, (g_, h, ds) in enumerate(((A, 'A', ('trung',)), (B, 'B', ('trung', 'tranh')))): t = 2 + 2 * i; tr(t); bas(t, HA[h]); dem(t, HA[h], .9); gd(t, g_, ds)
    m.them('trong', N.chum(), 2.0, .28, 0, .2)
    for q in range(4): m.them('sfx', nho(.3), 2.5 + q * P, .42)
    m.them('sfx', bup_(420), 4.48, .55, .2, .2); m.them('sfx', rac(1), 4.5, .5, .2, .2)
    for q, n in enumerate((79, 84, 88, 91)): m.them('nhac', N.trung(n), 4.5 + q * K / 2, .30, .3, .5)
    m.them('giong', N.hat_cau('09_hihi', [(.05, .28, 84, .16), (.30, .52, 88, .22)], 1.6) if N.co_giong() else N.la([(84, .16), (88, .22)], 1.6), 5.4, .38, .2, .25)
    # 6–8: LẦN 1 – rón rén, nhảy, BẸP
    tr(6, .85, True, (0, 1), (0, 1)); bas(6, HA['A'], 1, 'nhay', (0,)); dem(6, HA['A'], .8, 'cat', (0,)); gd(6, [q for q in A if q[0] < 7], ('trung', 'tranh'), .9)
    m.them('sfx', vu(.42, 600, 2200), 6.02, .22, .2); m.them('sfx', boing(170, 520), 6.45, .40, -.2, .15); m.them('sfx', vu(.28, 800, 2600), 6.72, .25, -.3)
    m.them('sfx', bum, 7.0, .95); m.them('sfx', nuoc(.5, 3), 7.02, .32, 0, .2); m.them('trong', N.chum(1.0), 7.0, .22); kk.append(7.0)
    for k, n in ((4, 60), (5, 63), (6, 62), (7, 60)): m.them('nhac', N.trung(n - 12), 7.0 + k * K, .30, -.2, .2)
    m.them('giong', N.la([(86, .10), (84, .10), (86, .10), (83, .16)], 1.62, 7), 7.42, .34, -.4, .2)                       # Hạt Muối cười khúc khích
    # 8–10: LẦN 2 – phóng nón
    tr(8, .9); bas(8, HA['B'], .95); dem(8, HA['B'], .8); gd(8, [q for q in B2 if q[0] < 8], ('trung', 'tranh'))
    for q in range(4): m.them('sfx', vu(.25, 500 + 60 * q, 1500 + 200 * q), 8.5 + q * .25, .30, (-.2, -.8, -.4, .2, .7)[q])
    m.them('sfx', N.tom(60), T_ := 9.5, .9, .4, .15); m.them('sfx', bup_(300), T_, .6, .4, .2); m.them('trong', clap, T_, .5, .3, .2)
    m.them('giong', N.la([(79, .10), (74, .14)], 1.3, 9), 9.56, .30, .4, .2)
    # 10–11,5: "Lần này chắc ăn nè!"
    for b in range(3): m.them('trong', snap, 10 + b * P, .55, .2, .25); m.them('trong', kick, 10 + b * P, .5); kk.append(10 + b * P)
    m.them('giong', N.cau('05_lan_nay_chac_an'), 10.2, .95, 0, .15); m.them('bass', N.bass(36, .3), 10, .45); m.them('bass', N.bass(43, .3), 11, .45); m.them('sfx', N.len_day(.5), 11.0, .22)
    # 11,5–14: LẦN 3 LĂN – trống dồn, giai điệu chạy thang lên
    for q in range(16): m.them('trong', N.tom(42 + (q % 4) * 2), 11.5 + q * K, .20 + .014 * q, .3 * (-1) ** q)
    for b in range(5): m.them('trong', kick, 11.5 + b * P, .75); kk.append(11.5 + b * P)
    for q in range(20): m.them('trong', N.snare(), 11.5 + q * K, .06 + .011 * q, 0, .1)
    for q, n in enumerate((60, 62, 64, 67, 69, 67, 69, 72, 74, 76, 74, 76, 79, 81, 84, 86)): m.them('nhac', N.trung(n), 11.5 + q * K, .30 + .008 * q, .25 * (-1) ** q, .2); m.them('nhac', N.tranh(n, .5), 11.5 + q * K, .20, .2, .2)
    for q in range(5): m.them('bass', N.bass((36, 36, 41, 41, 43)[q], .42), 11.5 + q * P, .5)
    m.them('sfx', boing(300, 900, .3), 11.95, .35, -.3, .1); m.them('sfx', boing(200, 760, .5), 13.42, .42, 0, .2); m.them('sfx', N.len_day(.55, 500, 5200), 13.42, .34)
    m.them('giong', N.la([(88, .25), (86, .25)], 1.6, 12), 13.45, .24, -.2, .3)
    # 14–16: ẦM!!! im… rồi MẶN QUÁ
    m.them('sfx', nho(.42), 14.0, 1.5); m.them('trong', N.chum(.7), 14.0, .40, 0, .15)
    for q in range(6): m.them('sfx', rac(20 + q), 14.1 + q * .14, .22 - .03 * q, .5 * (-1) ** q, .15)
    for q, n in enumerate((67, 72, 74)): m.them('nhac', N.tranh(n, .5), 14.45 + q * .14, .13, 0, .25)                        # chữ ký hụt
    m.them('sfx', bup_(260), 14.95, .5, 0, .1); h = N.cau('11_a_a_a'); m.them('giong', h, 15.02, 1.05, 0, .2); m.them('trong', N.snare(), 15.0, .5, 0, .2); m.them('nhac', N.hop_am((60, 66, 69, 75), .9, 4200, 2), 15.0, .28, 0, .3)
    # 16–18: teo theo từng phách, giai điệu tuột xuống
    for i, (t, n) in enumerate(((16.0, 84), (16.5, 79), (17.0, 76), (17.5, 72))):
        m.them('trong', kick, t, .85); kk.append(t); m.them('sfx', boing(700 - 110 * i, 260 - 30 * i, .3), t, .34, .3, .15); m.them('sfx', nuoc(.46, 30 + i, 1 + .16 * i), t, .24, 0, .15)
        for q in range(4): m.them('nhac', N.trung(n - (0, 3, 5, 8)[q]), t + q * K, .32, -.2 + .1 * q, .3)
        m.them('sfx', N.tom(52 + 2 * i), t + .25, .4, -.45, .1); m.them('bass', N.bass((36, 33, 41, 43)[i], .4), t, .5); m.them('trong', clap, t + .25, .22, 0, .15)
        for q in range(4): m.them('trong', shk, t + q * K, .07, -.3)
    # 18–20: BỤP – hiện lại hạt gạo; chữ ký trong trẻo
    m.them('sfx', bup_(640), 18.0, .8, .1, .3); m.them('trong', N.chum(1.2), 18.0, .2, 0, .4); m.them('giong', N.cau('01_ua'), 18.42, .85, 0, .2)
    for q, n in enumerate((79, 84, 86, 91)): m.them('nhac', N.tranh(n, .8), 18.0 + q * .06, .22, -.3 + .2 * q, .5)
    gd(19, [(0, 67, 2), (1, 72, 2), (2, 74, 2), (3, 79, 3), (5, 76, 2), (6, 79, 2)], ('trung', 'tranh', 'sao'), .9)
    for b in range(2): m.them('trong', kick, 19 + b * P, .7); kk.append(19 + b * P); m.them('trong', clap, 19.25 + b * P, .3, 0, .2)
    m.them('giong', N.la([(79, .2), (84, .3)], 1.42, 3), 19.05, .30, 0, .3); m.them('giong', N.la([(84, .2), (88, .28)], 1.42, 4), 19.52, .26, 0, .3)
    # 20–22: "Còn CƠM của tớ đâu rồi?!" – dế, đàn bầu, rồi trống lôi vô điệu nhảy
    m.them('trong', N.chum(.3), 20.0, .12); m.them('sfx', N.de(1.6), 20.0, .06, .5, .2); m.them('nhac', N.bau_buon(((79, .35), (76, .3), (74, .3), (67, .55))), 20.1, .18, 0, .5); m.them('sfx', N.chuong_trau(1.5), 20.4, .25, -.3, .3); m.them('sfx', N.chuong_trau(1.3), 20.9, .22, -.3, .3)
    for q, n in enumerate((55, 55, 50, 47)): m.them('trong', N.tom(n), 21.5 + q * K, .55 + .08 * q, -.3 + .2 * q, .15)
    m.them('giong', hey, 21.75, .40, 0, .3)
    # 22–26: RẮC RẮC LẮC MẶN
    for i, (g_, h) in enumerate(((A, 'A'), (B2, 'B'))):
        t = 22 + 2 * i; tr(t, 1.05, False, (0, 1, 2)); bas(t, HA[h], 1.05, 'day'); dem(t, HA[h], 1.0, 'dai'); dem(t, HA[h], .55); gd(t, g_, ('trung', 'tranh', 'sao', 'la'))
        for b in (0, 1): m.them('sfx', rac(40 + b + 2 * i), t + b * P, .95, (-.4, .4)[b], .2); m.them('sfx', rac(50 + b), t + b * P + .125, .6, (-.4, .4)[b], .2); m.them('trong', clap, t + b * P, .5, 0, .2)
        for q in range(4): m.them('trong', shk, t + 2 * P + q * K, .42, .2 * (-1) ** q)
        m.them('trong', clap, t + 2 * P, .6, 0, .22); m.them('sfx', nho(.5), t + 3 * P, .8); m.them('giong', hey, t + 3 * P, .55, 0, .4); m.them('trong', N.chum(1.4), t, .26, 0, .2); m.them('trong', N.snare(), t + 3 * P, .4, 0, .2)
        for k in (0, 3, 6, 8, 11): m.them('trong', N.chuong_trau(1.12), t + k * K, .18, .3, .15)
    m.them('giong', N.reo(1.3, 9), 21.95, .24, 0, .3)
    # 26–28: Ợ… no nước
    t_ = N.T_(.5); o_ = np.sin(2 * np.pi * np.cumsum(210 - 70 * t_ + 16 * np.sin(2 * np.pi * 24 * t_)) / SR); o_ = N.dinh(N.loc(np.tanh(3 * o_) * (.6 + .4 * np.sin(2 * np.pi * 31 * t_)), 200, 1500)) * np.sin(np.pi * t_ / .5) ** .5
    m.them('trong', kick, 26, .9); kk.append(26.0); m.them('trong', N.chum(1.2), 26, .24, 0, .3); m.them('sfx', o_, 26.05, .42, -.1, .25)
    for b in range(4):
        if b: m.them('trong', kick, 26 + b * P, .55); kk.append(26 + b * P)
        m.them('trong', snap, 26.25 + b * P, .4, .2, .2); m.them('sfx', bup_(360 + 60 * b), 26.5 + b * P * .9, .20, -.3, .3)
    for k, n in ((4, 67), (6, 72), (8, 74), (11, 79), (14, 76)): m.them('nhac', N.trung(n), 26 + k * K, .30, -.1, .3)
    m.them('bass', N.bass(36, .4), 26, .5); m.them('bass', N.bass(43, .4), 27, .5)
    # 28–30: nhún tiếp; nước óc ách dồn lên
    tr(28, .95); bas(28, HA['A']); dem(28, HA['A'], .9); gd(28, A, ('trung', 'tranh', 'sao'))
    for q in range(12): m.them('sfx', bup_(240 + 42 * q), 29.0 + q * K, .10 + .025 * q, -.3, .15)
    for q in range(4): m.them('trong', N.snare(), 30.0 + q * K, .22 + .07 * q, 0, .1)
    m.them('sfx', N.len_day(.5, 400, 3600), 30.0, .3); m.them('trong', kick, 30.0, .8)
    # 30,5–32: PHỤT – NỞ RA
    m.them('sfx', nuoc(1.45, 60, .9), 30.5, .42, -.1, .2); m.them('trong', N.snare(), 30.5, .5, 0, .2); m.them('sfx', boing(260, 980, .5), 30.55, .45, 0, .2)
    m.them('sfx', bum, 31.0, 1.0); m.them('trong', N.chum(1.0), 31.0, .4, 0, .3); m.them('giong', N.cau('03_troi_dat_oi'), 31.05, .85, 0, .2); m.them('nhac', N.hop_am((48, 55, 64, 72, 79), .9, 5200, 2), 31.0, .36, 0, .4); m.them('giong', hey, 31.0, .3, .3, .3)
    for q, n in enumerate((79, 84, 88)): m.them('nhac', N.trung(n), 31.5 + q * K, .28, .2, .3)
    return m, kk


if __name__ == '__main__':
    m, kk = lam(); o = m.tron(kk, MUC); n2 = int(2 * SR)
    a = o[:, int(22 * SR):int(23.3 * SR)].copy(); a[:, -400:] *= np.linspace(1, 0, 400); mo = np.zeros((2, n2)); mo[:, :a.shape[1]] = a * .75                # móc câu mượn điệp khúc
    for i in range(3): x = nuoc(.42, 70 + i) * .30; j = int(i * .43 * SR); mo[:, j:j + len(x)] += x[:n2 - j]
    h = N.cau('11_a_a_a')[int(.1 * SR):] * .62; mo[:, :len(h)] += h * (np.linspace(1, 0, len(h)) ** .3)
    r = N.tua(o[:, int(11.5 * SR):int(14.2 * SR)], .62); j = int(1.32 * SR); mo[:, j:j + r.shape[1]] = (r * .7)[:, :n2 - j]; o[:, :n2] = mo
    e = int(.05 * SR); o[:, -e:] *= np.linspace(1, 0, e)
    N.ghi(N.hoan_thien(N.sang_tran(o)), sys.argv[1]); print('ok', sys.argv[1], round(float(np.sqrt((o ** 2).mean())), 4))
