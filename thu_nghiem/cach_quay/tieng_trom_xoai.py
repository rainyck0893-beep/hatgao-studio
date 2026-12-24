"""Tiếng chung cho hai bản clip 'Trộm xoài': bài 3 Tập 12 (120 BPM) + tiếng động tự tổng hợp, không có giọng thật.   python3 tieng_trom_xoai.py ra.wav   (PYTHONPATH có engine/)"""
import sys, numpy as np, nhac_nhay as N, am_thanh2 as A2, nhac_tap12 as T12
DAI = 14.0; A2.RL = np.random.default_rng(2412); m, _ = T12.bai3(('A', 'B')); n = int(DAI * N.SR); m.n = n; m.k = {q: v[:, :n].copy() for q, v in m.k.items()}; m.gui = m.gui[:, :n].copy()
t = np.arange(n) / N.SR; g = np.interp(t, [0, 2.45, 2.5, 4.45, 4.5, 6.2, 6.24, 9.0, 9.02, 9.88, 9.92, 10.5, 10.55, 11.45, 11.5, 12.0, 12.05, 13.6, 14], [1, 1, .55, .55, 1, 1, 0, 0, .9, .9, 0, 0, 1, 1, 0, 0, .8, .8, 0])
for q in ('trong', 'bass', 'nhac'): m.k[q] *= g
m.gui *= g; k = lambda am, giay, muc=1.0, pan=0.0: m.them('sfx', am, giay, muc, pan)
k(A2.l_vut(), .74, .4); k(A2.l_vut(), 1.36, .7)
for i in range(4): k(A2.l_poc(), 2.5 + .5 * i + .22, .35 + .05 * i, -.4 + .25 * i)
k(A2.ting(), 4.55, .4); k(A2.l_vut(.2), 5.48, .4); k(A2.l_keng(1.2), 5.76, .55); k(A2.l_rop(5), 6.25, 1.0); k(A2.hoang(), 6.42, .5)
for i in range(3): k(A2.l_bich(), 7.0 + .5 * i, .8, (-.5, .5, 0)[i])
for i in range(3): k(A2.go(), 8.25 + .25 * i, .3)
k(A2.l_boing(), 9.22, .7); k(A2.l_vut(), 9.88, .6); k(A2.l_am(), 10.0, 1.0); k(A2.l_vut(.5), 10.28, .5); k(A2.oa(), 10.8, .45); k(A2.e(), 11.55, .6); k(A2.l_vut(), 11.86, .7)
for i in range(4): k(A2.l_rop(4), 12.25 + .25 * i, .5, .2)
k(A2.hihi(), 13.28, .5); k(A2.l_poc(), 13.8, .7)
N.ghi(N.phoi_cuoi(m, **({'nin': (10.0,)} | T12.PHOI[3])), sys.argv[1])
