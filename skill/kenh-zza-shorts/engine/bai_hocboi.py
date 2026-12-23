"""Nhạc Tập 11: bài 'Trống Thép Lắc Lư' (Minh chọn 23/12) sắp lại + tiếng động + giọng cửa miệng. Chạy: python3 bai_hocboi.py ra.wav
Bố cục (giây): A 0–8,53 · B 8,53–17,07 · 1 ô nhịp trống cho cú ẦM và lời kêu cứu · A2 19,2–27,73 · K 27,73–32,13. Giai điệu, nhạc cụ giữ nguyên bản đã duyệt.
File ra có giọng thật của Minh: KHÔNG commit file wav."""
import sys, numpy as np
import nhac_nhay as N, nhac_tap11 as M11
from nhac_nhay import SR
from bai_muoi import nuoc, boing, vu, bup_, rac
P = 16 / 30; DUR = 60.25 * P; g = lambda b: b * P


def tom_(d=.75, seed=1, nang=1.0):
    """Rơi tõm: cú trầm + bọt nước rào."""
    t = N.T_(d); r = np.random.default_rng(seed); s = np.sin(2 * np.pi * np.cumsum(70 + 130 * np.exp(-t * 16)) / SR) * np.exp(-t * 9) * nang; n = N.loc(r.normal(0, 1, len(t)), 500, 6500) * np.exp(-t * 5.5) * np.minimum(1, t / .006)
    x = N.dinh(s) * .8 + N.dinh(n) * .75
    for _ in range(14): i = int(r.uniform(.12, d - .08) * SR); q = N.T_(.06); f = r.uniform(500, 1500); x[i:i + len(q)] += .22 * np.sin(2 * np.pi * f * (1 + 5 * q) * q) * np.exp(-q * 60)
    return N.ra(N.dinh(x), .05)
def coi(d=.42, f=2350):
    """Còi bi: hai âm sát nhau, rung bi 32 Hz."""
    t = N.T_(d); v = np.sin(2 * np.pi * 32 * t); s = (np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * v)) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 1.12 * (1 + .02 * v)) / SR)) * (.72 + .28 * v); s += .16 * N.loc(np.random.default_rng(2).normal(0, 1, len(t)), 2000, 8000)
    return N.dinh(s) * np.minimum(1, t / .012) * np.minimum(1, (d - t) / .05)
def phu(d=.42, k=1.0):
    t = N.T_(d); return N.dinh(N.loc(np.random.default_rng(int(k * 9)).normal(0, 1, len(t)), 350 * k, 2100 * k) * np.sin(np.pi * np.minimum(1, t / d)) ** .7 * (1 + .3 * np.sin(2 * np.pi * 21 * t)))
def cang(k=0, d=.3):
    """Cao su căng kèn kẹt."""
    t = N.T_(d); f = (260 + 70 * k) * (1 + .5 * t / d); return N.dinh(N.loc(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 37 * t))) / SR)), 300, 2600) * np.sin(np.pi * t / d))
def xi(d=2.1):
    """Phao xì hơi bay loạn: hơi rít + còi môi trượt lên xuống."""
    t = N.T_(d); q = t / d; f = 420 + 260 * np.sin(2 * np.pi * 1.35 * t) + 130 * np.sin(2 * np.pi * 3.1 * t) + 180 * (1 - q); w = 1 + .06 * np.sin(2 * np.pi * 43 * t)
    b = N.loc(np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f * w) / SR)), 300, 3200); h = N.loc(np.random.default_rng(8).normal(0, 1, len(t)), 1800, 8000); return (N.dinh(b) * .62 + N.dinh(h) * .42) * (1 - .55 * q) * np.minimum(1, t / .015) * np.minimum(1, (d - t) / .12)
def song_(d, dinh=.8):
    """Sóng lớn dâng: ầm ì trầm to dần."""
    t = N.T_(d); q = t / d; r = np.random.default_rng(11).normal(0, 1, len(t)); return N.dinh(N.loc(r, 45, 420) * q ** 1.8 + .30 * N.loc(r, 700, 4200) * q ** 2.6)
def ngay(d=.9):
    t = N.T_(d); return N.dinh(N.loc(np.sin(2 * np.pi * 95 * t) * (np.sin(2 * np.pi * 24 * t) > 0) + .4 * np.random.default_rng(3).normal(0, 1, len(t)), 120, 900) * np.sin(np.pi * t / d) ** 2)
def ting(n=88):
    return M11.chuong(n, .9)


def nen():
    """Bản nhạc đã duyệt, chèn 4 phách trống sau đoạn B."""
    m, _ = M11.bai3(('A', 'B', 'A2', 'K')); cat = int(g(32) * SR); dem = int(g(4) * SR); ra = N.Ban(DUR + .02)
    duoi = np.linspace(1, 0, int(.10 * SR))
    for q in list(m.k) + ['gui']:
        a = m.gui if q == 'gui' else m.k[q]; o = ra.gui if q == 'gui' else ra.k[q]; dau = a[:, :cat].copy(); dau[:, -len(duoi):] *= duoi; o[:, :cat] += dau; s = a[:, cat:]; k = min(s.shape[1], o.shape[1] - cat - dem); o[:, cat + dem:cat + dem + k] += s[:, :k]
    return ra


