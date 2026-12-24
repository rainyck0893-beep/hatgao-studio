"""BA ĐOẠN NHẠC NGHE THỬ CHO TẬP 12 "Bánh Mì ra đời" (Lớp âm thanh 23/12). Tự soạn, tự tổng hợp; không mẫu thu, không giọng thật.
    python3 nhac_tap12.py 1|2|3 ra.wav
  1 "Rốp Rốp Đàn Xếp"   lắc lư, 14 khung/phách (128,6 BPM), Đô trưởng – đàn xếp, ghi-ta phành phạch, đàn tranh; vỏ bánh "rốp rốp" gõ ngay trong câu nhạc
  2 "Nhồi Bột"          funk,   18 khung/phách (100 BPM),   Sol       – bass giật, kèn chặn tiếng "oa oa", mộc cầm, trống hộp; cục bột "bịch, phụp"
  3 "Xe Đẩy Leng Keng"  hành khúc tí hon, 15 khung/phách (120 BPM), Fa trưởng – đàn đồ chơi, kèn tuba, chổi quét; chuông xe "leng keng", kèn bóp "toe toe"
Bố cục đổi được: bai1(('A','B','A2','K')): A câu chính, B đoạn mỏng chừa chỗ cho thoại, A2 đủ nhạc cụ, K kết (có chữ ký Sol–Đô–Rê–Sol của Hạt Gạo).
Mỗi hàm trả (m, moc): m là Ban, thêm tiếng động và giọng rồi mới phối: m.them('sfx', A2.l_am(), 14.0, 1.0); N.ghi(N.phoi_cuoi(m, **PHOI[so]), 'nhac.wav')."""
import sys
import nhac_nhay as N, am_thanh2 as A2
from nhac_nhay import lech
PHACH = {1: 14 / 30, 2: 18 / 30, 3: 15 / 30}
PHOI = {1: dict(phong='bep', vang=.45), 2: dict(phong='bep', vang=.35), 3: dict(phong='san', vang=.42)}


def _nua(h):
    """'G7/C' = nửa ô nhịp đầu G7, nửa sau C."""
    h = h.split('/'); return h if len(h) == 2 else h * 2
def _luoi(P, lac=.5, chia=1.0):
    """Phách → giây; lac: nửa phách sau rơi ở đâu (0,5 thẳng, 0,62 lắc lư). chia=.5: lắc ở mức móc kép."""
    def g(b, T0=0.0):
        b = b / chia; i = b // 1; r = b - i; return T0 + (i + (r / .5 * lac if r <= .5 else lac + (r - .5) / .5 * (1 - lac))) * chia * P
    return g


# ================================================================ 1. Rốp Rốp Đàn Xếp
C1 = {'C': (48, (64, 67, 69, 72)), 'A7': (45, (61, 64, 67, 69)), 'Dm': (50, (62, 65, 69, 72)), 'G7': (43, (62, 65, 67, 71)), 'F': (41, (60, 65, 67, 69)), 'Fm': (41, (60, 65, 68, 74)), 'D7': (50, (60, 66, 69, 74))}
# câu nhạc: hai nốt lặp → nhảy vọt quãng 6 → "rốp rốp" → rơi xuống. (phách, midi, dài)
A1 = [(0, 79, .5), (.5, 79, .5), (1, 88, .9), (3, 84, .5), (3.5, 81, .5), (4, 81, .5), (4.5, 81, .5), (5, 88, .9), (7, 86, .5), (7.5, 85, .5),
      (8, 81, .5), (8.5, 81, .5), (9, 89, .9), (11, 86, .5), (11.5, 84, .5), (12, 83, .5), (12.5, 86, .5), (13, 79, .5), (13.5, 83, .5), (14, 84, 1.2)]
