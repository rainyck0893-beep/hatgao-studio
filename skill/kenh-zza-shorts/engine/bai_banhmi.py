"""Nhạc + tiếng động + giọng Tập 12, một bản phối (bài 3 'Xe Đẩy Leng Keng' xếp lại 32 giây). File ra có giọng thật của anh Minh: KHÔNG đưa lên kho.
   python3 bai_banhmi.py ra.wav"""
import sys, numpy as np
import nhac_nhay as N, nhac_nen_tap12 as E12, am_thanh2 as A2, giong_cua_mieng as GC
from nhac_nhay import SR
from bai_muoi import boing, vu, bup_, rac
from bai_hocboi import cang, ngay, ting, phu
import nhac_tap12 as T12
if __name__ == '__main__':
    print('Giọng:', 'thật (em bé mức 1)' if GC.co_giong() else 'tổng hợp'); m = E12.ban(); A2.RL = np.random.default_rng(1224)
    s = lambda x, t, a, pan=0., v=.1: m.them('sfx', x, t, a, pan, v); g = lambda x, t, a, pan=0., v=.08: m.them('giong', x, t, a, pan, v); L = A2.am
    def cao(x, k): return np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)
    def reo(d=.9):          # bụng réo ùng ục
        t = N.T_(d); f = 150 + 70 * np.sin(2 * np.pi * 3.1 * t) + 40 * np.sin(2 * np.pi * 7.3 * t); return N.dinh(N.loc(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 180, 1500) * np.sin(np.pi * t / d) ** .6 * (1 + .6 * np.sin(2 * np.pi * 13 * t)))
    def xeo(d=.8):
        t = N.T_(d); return N.dinh(N.loc(np.random.default_rng(5).normal(0, 1, len(t)), 2500, 9000) * np.exp(-t * 2.6) * np.minimum(1, t / .05))
    def lua(d):
        t = N.T_(d); r = np.random.default_rng(6); x = .15 * N.loc(r.normal(0, 1, len(t)), 200, 900)
        for _ in range(int(d * 16)): i = int(r.uniform(0, max(.05, d - .05)) * SR); q = N.T_(.02); x[i:i + len(q)] += r.uniform(.3, 1) * N.loc(r.normal(0, 1, len(q)), 1500, 7000)[:len(x) - i] * np.exp(-q * 260)[:len(x) - i]
        return N.dinh(x)
    # móc
    g(GC.doc('a_a_a'), .0, .72); s(cang(0, .6), .05, .30); s(cang(1, .5), .45, .30); s(L('l_bich'), .75, 1.0); s(L('l_bot'), .76, .9); s(L('l_boing'), .77, .5)
    s(N.tua(m.k['nhac'][:, :int(1.25 * SR)] + m.k['trong'][:, :int(1.25 * SR)] * .6, .66), 1.27, .8); s(A2.l_vut(.6), 1.3, .5); s(L('l_poc'), 1.88, .5)
    # đói
    g(GC.doc('hum'), 2.06, .8); s(reo(.85), 2.02, .55); s(ting(91), 2.32, .30)
    s(ngay(.8), 3.1, .32, -.2); s(lua(1.0), 3.0, .25); s(L('l_leng'), 4.0, .42); s(ting(86), 4.02, .40); s(A2.l_vut(.3), 4.7, .35, .3); g(cao(A2.hihi(), 1.12), 4.95, .32, .3)
    # dốc hũ, đè
    g(GC.doc('de_tui'), 5.27, .85); [s(rac(.12, i) if False else L('l_bot'), 5.28 + .12 * i, .16) for i in range(5)]
    s(L('l_phut'), 6.0, .40); s(L('l_boing'), 6.03, .28); s(A2.l_vut(.25), 6.28, .4); s(L('l_bep'), 6.53, 1.15); s(L('l_bich'), 6.55, .9); [s(cang(i, .3), 6.8 + .22 * i, .20 + .05 * i) for i in range(3)]
    s(L('l_boing'), 7.5, .95); s(L('l_poc'), 7.51, .6); s(A2.l_vut(.5), 7.56, .4, .3); s(ting(91), 7.98, .30); g(GC.doc('ua'), 7.86, .95)
    # nhét lu
    s(L('l_bep'), 8.52, .45); s(L('l_bep'), 8.72, .40); s(L('l_bich'), 9.0, .75); [s(A2.go(), 9.12 + .065 * i, .16 + .03 * i, .2 * (-1) ** i) for i in range(6)]
    s(L('l_am'), 9.5, .55); s(cao(A2.l_boing(), .8), 9.52, .9); s(vu(.6, 500, 2600), 9.55, .35, .3); g(cao(A2.hoang(), 1.18), 9.56, .45, .3); s(ngay(.6), 10.0, .30, -.2)
    s(L('l_bich'), 10.6, .95); s(L('l_bot'), 10.62, .45); s(L('l_poc'), 10.98, .4); g(GC.doc('lan_nay_chac_an'), 10.98, .98); s(ting(86), 11.6, .18, .3)
    # kẹt cửa
    [s(cang(i % 3, .3), 12.02 + .24 * i, .26 + .03 * i) for i in range(4)]; g(cao(A2.hayza(), 1.1), 12.15, .38, -.2); s(L('l_poc'), 12.98, 1.0); s(L('l_bep'), 12.99, .45); s(L('l_sap'), 13.24, .75)
    # im
    [s(phu(.09, 1.5), 13.55 + .16 * i, .22) for i in range(3)]; [s(cang(i, .34), 13.72 + .26 * i, .16 + .06 * i) for i in range(3)]; s(ngay(.6), 13.95, .30, .2)
    s(L('l_phut'), 14.5, .75); s(L('l_boing'), 14.5, .85); s(L('l_bot'), 14.52, .8); s(L('l_bep'), 14.7, .5); g(cao(A2.hoang(), 1.15), 14.74, .40)
    s(xeo(.8), 15.45, .30); s(lua(.75), 15.5, .35); [s(A2.l_rop(5), 15.62 + .17 * i, .25, .3 * (-1) ** i) for i in range(4)]
    s(N.dinh(vu(.3, 1800, 900)), 16.3, .10); s(L('l_poc'), 16.59, .30)
    # vách đổ, lộ bánh
    s(L('l_am'), 17.0, 1.25); s(A2.l_rop(26), 17.02, .8); s(L('l_bich'), 17.25, .9, .4); s(A2.l_rop(12), 17.27, .4, .4); s(L('l_am'), 17.5, .7); s(L('l_bot'), 17.52, .6); s(A2.l_vut(.5), 17.03, .35, .4)
    s(L('l_leng'), 17.95, .6); s(ting(91), 17.98, .35); s(L('l_bich'), 18.17, .45, -.2); [s(bup_(420 + 60 * (i % 2)), 18.12 + .11 * i, .14, .4) for i in range(5)]
    g(cao(A2.oa(), 1.1), 18.35, .30, .4); g(cao(A2.oa(), 1.15), 19.28, .55); s(L('l_poc'), 19.28, .3); s(L('l_leng'), 19.45, .30)
    # ăn theo phách
    for i in range(5): s(A2.l_rop(12), 20.0 + .5 * i, .55, -.2); s(A2.l_rop(7), 20.25 + .5 * i, .24, .4)
    g(cao(A2.hihi(), 1.1), 21.1, .26)
    s(L('l_rop'), 22.49, .6, .3); [s(A2.l_rop(6), 22.95 + .25 * i, .38) for i in range(3)]; g(cao(A2.e(), 1.0), 22.32, .30); s(ngay(.6), 23.68, .32)
    for i, t in enumerate((24.0, 24.5, 25.0)): s(A2.l_rop(26), t, .8 + .1 * i, (.3, 0, -.3)[i]); s(L('l_bich'), t, .35 + .1 * i)
    s(vu(.2, 1500, 500), 25.05, .2); s(L('l_bich'), 25.25, .9); s(ngay(.45), 25.45, .28)
    # ngủ đâu
    [s(N.de(.55, 5 + i) if False else N.dinh(N.de(1.0, 5 + i)), 25.85 + 1.0 * i, .13, .3 * (-1) ** i) for i in range(2)]; g(GC.doc('troi_dat_oi'), 26.72, .75); s(ting(96), 27.28, .35, .2); g(GC.doc('hihi') if False else cao(A2.hihi(), 1.12), 27.42, .30); s(A2.l_vut(.22), 27.62, .3)
    # hạt men cuối
    [s(A2.go(), 28.03 + .125 * i, .30, .2 * (-1) ** i) for i in range(4)]; s(ting(98), 28.5, .45); s(N.dinh(vu(.38, 2600, 900)), 28.52, .14); s(ting(103), 28.86, .25)
    s(L('l_phut'), 29.0, 1.0); s(cao(A2.l_boing(), .85), 29.01, 1.1); s(L('l_bot'), 29.02, .6); [s(L('l_sap') if i == 1 else L('l_bich'), 29.25 + .25 * i, .6 + .08 * i, (-.3, .3, 0)[i]) for i in range(3)]; g(cao(A2.hoang(), 1.18), 29.32, .35, -.3)
    [s(bup_(500 + 70 * (i % 2)), 30.0 + .08 * i, .20, -.3) for i in range(4)]; [s(bup_(640), 30.1 + .09 * i, .10, .5) for i in range(8)]; g(GC.doc('a_a_a'), 30.12, .85); s(L('l_bich'), 30.32, .5); s(L('l_bot'), 31.0, .75); s(cang(1, .5), 31.1, .28); s(cang(2, .4), 31.55, .26)
    N.ghi(E12.phoi(m, nin=(9.5, 14.5, 17.0, 29.0)), sys.argv[1]); print('ok', sys.argv[1])