def lam():
    m = nen(); s = lambda x, b, a, pan=0., v=.15: m.them('sfx', x, g(b), a, pan, v); G = lambda x, b, a, pan=0., v=.15: m.them('giong', x, g(b), a, pan, v)
    la = lambda nots, fm, seed=0: N.la(nots, fm, seed)
    # mở truyện (phách 4–10)
    G(la([(79, .16), (81, .14), (84, .16), (83, .14), (86, .26)], 1.42, 3), 4.25, .36, -.2)                                   # Gạo ê a "Tui muốn học bơi"
    G(la([(74, .12), (76, .12), (74, .16), (81, .14), (79, .12), (83, .22)], 1.62, 5), 7.2, .34, .25)                       # Muối ê a "Dễ ợt!"
    s(coi(.46), 9.6, .26, .25, .25); s(M11.song(4.2, 4), 4, .05)
    # LẦN 1
    G(N.cau('04_de_tui'), 10.02, .92, -.1); [s(M11.go(620 + 60 * (i % 2)), 10.1 + .25 * i, .16, -.2) for i in range(4)]; s(boing(220, 760, .3), 11.08, .34); s(vu(.5, 600, 2200), 11.2, .20)
    s(tom_(.85, 1), 12, .85, .2, .2); [s(bup_(300 + 50 * (i % 3)), 12.7 + .30 * i, .22 - .012 * i, .2) for i in range(9)]; s(N.dinh(boing(420, 160, .4)), 13.1, .24, .1)
    G(N.cau('12_hum'), 14.55, .70, .15)
    # LẦN 2
    for i, b in enumerate((17, 18, 19)): s(phu(.40, 1 + .12 * i), b, .40, .2); s(cang(i), b + .25, .20 + .03 * i, -.1)
    [s(cang(4 + .3 * i, .12), 19.5 + .16 * i, .15) for i in range(3)]
    s(N.kick(), 20, .6); s(xi(2.12), 20, .46, 0, .15); G(N.cau('11_a_a_a'), 20.25, .92, .1, .25); s(vu(.5, 900, 300), 22.05, .22, .3)
    s(tom_(.75, 5), 23, .85, .25, .2); s(bup_(260), 24, .8, -.4, .2); s(boing(320, 180, .3), 24.02, .42, -.35)
    G(la([(76, .12), (79, .14), (76, .10), (81, .28)], 1.15, 6), 24.9, .30, -.3); G(N.cau('09_hihi', 1.0) if False else la([(74, .10), (76, .10), (79, .22)], 1.15, 8), 26.1, .26, -.3)
    # LẦN 3 + sóng
    G(N.cau('05_lan_nay_chac_an'), 27.15, 1.0, -.1); s(song_(g(5) * .995), 27, .62, .3); G(N.cau('01_ua'), 30.5, .9, -.1, .2)
    [m.them('trong', N.tom(40 + 2 * i), g(30 + .25 * i), .16 + .035 * i, .3 * (-1) ** i, .1) for i in range(8)]
    # ẦM + kêu cứu (ô nhịp trống)
    s(N.bum(), 32, 1.35); s(tom_(1.3, 9, 1.4), 32, 1.0, 0, .35); m.them('trong', N.chum(1.1), g(32), .30, 0, .3)
    s(ngay(.8), 32.9, .10, .5); s(ngay(.8), 34.6, .10, .5)
    G(la([(88, .16), (91, .20), (88, .12), (86, .12), (84, .16), (86, .12), (83, .12), (81, .14), (79, .26)], 1.66, 12), 33.05, .46, -.15, .2)      # Muối la
    for i, b in enumerate((33, 34, 35)): s(rac(70 + i), b, .42, -.2); m.them('nhac', M11.chuong(93 - 5 * i, .5), g(b), .10, -.2, .4); [s(nuoc(.2, 20 + 3 * i + q, 1.1), b + .3 * q, .12, .3 * (-1) ** q) for q in range(3)]
    [m.them('trong', M11.go(760 if i % 2 else 980), g(33 + .5 * i), .10 + .012 * i, -.2, .2) for i in range(5)]
    s(ting(86), 34.75, .30, -.3, .5); s(ting(93), 34.9, .24, -.3, .5)
    for q, n in enumerate((69, 71, 73, 74, 76, 78, 79, 81)): m.them('nhac', M11.thep(n, .4), g(35 + q * .125), .14 + .02 * q, -.2 + .05 * q, .3)      # chạy thang vào câu nhạc chính
    # THUYỀN THÚNG
    s(tom_(.8, 14), 36, .75, 0, .25); s(boing(200, 900, .45), 36, .36); m.them('trong', N.chum(1.2), g(36), .20, 0, .3); G(la([(83, .14), (86, .30)], 1.42, 9), 36.6, .32, -.2, .3); G(N.reo(1.1, 9), 37.2, .15, 0, .3)
    for v in (0, 4):                                                                                                        # CHÈO CHÈO LẮC LƯ x2
        for i in (0, 1): s(nuoc(.40, 40 + v + i, .8), 40 + v + i + .30, .34, (.25, -.35)[i]); s(M11.go(420), 40 + v + i, .20, (.25, -.35)[i]); m.them('trong', M11.vo(i + v), g(40.5 + v + i), .22, .2, .2)
        G(la([(78, .24), (81, .24)], 1.42, 21 + v), 42 + v, .26, -.25, .3); G(la([(81, .20), (86, .36)], 1.42, 23 + v), 43 + v, .28, -.25, .3); G(la([(81, .20), (86, .36)], 1.66, 25 + v), 43 + v, .16, .3, .3); s(cang(1, .3), 42 + v, .10); s(cang(0, .3), 43 + v, .10)
        m.them('giong', N.hey(2, v), g(43 + v), .22, 0, .3)
    for i in range(4): s(nuoc(.36, 60 + i, .8), 48.3 + i, .26, .3 * (-1) ** i)
    G(la([(78, .13), (81, .13), (78, .13), (74, .13), (76, .13), (79, .13), (86, .30)], 1.42, 31), 48.3, .30, -.2, .2)
    # nắng làm Muối lớn lại
    for i, b in enumerate((53, 54, 55, 56)): s(bup_(320 + 90 * i), b, .46, .25, .2); m.them('nhac', M11.chuong(86 + 2 * i, .6), g(b), .12, .3, .4); s(cang(i, .3), b + .35, .12 + .03 * i, .1)
    G(N.cau('01_ua'), 55.45, .8, -.1, .15); s(N.len_day(.7, 260, 2200), 56.15, .20)
    s(N.bum()[:int(.5 * SR)] * np.linspace(1, 0, int(.5 * SR)), 57.5, .75); s(tom_(.95, 21, 1.2), 57.5, .95, 0, .25); G(N.cau('03_troi_dat_oi'), 58.2, .92, -.1, .15)
    [s(nuoc(.2, 80 + q, 1.1), 58.3 + .36 * q, .16, .3 * (-1) ** q) for q in range(5)]
    return m