RP1 = (2, 2.5, 6, 6.5, 10, 10.5, 15.5)
B1 = [(0, 81, .5), (.5, 84, .5), (1.5, 79, 1), (3, 81, .5), (4.5, 80, .5), (5, 84, .5), (6, 86, 1.5), (8, 88, .5), (8.5, 86, .5), (9.5, 84, 1), (11, 79, .5), (12.5, 81, .5), (13, 78, .5), (14, 79, .5), (14.5, 81, .5), (15, 83, .5)]
def bai1(bo_cuc=('A', 'B', 'A2', 'K')):
    N.lam_moi(121); P = PHACH[1]; dai = dict(A=16, B=16, A2=16, K=16); m = N.Ban(sum(dai[q] for q in bo_cuc) * P + .02); L = _luoi(P, .62); T0 = 0.0; moc = []
    g = lambda b: L(b, T0)
    def pompe(b0, hoa, a=1.0):
        for i, h in enumerate(hoa):
            for b in range(4): m.them('nhac', N.quat2(C1[_nua(h)[b // 2]][1], b % 2 == 0, .30 if b % 2 == 0 else .17, .55 if b % 2 == 0 else .9, .007, 'guitar', 7 if b % 2 == 0 else 15), g(b0 + 4 * i + b) + lech(.003), .165 * a * (.8 if b % 2 == 0 else 1), -.35, .10)
    def tr(b0, hoa, a=1.0, di=False):
        for i, h in enumerate(hoa):
            h, h2 = _nua(h); r = C1[h][0]; r2 = (r + 7 if r < 46 else r - 5) if h2 == h else C1[h2][0]; tiep = C1[_nua(hoa[(i + 1) % len(hoa)])[0]][0]
            for b, n in (((0, r), (1, r + 4 if h not in ('Dm', 'Fm') else r + 3), (2, r2), (3, tiep + (1 if tiep < r2 else -1))) if di else ((0, r), (2, r2))): m.them('bass', N.tram2(n, .40 if di else .62, .75, 1.3), g(b0 + 4 * i + b) + lech(.003), .5 * a)
    def go(b0, o, a=1.0, trong=True):
        for i in range(o):
            for b in range(4):
                m.them('trong', N.choi2(.17, .5 + .3 * (b % 2)), g(b0 + 4 * i + b) + lech(.003), (.16, .26)[b % 2] * a, .2, .08); m.them('trong', N.chat2(False, .5), g(b0 + 4 * i + b + .5) + lech(.003), .10 * a, .35)
            if trong: m.them('trong', N.kick2(.7), g(b0 + 4 * i), .42 * a); m.them('trong', N.kick2(.6), g(b0 + 4 * i + 2), .34 * a); [m.them('trong', N.vo2(5, .7), g(b0 + 4 * i + b), .24 * a, 0, .25) for b in (1, 3)]
    def rop(b, a=.62, pan=0.0): m.them('trong', A2.l_rop(12), g(b), a, pan, .10)
    def dx(cau, a=.34, day_=False, cao=0, nang=.75):
        for b, n, d in cau: m.them('nhac', N.xep([n + cao, n + cao - 12] if day_ else n + cao, max(.12, g(b + d) - g(b) - .02), nang), g(b) + lech(.002), a, .08, .16)
    HA = ('C', 'A7', 'Dm', 'G7/C')
    for q in bo_cuc:
        if q in ('A', 'A2'):
            d2 = q == 'A2'; moc.append(T0); pompe(0, HA, 1.1 if d2 else .85); tr(0, HA, 1, d2); go(0, 4, 1.0 if d2 else .7, d2); dx(A1, .36, d2, 0, .85 if d2 else .7)
            for i, b in enumerate(RP1): rop(b, .72 if d2 else .62, .25 * (-1) ** i)
            if d2:
                for b, n, d in A1: m.them('nhac', N.day2(n, .6, .8, .12, 'tranh', 1.4), g(b) + lech(.003), .17, .4, .3)
                for b, n in ((2, 72), (2.5, 76), (6, 73), (6.5, 76), (10, 74), (10.5, 77)): m.them('nhac', N.dan_do(n + 12, .7, .7), g(b), .13, -.4, .3)
                m.them('trong', N.chat2(True, .9), g(0), .30, .2, .3)
        elif q == 'B':
            H = ('F', 'Fm', 'C', 'D7'); pompe(0, H, .55); tr(0, H, .85, True); go(0, 4, .55, False)
            for i, h in enumerate(H): m.them('nhac', N.xep(C1[h][1][:2], 2.6 * P, .30, 9), g(4 * i), .085, -.1, .25)
            for b, n, d in B1: m.them('nhac', N.day2(n, .9, .7, .11, 'tranh', 1.0, 2 if d >= 1 else 0), g(b) + lech(.004), .34, .15, .32)
            for i, n in enumerate((67, 71, 74, 77, 79, 83)): m.them('nhac', N.day2(n + 0, .5, .5 + .08 * i, .12, 'tranh', 1.3), g(14 + i / 3), .10 + .02 * i, -.3 + .1 * i, .3)
        else:
            pompe(0, ('C', 'A7'), 1.0); tr(0, ('C', 'A7'), 1, True); go(0, 2, 1.0); dx(A1[:8], .36, True, 0, .85); [rop(b, .7, .2) for b in (2, 2.5, 6, 6.5, 7, 7.5)]
            for b in (8, 9): m.them('nhac', N.quat2(C1['Dm'][1], True, .25, .9, .006, 'guitar', 9), g(b), .26, -.2, .15); m.them('nhac', N.xep(C1['Dm'][1], .16, .9), g(b), .30, 0, .2); m.them('trong', N.kick2(.9), g(b), .5); rop(b + .5, .75, -.2)
            for b, n, d in ((10, 79, .5), (10.5, 84, .5), (11, 86, .75), (11.75, 91, 1.6)): m.them('nhac', N.xep([n, n - 12], d * P, .8), g(b), .36, .05, .2); m.them('nhac', N.day2(n, .9, .85, .12, 'tranh'), g(b), .24, .35, .35)
            m.them('nhac', N.xep((72, 76, 79, 84), 1.35 * P, .95), g(13.5), .42, 0, .3); m.them('nhac', N.quat2((60, 64, 67, 72, 76), True, .9, .95, .014, 'guitar', 2), g(13.5), .32, -.2, .3); m.them('bass', N.tram2(36, .9, .95), g(13.5), .62); m.them('trong', N.kick2(1), g(13.5), .6); m.them('trong', N.chat2(True, 1), g(13.5), .32, .2, .3)
            rop(15, .95); rop(15.12, .6, .3)
        T0 += dai[q] * P
    return m, moc


# ================================================================ 2. Nhồi Bột (funk) – vị trí tính theo móc kép (1/4 phách)
R2 = {'G': [(0, 43, 2, 1.), (3, 55, 1, .7), (6, 53, 1.6, .8), (8, 43, 1.4, .8), (10, 50, 1.5, .9), (12, 53, 1, .6), (13, 54, 1, .7), (14, 55, 1.5, 1.)],
      'C': [(0, 48, 2, 1.), (3, 60, 1, .7), (6, 58, 1.6, .8), (8, 48, 1.4, .8), (10, 55, 1.5, .9), (13, 46, 1, .7), (14, 47, 1.5, .9)], 'D': [(0, 50, 2, 1.), (3, 62, 1, .7), (6, 60, 1.5, .8), (8, 45, 1.5, .9), (10, 50, 1.4, .8), (12, 42, 1.5, .9), (14, 41, 1.5, .8)]}
C2 = {'G': (65, 71, 74), 'C': (64, 70, 74), 'D': (66, 72, 76)}
A2_ = [(0, 71, 2), (2, 74, 1), (3, 74, 3), (6, 71, 1), (7, 67, 4), (13, 65, 1), (14, 67, 2), (32, 72, 2), (34, 76, 1), (35, 76, 3), (38, 72, 1), (39, 70, 4), (45, 67, 1), (46, 70, 2), (48, 74, 2), (50, 72, 2), (52, 70, 1), (53, 71, 1), (54, 69, 5)]
OA2 = [(None, 4), (74, 1), (77, 3), (74, 3), (None, 5)]      # kèn đáp lời ở ô 2 và 4: "oa oà"
def bai2(bo_cuc=('A', 'B', 'A2')):
    N.lam_moi(122); P = PHACH[2]; dai = dict(A=16, B=16, A2=16, K=2); m = N.Ban(sum(dai[q] for q in bo_cuc) * P + (.9 if 'K' not in bo_cuc else 0)); L = _luoi(P, .56, .5); T0 = 0.0; moc = []
    g = lambda k: L(k / 4, T0)
    def bas(k0, h, a=1.0):
        for k, n, d, v in R2[h]: m.them('bass', N.tram2(n, d * P / 4 + .03, v, 1.5, .8 if n >= 53 else .25), g(k0 + k) + lech(.002), .55 * a)
    def kim(k0, h, a=1.0):
        for k, v in ((2, .9), (3, .5), (6, .8), (10, .9), (11, .5), (15, .7)):
            for q, n in enumerate(C2[h]): m.them('nhac', N.day2(n, .11, v, .1, 'kim', 9, 0, 1.2), g(k0 + k) + .003 * q + lech(.002), .15 * a, -.4 + .1 * q, .08)
    def go(k0, o, a=1.0, day_=True):
        for i in range(o):
            for k, kk, v in ((0, 'tum', 1.), (3, 'phot', .5), (4, 'chat', .95), (6, 'phot', .4), (7, 'tum', .7), (9, 'phot', .5), (10, 'tum', .85), (12, 'chat', 1.), (14, 'phot', .5), (15, 'phot', .6)): m.them('trong', N.cajon(kk, v), g(k0 + 16 * i + k) + lech(.002), .52 * a, .1, .10)
            for k in range(16): m.them('trong', N.chat2(k == 14, (.8, .35, .6, .4)[k % 4]), g(k0 + 16 * i + k) + lech(.002), .14 * a, .35)
            if day_: [m.them('trong', N.vo2(6, .8), g(k0 + 16 * i + k), .34 * a, 0, .2) for k in (4, 12)]; m.them('trong', N.kick2(.9), g(k0 + 16 * i), .45 * a); m.them('trong', N.kick2(.8), g(k0 + 16 * i + 10), .36 * a)
    def oa(k0, a=.30, cao=0): m.them('nhac', N.dong([(None if n is None else n + cao, g(k0 + sum(d for _, d in OA2[:i]) + d_) - g(k0 + sum(d for _, d in OA2[:i]))) for i, (n, d_) in enumerate(OA2)], 'ken', .9, .7), g(k0), a, .3, .25)
    def nhoi(k, a=.55): m.them('trong', A2.l_bich(), g(k), a, -.15, .1); m.them('trong', A2.l_bot(), g(k) + .06, a * .55, .3, .25)
    for q in bo_cuc:
        if q in ('A', 'A2'):
            d2 = q == 'A2'; moc.append(T0)
            for i, h in enumerate(('G', 'G', 'C', 'D')): bas(16 * i, h); kim(16 * i, h, 1.0 if d2 else .8)
            go(0, 4, 1.0 if d2 else .8, d2); oa(16, .32); nhoi(28); nhoi(30, .6)
            for k, n, d in A2_:
                m.them('nhac', N.moc2(n, .5, .9, .6), g(k) + lech(.002), .42, -.05, .15); m.them('nhac', N.moc2(n + 12, .4, .7, .8), g(k), .14, .2, .2)
                if d2: m.them('nhac', N.dong([(n, d * P / 4)], 'ken', .75, .25), g(k), .20, .3, .2); m.them('nhac', N.day2(n, .4, .9, .1, 'kim', 2.5), g(k), .18, -.3, .2)
            nhoi(60, .65); nhoi(62, .7)
            if d2: m.them('trong', N.chat2(True, 1), g(0), .35, .2, .3)
        elif q == 'B':
            for i, h in enumerate(('C', 'C', 'G', 'D')): bas(16 * i, h, .85)
            go(0, 3, .55, False); [nhoi(16 * i + k, .5) for i in range(3) for k in (4, 12)]
            for i, c in enumerate(((60, 64, 67, 70), (60, 65, 69, 74), (62, 65, 67, 71))):
                for k, j in ((0, 0), (3, 2), (5, 1), (8, 3), (11, 2), (14, 1)): m.them('nhac', N.moc2(c[j], .5, .55, .3), g(16 * i + k) + lech(.003), .26, -.25 + .12 * j, .25); m.them('nhac', N.moc2(c[j] + 12, .45, .6, .6), g(16 * i + k) + lech(.003), .24, .25 - .12 * j, .3)
            m.them('nhac', N.dong([(82, 4 * P / 4), (79, 2 * P / 4), (77, 2 * P / 4), (74, 7 * P / 4)], 'ken', .6, .5), g(32), .20, .3, .35)
            for k in range(8): m.them('trong', N.cajon('chat' if k % 2 else 'tum', .5 + .06 * k), g(48 + 2 * k), .30 + .04 * k, -.2 + .05 * k, .1)
            for k, n in enumerate((62, 65, 67, 69, 70, 71, 74, 77)): m.them('nhac', N.moc2(n, .4, .5 + .06 * k, .6), g(48 + 2 * k), .22 + .02 * k, 0, .2)
        T0 += dai[q] * P
    # chữ ký Hạt Gạo + cú chốt thay ô cuối
    k1 = -8
    for k, n in ((0, 67), (2, 72), (3, 74), (5, 79)): m.them('nhac', N.moc2(n, .7, .95, .7), g(k1 + k), .46, 0, .3); m.them('nhac', N.dong([(n, (1.5 if k != 5 else 3) * P / 4)], 'ken', .9, .4), g(k1 + k), .26, .2, .25)
    m.them('nhac', N.moc2(67, .7, 1, .6), g(0), .5, 0, .3); m.them('nhac', N.quat2(C2['G'] + (79,), True, .5, .95, .008, 'kim', 4), g(0), .30, -.2, .3); m.them('bass', N.tram2(43, .5, 1, 1.6, .5), g(0), .65); m.them('trong', N.kick2(1), g(0), .6); m.them('trong', A2.l_bich(), g(0), .7); m.them('trong', A2.l_bot(), g(0) + .05, .5, .2, .3)
    return m, moc


# ================================================================ 3. Xe Đẩy Leng Keng (hành khúc tí hon)
C3 = {'F': (41, (69, 72, 77)), 'C7': (36, (67, 70, 76)), 'F7': (41, (69, 72, 75)), 'Bb': (46, (70, 74, 77)), 'Dm': (38, (69, 74, 77)), 'G7': (43, (71, 74, 77)), 'Bb7': (46, (68, 74, 77))}
A3 = [(0, 77, .4), (.5, 80, .2), (.75, 81, .25), (1, 84, .4), (1.5, 89, .8), (4, 76, .4), (4.5, 78, .2), (4.75, 79, .25), (5, 82, .4), (5.5, 88, .8),
      (8, 77, .4), (8.5, 80, .2), (8.75, 81, .25), (9, 84, .4), (9.5, 87, .8), (10.5, 86, .4), (11, 82, .4), (11.5, 80, .4), (12, 81, .4), (12.5, 84, .4), (13, 79, .4), (13.5, 76, .4), (14, 77, .8)]
B3 = [(None, 1), (62, .5), (65, .5), (69, 1), (67, .5), (65, .5), (67, 1), (62, 1), (59, 1.5), (None, .5), (None, 1), (64, .5), (67, .5), (70, 1), (69, .5), (67, .5), (69, 1.5), (65, 1), (None, 1.5)]
def bai3(bo_cuc=('A', 'B', 'A2', 'K'), ro=False):
    """ro=True (24/12): bè chính vào kênh 'giai' để phoi_cuoi giữ nổi trên phần đệm, kèn là dàn 'ken_that'."""
    GI, KEN = ('giai', 'ken_that') if ro else ('nhac', 'ken')
    N.lam_moi(123); P = PHACH[3]; dai = dict(A=16, B=16, A2=16, K=8); m = N.Ban(sum(dai[q] for q in bo_cuc) * P + .02); L = _luoi(P, .54); T0 = 0.0; moc = []
    g = lambda b: L(b, T0)
    def tu(b0, hoa, a=1.0):
        for i, h in enumerate(hoa):
            h, h2 = _nua(h); r = C3[h][0]; r2 = (r - 5 if r >= 41 else r + 7) if h2 == h else C3[h2][0]
            for b, n in ((0, r), (2, r2)): m.them('bass', N.dong([(n, .62 * P)], 'tuba', .85), g(b0 + 4 * i + b) + lech(.003), .55 * a, -.1, .08)
            for b in (1, 3):
                for q, n in enumerate(C3[h if b < 2 else h2][1]): m.them('nhac', N.day2(n - 12, .16, .7, .15, 'guitar', 8), g(b0 + 4 * i + b) + .003 * q + lech(.002), .15 * a, .35 - .1 * q, .12)
    def go(b0, o, a=1.0, day_=True):
        for i in range(o):
            for b in (0, 1, 1.5, 2, 3, 3.5): m.them('trong', N.choi2(.12, .8 if b in (1, 3) else .45), g(b0 + 4 * i + b) + lech(.002), .26 * a, .2, .08)
            if day_: [m.them('trong', N.kick2(.7), g(b0 + 4 * i + b), .40 * a) for b in (0, 2)]; [m.them('trong', N.chat2(b == 3.5, .6), g(b0 + 4 * i + b), .13 * a, .35) for b in (.5, 1.5, 2.5, 3.5)]
    def do_(cau, a=.36, cao=0, hai=False):
        for b, n, d in cau:
            m.them(GI, N.dan_do(n + cao, .7 if d > .3 else .15, .75), g(b) + lech(.002), a, -.05, .18)
            if hai: m.them(GI, N.moc2(n - 12, .4, .8, .7), g(b), .22, .25, .15); m.them(GI, N.dong([(n - 12, max(.1, d * P))], KEN, .6), g(b), .15, .35, .2)
    def toe(b, a=.5): m.them('trong', A2.l_toe(), g(b), a, .4, .15)
    def keng(b, a=.34, cao=1.0): m.them('trong', A2.l_keng(cao), g(b), a, -.4, .2)
    HA = ('F', 'C7', 'F7/Bb7', 'C7/F')
    for q in bo_cuc:
        if q in ('A', 'A2'):
            d2 = q == 'A2'; moc.append(T0); tu(0, HA, 1.0 if d2 else .85); go(0, 4, 1.0 if d2 else .7, d2); do_(A3, .38, 0, d2); toe(2.5, .5); keng(6.5, .36); keng(15, .36)
            if d2:
                for b in (1, 3, 5, 7, 9, 11, 13): m.them('trong', N.vo2(5, .6), g(b), .20, 0, .2)
                m.them('trong', N.chat2(True, .9), g(0), .30, .2, .3); toe(10.5 + 4, .38)
        elif q == 'B':
            tu(0, ('Dm', 'G7', 'C7', 'F'), .8); go(0, 4, .55, False); c = [(n, d * P) for n, d in B3]; m.them(GI, N.dong(c, KEN, .65, .35), g(0), .17 if ro else .30, .1, .28)
            for b, n in ((3.5, 86), (6.5, 83), (7, 86), (11.5, 88), (14, 84), (14.5, 86), (15, 87), (15.5, 88)): m.them('nhac', N.dan_do(n, .6, .55), g(b), .20, -.35, .3)
            keng(7.5, .26, 1.12)
        else:
            tu(0, ('F',), 1.0); go(0, 1, 1.0); do_([(0, 79, .4), (.5, 84, .4), (1, 86, .4), (1.5, 91, 1.2)], .42, 0, True)                                                     # chữ ký Sol–Đô–Rê–Sol
            for b, n in ((3, 88), (3.5, 86), (4, 84)): do_([(b, n, .4)], .36, 0, True)
            toe(5, .55); m.them('bass', N.dong([(41, .9 * P)], 'tuba', 1), g(6), .7); m.them('nhac', N.quat2((65, 69, 72, 77), True, .7, .95, .01, 'guitar', 3), g(6), .30, .1, .3); do_([(6, 89, .8), (6, 77, .8)], .42); m.them('trong', N.kick2(1), g(6), .6); m.them('trong', N.chat2(True, 1), g(6), .3, .2, .3); keng(6.5, .4)
        T0 += dai[q] * P
    return m, moc


BAI = {1: bai1, 2: bai2, 3: bai3}; TEN = {1: 'RopRopDanXep', 2: 'NhoiBot', 3: 'XeDayLengKeng'}
def xuat(so, p=None, bao=False):
    import numpy as np
    A2.RL = np.random.default_rng(1200 + so); m, moc = BAI[so](); o = N.phoi_cuoi(m, bao=bao, **PHOI[so])
    if p: N.ghi(o, p)
    return m, moc, o


if __name__ == '__main__':
    m, moc, o = xuat(int(sys.argv[1]), sys.argv[2], True); print('ok', sys.argv[2], round(o.shape[1] / N.SR, 2), 's; câu nhạc chính ở giây', [round(x, 2) for x in moc])
