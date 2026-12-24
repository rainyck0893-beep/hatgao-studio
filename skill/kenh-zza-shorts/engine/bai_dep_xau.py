"""Nhạc Tập 13 v3 "ĐẸP hỏi, XẤU đáp": Đô trưởng, 120 BPM, 32 giây. Soạn mới 24/12/2026, tự tổng hợp hết, không giọng hát lặp làm nền.
Câu hỏi (mộc cầm + sáo): mi sol LA mi mib rê đô, lên rồi xuống, nốt mib là nốt lạ. Câu đáp (kèn trầm luyến): ba nốt lừ đừ đi xuống. Nghe là biết ĐẸP hay XẤU.
Bố cục: A 0–6,5 | dừng khựng 7,75 | B mỏng 8–16 | A2 đầy 17–24 | im 24,5–26,25 | K 27–32, nốt cuối dẫn về đầu phim.
    python3 bai_dep_xau.py nhac.wav"""
import sys
import numpy as np
import nhac_nhay as N, am_thanh2 as A2
from bai_muoi import boing
from bai_hocboi import tom_
SR, P = N.SR, .5
def cao(x, k):                                                      # kéo cao độ lên k lần (ngắn lại k lần)
    n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), x)
def cuc(f=430, d=.10): return A2._giong(lambda t: f * (1.25 - .55 * t / d), d, 'o', run=.02, mo=.006)      # gà "cục"
Q = [(0, 76, .5), (.5, 79, .5), (1, 81, 1), (2, 76, .5), (2.5, 75, .5), (3, 74, 1)]                    # câu hỏi (phách, nốt, dài)
D1, D2 = [(4, 72, .5), (4.5, 76, .5), (5, 79, 1)], [(4, 74, .5), (4.5, 76, .5), (5, 72, 1.4)]        # hai cách kết câu
HOA = {'C': ((60, 64, 67, 72), 48), 'Am': ((60, 64, 69, 72), 45), 'D7': ((60, 62, 66, 72), 50), 'G7': ((59, 62, 65, 71), 43), 'F': ((57, 60, 65, 72), 41)}
def lam():
    N.lam_moi(2424); A2.RL = np.random.default_rng(2424); m = N.Ban(32.0); L = lambda q, *a: getattr(A2, 'l_' + q)(*a); H = N.lech
    s = lambda x, t, a, p=0., v=.12: m.them('sfx', x, t, a, p, v)
    def hoi(t, nots, a=.62, nang=.72, be=True, sao=False, dui=.35, k=P):
        for b, n, d in nots:
            m.them('giai', N.moc2(n, .9, nang, dui), t + b * k + H(.003), a, -.08, .22)
            if be: m.them('nhac', N.moc2(n - 12, .9, nang * .8, .2), t + b * k + H(.004), a * .42, .22, .2)
        if sao:
            c, q = [], nots[0][0]
            for b, n, d in nots:
                if b > q: c.append((c[-1][0] if c else n, (b - q) * k))
                c.append((n, d * k)); q = b + d
            m.them('nhac', N.sao(c), t + nots[0][0] * k, a * .24, .12, .35)
    def dap_(t, nots, a=.50, nang=.55): m.them('giai', N.dong(nots, 'tram_bong', nang, so=1), t, a, .15, .18)          # câu đáp "XẤU": kèn trầm luyến
    def dem(t, hoa, kieu='du', a=.40):                                 # quạt dây ni lông: bùm · chắc, bùm · chắc
        for i, h in enumerate(hoa):                                    # mỗi hợp âm 2 phách
            nt, r = HOA[h]; x = t + i * 2 * P; m.them('nhac', N.xep([nt[0], nt[2]], 1.02, .32, 7, that=True), x, .17 if kieu == 'du' else .10, .2, .3)      # hơi đàn xếp rất nhỏ cho ấm
            for b, xg, v in (((.5, 1, .8), (1, 0, .4), (1.5, 1, .9)) if kieu == 'du' else ((.5, 1, .6), (1.5, 1, .6))): m.them('nhac', N.quat2(nt, bool(xg), .34 if kieu == 'du' else .16, .55 * v + .2, .010, 'guitar', 3.2), x + b * P + H(), a * v, -.28, .15)
            for b, n, v in (((0, r, 1), (1, r + 7 if r < 45 else r - 5, .8)) if kieu == 'du' else ((0, r, .9),)): m.them('bass', N.tram2(n, .42, .75, 1.3), x + b * P, .55 * v)
    def go_(t0, t1, manh=1.0, vo=False):
        t, i = t0, 0
        while t < t1 - .01:
            if i % 4 in (0,) or (manh >= 1 and i % 4 == 2): m.them('trong', N.cajon('tum', .7 * min(1, manh)), t + H(.002), .55 * manh)
            if i % 4 == 2: m.them('trong', N.cajon('chat', .6), t, .34 * manh, .05, .12)
            if i % 2 == 1: m.them('trong', N.choi2(.14, .5), t, .20 * manh, .3)
            if i % 4 == 2 and vo: m.them('trong', N.vo2(5, .7), t, .30 * manh, 0, .15)
            t += .25; i += 1
    # ---- A 0–6,5: khoe đẹp, vui tươi
    hoi(0, Q + D1); dem(0, ('C', 'D7', 'C', 'G7')); go_(0, 4, .8)
    m.them('nhac', N.moc2(67, .4, .5, .2), 3.25, .30, .2, .2); m.them('nhac', N.moc2(71, .4, .5, .2), 3.75, .30, .2, .2)
    s(L('tom'), .75, .75); s(tom_(.4), .76, .35)
    s(N.dan_do(84, 1.2, .8), 2.0, .55, .1, .3); s(N.dan_do(88, 1.2, .8), 2.07, .5, .2, .3); s(N.dan_do(91, 1.3, .8), 2.14, .5, .3, .3); s(L('poc'), 1.98, .45)
    hoi(4, Q + [(4, 74, .5), (4.5, 76, .5)], sao=True); dem(4, ('C', 'D7', 'C')); go_(4, 7.25, .85); s(L('vut', .22), 4.18, .35, .3); s(L('poc'), 4.26, .5, .3); s(L('poc'), 4.76, .4, .1)
    for t in (5.0, 5.5, 6.0, 6.5): s(L('keng', 1.25), t, .34, .15, .2)                                  # gõ đũa vào chén đúng phách
    # 6,5 vẫn ăn mừng; cộc cộc; khựng
    hoi(6.5, [(0, 79, .5), (.5, 81, .5), (1, 84, .5)], .58, sao=True); m.them('bass', N.tram2(48, .4), 6.5, .5); m.them('bass', N.tram2(43, .3), 7.0, .5)
    for t in (7.25, 7.5): s(N.cajon('phot', 1), t, .75, .25); s(N.moc2(60, .25, 1, 1), t, .5, .25)
    # ---- B 8–16 mỏng, chừa chỗ
    s(cao(A2.hoang(), 1.22), 8.0, .55); [m.them('nhac', N.day2(n, 1.3, .75, .2, 'guitar'), 8.0 + .012 * i, .42, -.2 + .1 * i, .35) for i, n in enumerate((44, 51, 60, 63, 66))]
    for t in (8.5, 8.75, 9.0, 9.25): m.them('trong', N.cajon('tum', .45), t, .75 if (t * 4) % 2 == 0 else .55)
    for i in range(12): m.them('nhac', N.day2(48 + i, .20, .5 + .03 * i, .12, 'guitar', 3), 9.5 + .125 * i, .52 + .03 * i, .25 * (-1) ** i, .1)   # bị kéo tới gần mỏ: dây gảy bò lên
    [m.them('trong', N.cajon('phot', .6), 9.5 + .25 * i, .42 + .05 * i) for i in range(6)]
    s(L('boing'), 11.0, .85); s(boing(180, 420, .35), 11.02, .5); s(L('bep'), 11.0, .55); dap_(11.0, [(55, .24), (54, .24), (53, .40)], .62, .8)
    s(L('phut'), 11.48, .5, .3); s(L('toe'), 11.52, .42, .3)
    s(L('vut', .35), 12.0, .42, .3); dap_(12.0, [(50, .24), (49, .24), (48, .5)], .5, .7); s(cuc(420, .14), 12.02, .45, .3); s(cuc(500, .16), 12.25, .45, .3); s(N.moc2(72, .3, .9, 1), 12.62, .3, .5); s(N.moc2(69, .3, .9, 1), 12.72, .25, .5)
    for i, n in enumerate((60, None, 63, None)): (m.them('nhac', N.day2(n, .3, .5, .2, 'guitar', 2), 13.0 + .125 * i * 2, .7, -.1, .2) if n else None)
    hoi(13.5, [(0, 76, .5), (.5, 79, .5)], .5, .5); s(L('vut', .25), 13.72, .5, .3); m.them('nhac', N.day2(48, .7, .7, .2, 'guitar'), 14.0, .42); [m.them('trong', N.cajon('phot', .6), 14.0 + .125 * i, .22 + .05 * i) for i in range(4)]
    s(L('boing', 1.2), 14.5, .7); s(L('bep'), 14.5, .4); dap_(14.5, [(57, .18), (56, .18), (55, .14)], .5, .7)
    for i, (n, b) in enumerate(((60, 0), (64, .5), (67, 1), (71, 1.5), (72, 2), (74, 2.5), (77, 3), (79, 3.5))): m.them('nhac', N.day2(n, .5, .50 + .03 * i, .18, 'guitar'), 15.0 + b * P, .40 + .03 * i, -.1 + .08 * i, .2)
    [m.them('trong', N.cajon('chat', .4 + .1 * i), 16.5 + .125 * i, .16 + .06 * i, 0, .1) for i in range(4)]
    [m.them('trong', N.cajon('phot', .6), 15.0 + .5 * i, .34) for i in range(3)]; m.them('bass', N.tram2(43, .6, .6), 15.0, .45); m.them('bass', N.tram2(43, .6, .7), 16.0, .5)
    # ---- A2 16–21: trò chơi. ĐẸP = câu hỏi, XẤU = câu đáp
    go_(17, 21, 1.15, True); dem(17, ('C', 'G7', 'Am', 'G7'), 'du', .46); m.them('trong', N.chat2(True, .6), 17.0, .22, 0, .2)
    len_ = [(0, 76, .5), (.5, 79, .5), (1, 81, 1)]
    hoi(17, len_, .74, .9, sao=True); hoi(19, [(0, 79, .5), (.5, 81, .5), (1, 84, 1)], .74, .9, sao=True)
    dap_(18, [(55, .25), (54, .25), (53, .45)], .74, .9); dap_(20, [(57, .25), (56, .25), (55, .45)], .74, .9)
    for t in (17, 19): s(L('vut', .18), t - .03, .30, .3)
    for i, t in enumerate((18, 20)): s(L('boing', 1 + .15 * i), t, .60, -.2); s(L('bep'), t, .32, -.2)
    # 21–24,5: ba bạn thay nhau gọi, mỗi lần cao lên một bậc
    for i, (h, ns) in enumerate((('C', (72, 76, 79)), ('D7', (74, 78, 81)), ('F', (72, 77, 81)), ('G7', (74, 79, 83)))):
        t = 21 + .75 * i; hoi(t, [(0, ns[0], .5), (.5, ns[1], .5), (1, ns[2], .5)], .74, .9, sao=True); nt, r = HOA[h]
        m.them('bass', N.tram2(r, .5, .85), t, .62); m.them('nhac', N.quat2(nt, True, .3, .7, .01, 'guitar', 3), t + .25, .42, -.25, .15); m.them('nhac', N.quat2(nt, False, .3, .6, .01, 'guitar', 3), t + .5, .36, -.25, .15)
        m.them('trong', N.cajon('tum', .9), t, .62); m.them('trong', N.cajon('chat', .6), t + .5, .34, 0, .1); m.them('trong', N.choi2(.14, .5), t + .25, .2, .3); s(L('vut', .2), t - .02, .28, (-.4, .4, 0, -.4)[i])
    k = N.T_(.50); s(N.dinh(np.sin(2 * np.pi * np.cumsum(210 * 2 ** (1.5 * (k / .5) ** 1.6)) / SR) * (.4 + .6 * k / .5) * np.minimum(1, (.5 - k) / .02)), 23.98, .34); s(L('bep'), 23.95, .4)
    # ---- 24,5 THẮT NƠ rồi gần như im
    s(boing(140, 520, .5), 24.5, .8); s(L('poc'), 24.5, .7); [m.them('nhac', N.moc2(n, 1.2, .6, .3), 24.56 + .05 * i, .34, -.2 + .1 * i, .4) for i, n in enumerate((67, 71, 74, 79))]
    for i in range(3): m.them('nhac', N.moc2((60, 57, 60)[i], .3, .35, .1), 25.1 + .25 * i, .24, .2 * (-1) ** i, .3)
    k = N.T_(.36); s(N.dinh(np.sin(2 * np.pi * np.cumsum(900 * 2 ** (-1.5 * k / .36)) / SR) * np.minimum(1, k / .03) * np.minimum(1, (.36 - k) / .05)), 25.86, .16)
    for t, n in ((25.35, 64), (25.6, 59), (25.85, 64)): s(boing(n * 4, n * 5, .18), t, .22, .2)
    s(L('am'), 26.25, 1.0); s(L('sap'), 26.27, .75); m.them('trong', N.kick2(1), 26.25, .9); m.them('bass', N.tram2(36, .6, 1), 26.25, .7); s(N.moc2(79, .4, .8, 1), 26.72, .25, .3); s(N.moc2(74, .4, .8, 1), 26.86, .2, .4)
    # ---- K 27–32
    hoi(27, Q[:4] + [(2.5, 77, .5), (3, 79, .8)], .70, .85, sao=True); dem(27, ('C', 'G7'), 'du', .46); go_(27, 29, 1.1, True); s(N.reo(.9), 27.0, .22); m.them('trong', N.chat2(True, .6), 27.0, .2, 0, .2)
    for b, n in ((0, 67), (.5, 72), (1, 74), (1.5, 79)): m.them('giai', N.day2(n, .9, .65, .18, 'guitar'), 29.0 + b * P, .55, -.05, .3)              # Sol Đô Rê Sol: chữ ký Hạt Gạo, gảy một mình
    m.them('bass', N.tram2(48, .8, .6), 29.0, .42); m.them('bass', N.tram2(45, .6, .6), 30.0, .42); [m.them('trong', N.cajon('phot', .5), 29.5 + .5 * i, .24) for i in range(4)]
    for i, n in enumerate((50, 52, 53, 55)): m.them('nhac', N.day2(n, .22, .6, .12, 'guitar', 3), 30.25 + .125 * i, .34, .3, .1)                       # gà lò dò đứng dậy
    s(L('poc'), 30.32, .45, .3); hoi(30.75, [(0, 76, .5), (.5, 79, .5), (1, 81, .5)], .5, .55); m.them('nhac', N.quat2(HOA['F'][0], True, .5, .5), 31.0, .34, -.2, .2); m.them('bass', N.tram2(41, .4, .7), 31.0, .5)
    for i, n in enumerate((67, 69, 71, 74)): m.them('giai' if i else 'giai', N.moc2(n, .4, .6 + .06 * i, .3), 31.5 + .125 * i, .48 + .04 * i, -.05, .2)     # bốn nốt lấy đà, nối thẳng về đầu phim
    m.them('bass', N.tram2(43, .4, .8), 31.5, .55); m.them('nhac', N.quat2(HOA['G7'][0], True, .3, .6), 31.5, .36, -.25, .15); s(N.dan_do(88, .5, .7), 31.64, .34, .2, .2); s(L('poc'), 31.62, .35)
    return m


if __name__ == '__main__':
    m = lam(); o = N.phoi_cuoi(m, canh='san_khau', canh_muc=-24, phong='san', vang=.45, nin=(11.0, 24.5, 26.25), can_sfx=7.0, chat=-9.0, noi=6, ha=8, muc=dict(giai=1.3, nhac=1.0, trong=.85, bass=1.0), bao=True); o, tin = o if isinstance(o, tuple) else (o, ''); print(tin); N.ghi(o, sys.argv[1])