if __name__ == '__main__':
    muc = dict(trong=1, bass=1.0, nhac=1.0, giong=.62, sfx=.60); m = lam()
    # nhạc né giọng và tiếng lớn
    e = np.abs(m.k['giong']).max(0); k = int(.05 * SR); e = np.convolve(e, np.ones(k) / k, 'same'); ne = 1 - .38 * np.clip(e / .12, 0, 1); w = np.hanning(int(.12 * SR)); ne = np.convolve(np.pad(ne, len(w), 'edge'), w / w.sum(), 'same')[len(w):-len(w)][:m.n]
    for q in ('nhac', 'bass', 'trong'): m.k[q] *= ne
    o = M11.hoan(m, muc); n2 = int(g(4) * SR); mo = np.zeros((2, n2))
    # móc câu: câu nhạc chính + kêu cứu, rồi tua lại
    m0 = N.Ban(g(4) + .1); mn = nen(); L = int(g(3) * SR)
    for q in ('trong', 'bass', 'nhac'): m0.k[q][:, :L] = mn.k[q][:, int(g(36) * SR):int(g(36) * SR) + L] * .9
    m0.them('giong', la0 := N.la([(88, .14), (91, .26), (88, .14), (91, .34)], 1.66, 12), .02, .52, 0, .2); m0.them('giong', N.cau('11_a_a_a'), .72, .55, -.2, .2)
    for i in range(5): m0.them('sfx', nuoc(.22, 90 + i, 1.1), i * .3, .24, .3 * (-1) ** i)
    h = N.sang_tran(m0.tron((), muc), 4.0, 4500, 1.5); h = np.stack([N.loc(c, 38) for c in h]); h = h / np.percentile(np.abs(h), 99.9) * .72; h[:, L - 600:L] *= np.linspace(1, 0, 600); mo[:, :L] = h[:, :L]
    r = N.tua(o[:, int(g(12) * SR):int(g(18) * SR)], P); mo[:, L:L + r.shape[1]] = (r * .75)[:, :n2 - L]; o[:, :n2] = mo; o = np.clip(o, -.97, .97); e = int(.04 * SR); o = o[:, :int(DUR * SR)]; o[:, -e:] *= np.linspace(1, 0, e)
    N.ghi(o, sys.argv[1]); print('ok', round(o.shape[1] / SR, 2)); [print(q, round(float(np.sqrt((m.k[q] ** 2).mean())) * muc[q], 4)) for q in m.k]
