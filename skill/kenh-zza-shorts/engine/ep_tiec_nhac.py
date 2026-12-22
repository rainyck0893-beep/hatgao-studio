"""Tập đặc biệt (không đánh số) – TIỆC ÂM NHẠC NGOÀI TRỜI, điệu nhảy TRÂU DẬM (Duet 22/12). 32 giây, 120 BPM, 16 ô nhịp.
Cả nhóm trổ tài nhảy; Trâu đứng rụt rè 'đâu có biết nhảy' → Hạt Gạo chỉ: LẮC, LẮC, DẬM → Trâu dậm một cú, cả nhóm BAY, nón – khăn – kính – chuông đổi chủ →
thành điệu nhảy hay nhất đêm → DJ Cà Phê ngủ suốt tiệc mới tỉnh: 'Ủa… tiệc bắt đầu chưa?' → Trâu dậm lần nữa (nối khung đầu)."""
import math, os
import numpy as np, cv2
import cairocffi as cairo
from core import ease, lerp, rgb, rrect, ghi_hop_chu, W, H
from fx import pop_text, confetti, zzz, back, mo_hoi
import dieu_nhay as D, san_khau_dem as SKD, boi_canh as BC
from nang_cap import ve_chu_len, _el
from bai_tiec import T_DAM

PH = .5; cv2.setNumThreads(1)
#         x     y sàn  cỡ
VT = dict(G=(238, 1650, 192), N=(676, 1676, 168), M=(856, 1600, 176), T=(520, 1548, 212), C=(540, 1052, 150))
LO = dict(G='gao', N='nep', M='giot', T='trau', C='caphe')
CHU_PK = [dict(non='G', khan='N', kinh='C', chuong='T'), dict(non='T', khan='M', kinh='G', chuong='N'), dict(non='N', khan='G', kinh='T', chuong='M'), dict(non='M', khan='T', kinh='N', chuong='G')]
BAY = [(20.0, 22.0), (23.0, 24.0), (25.0, 26.0), (27.0, 28.0), (33.5, 35.5)]          # (dậm, đáp)
NEP, VANG_, XANH, HONG, LAM = (.72, .62, .75), (.35, .82, 1), (1, .8, .25), (.85, .3, 1), (1, .45, .35)      # màu đèn (B, G, R)


def _eq():
    """12 dải phổ của nhạc theo khung hình (cột nhạc trên bệ DJ nhảy theo nhạc thật)."""
    p = os.environ.get('NHAC_WAV', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nhac.wav'))
    if not os.path.exists(p): return None
    import scipy.io.wavfile as wf
    sr, x = wf.read(p); x = x.astype(np.float32).mean(1) / 32768; o = []; f = np.fft.rfftfreq(2048, 1 / sr); m = np.geomspace(50, 11000, 13)
    for k in range(int(len(x) / sr * 30)):
        i = int(k / 30 * sr); z = np.abs(np.fft.rfft(np.pad(x[i:i + 2048], (0, max(0, 2048 - len(x[i:i + 2048])))) * np.hanning(2048))); o.append([20 * math.log10(z[(f >= a) & (f < b)].max() * (1 + j * .35) + 1e-3) for j, (a, b) in enumerate(zip(m, m[1:]))])
    o = np.clip((np.array(o) - 8) / 34, 0, 1)
    for k in range(1, len(o)): o[k] = np.maximum(o[k], o[k - 1] - .09)
    return o
EQ = _eq(); _SK = None
def SK():
    global _SK
    if _SK is None: _SK = SKD.SanKhau()
    return _SK


# ---------------------------------------------------------------- diễn biến
def S(T):
    """Tư thế mọi nhân vật ở giây T của bài nhạc."""
    b = T / PH; o = {}; st = {}
    for q, (x, y, s) in VT.items(): st[q] = dict(x=x, y=y, s=s, p=D.nhun(b, lech=dict(N=1).get(q, 0)), bc='vui', look=(0, 0), pk=(), ng=0.0, chop=1.0 if ((T + dict(G=0, N=.7, M=1.3, T=1.9, C=0)[q]) % 2.7) < .11 else 0.0)
    G, N, M, R, C = (st[q] for q in 'GNMTC')
    C.update(bc='vui', chop=1.0, p=D.nhun(b, .7)); C['p'].update(tay=((-46, 6 + 5 * D.ben(b)), (46, 6 - 5 * D.ben(b)))); C['ng'] = 0
    C['p']['rot'] = .16 * math.sin(b * math.pi / 4) + .05 * D.ben(b)
    R.update(p=D.rut_re(b), bc='lo', look=(math.copysign(.9, math.sin(T * 1.7)), .2))
    if 4 <= T < 10: R['x'] += {2: 26, 3: -30, 4: -24}[int(T // 2)] * ease((T % 2) / .5)          # rụt lại, sợ tới lượt mình
    ph = 0 if T < 20 else 1 + sum(T >= t1 for _, t1 in BAY[1:3]) if T < 28 else 0; bay_ = None
    if T < 4:
        for q in 'GNM': st[q]['bc'] = 'cuoi' if (T % 2) > 1 else 'vui'
        v = ease((T - 1.9) / .7)                                                                  # nhún nhảy đi vào từ hai bên
        G['x'] = lerp(150, G['x'], v); N['x'] = lerp(760, N['x'], v); M['x'] = lerp(930, M['x'], v)
        if T > 3: G['p'] = D.tron(D.nhun(b), D.tao_dang(1, b, 0), ease((T - 3) / .2)) if T < 3.9 else D.nhun(b); G['bc'] = 'thich'
    elif T < 6:                                                                                   # Hạt Gạo: LẮC NÓN
        k = b - 8; G.update(bc='cuoi', p=D.lac(b)); u = (k - 1.9) / 2.0
        if 0 < u < 1: G['p'].update(ndy=-92 * 4 * u * (1 - u), nrot=2 * math.pi * ease(u)); G.update(bc='thich' if u < .75 else 'tu_hao', look=(0, -1.2)); G['p']['tay'] = ((-46, -40), (46, -40))
        N.update(look=(-1, 0), bc='thich'); M.update(look=(-1, 0), bc='thich')
    elif T < 8: N.update(p=D.deo(b + .22), bc='cuoi' if int(b + .3) % 2 == 0 else 'nham'); G.update(look=(1, -.2), bc='thich'); M.update(look=(-1, .2), bc='thich')
    elif T < 10: M.update(p=D.xoay(b, .5), bc='cuoi'); G.update(look=(1, 0), bc='thich'); N.update(look=(1, 0), bc='cuoi')
    elif T < 12:
        q = [10.0, 10.125, 10.375, 10.5, 10.75, 11.0, 11.125]; k = sum(T >= a for a in q); w = 11 * (-1) ** k * math.exp(-4 * (T - q[k - 1])); C['p'].update(tay=((-50 + w, 4), (46, -34 + 8 * D.dap(b))), rot=.10 + .10 * math.sin(T * 3.1)); C['bc'] = 'vui'
        if T > 10.9: C['p'] = D.tron(C['p'], D.P(dy=13 + 3 * math.sin(T * 3), rot=.32), ease((T - 10.9) / .3))
        for q in 'GNM': st[q].update(look=(.4 if q != 'M' else -.4, -1.2), bc='vui' if T < 11 else 'to_mo')
    elif T < 14:                                                                                  # đèn rọi Trâu
        C.update(p=D.P(dy=6 + 2 * math.sin(T * 2.4), rot=.22)); R.update(p=D.rut_re(b * .8), bc='lo' if T > 12.5 else 'to_mo', look=(0, .9) if T > 12.5 else (0, 0), ng=.10 * ease((T - 12.5) / .4))
        for q, lx in (('G', 1), ('N', -1), ('M', -1)): st[q].update(p=D.P(dy=1.5 * math.sin(T * 2.6 + lx)), look=(lx, -.6), bc='to_mo' if T < 13 else 'ngai')
    elif T < 16:                                                                                  # "Để tui! Để tui!" rồi chỉ bước
        C.update(p=D.P(dy=6 + 2 * math.sin(T * 2.4), rot=.22)); v = ease((T - 14) / .45); R.update(p=D.rut_re(b * .8), bc='to_mo', look=(-1, .5))
        h = 26 * abs(math.sin(math.pi * min(1, (T - 14) / .48))) * (T < 14.48) + 26 * abs(math.sin(math.pi * (T - 14.48) / .48)) * (14.48 <= T < 14.96)
        G.update(p=D.P(h=h, sq=1 + .003 * h, tay=((-30, 24), (47, -48))), bc='tu_hao' if T < 14.5 else 'cuoi', look=(1, -.7))
        if T >= 14.96:
            k = (T - 15) / .25; G.update(p=D.lac(k) if k < 1.6 else D.dam(k, 2, 1.0, .8), bc='vui' if k < 2 else 'tu_hao', look=(.6, -.4))
        for q in 'NM': st[q].update(p=D.nhun(b, .5), look=(-1, -.2), bc='vui')
    elif T < 20:                                                                                  # Trâu thử: LẮC… LẮC… nhấc chân…
        C.update(p=D.P(dy=6 + 2 * math.sin(T * 2.4), rot=.22 + .1 * math.sin(T * 3)))
        if T < 18: R.update(p=D.lac((T - 16) / 1.0, .95), bc='to_mo' if T < 16.5 else ('vui' if T < 17.1 else 'thich'), look=(0, .3))
        else: R.update(p=D.tron(D.lac(1.95, .95), D.dam(b, 40, 2.7, 4.0), ease((T - 18) / .3)), bc='tu_hao' if T < 18.6 else ('nham' if T < 19.25 else 'tu_hao'), look=(0, 0))
        for q in 'GNM':
            st[q].update(p=D.vo_tay(b), bc='thich' if T < 18.5 else 'cuoi', look=(1 if q == 'G' else -1, -.8))
            if T > 19.2: st[q].update(p=D.P(dy=3 + 1.2 * math.sin(T * 40) * (T > 19.6), sq=.97), bc='to_mo' if T < 19.62 else 'hoang', look=(.9 if q == 'G' else -.9, -.9))
    elif T < 22 or T >= 33.5:                                                                     # DẬM!!! cả nhóm bay
        t0 = 20.0 if T < 22 else 33.5; k = T - t0; bb = k / PH; bay_ = (t0, t0 + 2.0)
        for q, cao, dg, xo in (('G', 300, 'sao', 0), ('N', 215, 'co', -1), ('M', 345, 'dap', 1), ('C', 88, 'sao', 0)):
            st[q].update(p=D.bay(bb, 0, 4.0, cao, dg, xo, T), look=(0, 0)); st[q]['bc'] = 'hoang' if k < 1.05 else ('thich' if k < 1.5 else 'cuoi')
        C['bc'] = 'vui'; C['chop'] = 1.0; R.update(p=D.dam(bb, 0), bc='nham' if k < .3 else ('hoang' if k < .85 else ('to_mo' if k < 1.3 else 'thich')), look=(0, -1.3 if k > .4 else 0))
        G['x'] += 18 * math.sin(k * 2); N['x'] += 118 * math.sin(math.pi * min(1, k / 2)) ** .7
    elif T < 28:                                                                                  # ĐIỆP KHÚC: LẮC · LẮC · DẬM · BAY
        i = int((T - 22) // 2); bb = (T - 22 - 2 * i) / PH; DG = [('sao', 'dap', 'co', 'co'), ('co', 'sao', 'sieu', 'sao'), ('sieu', 'co', 'sao', 'dap')][i]
        for q, cao, dg, xo in (('G', 165, DG[0], (0, 1, 0)[i]), ('N', 140, DG[1], (0, 0, -1)[i]), ('M', 190, DG[2], (1, 0, 0)[i]), ('C', 62, DG[3], 0)):
            nen = D.lac(bb); e = .20 * math.exp(-bb * 5.5); nen['sq'] -= e; nen['dy'] += 12 * math.exp(-bb * 5.5)
            st[q]['p'] = nen if bb < 1.45 else (D.tron(nen, D.bay(bb, 2, 2, cao, dg), ease((bb - 1.45) / .5)) if bb < 2 else D.bay(bb, 2, 2, cao, dg, xo, T))
            st[q].update(bc=('cuoi' if bb < 2 else ('thich' if bb < 3.2 else 'cuoi')) if q != 'C' else 'vui')
        C['p']['tay'] = ((-46, 6), (46, 6)) if bb < 2 else C['p']['tay']
        if bb < 1.0: p = D.lac(bb)
        elif bb < 3.1: p = D.tron(D.lac(bb), D.dam(bb, 2, 1.7, .95), ease((bb - 1.0) / .35))
        else: p = D.tron(D.dam(bb, 2), D.P(dy=-3, tay=((-44, -46), (44, -46))), ease((bb - 3.0) / .4)); p = D.tron(p, D.lac(bb), ease((bb - 3.62) / .38))
        R.update(p=p, bc='cuoi' if bb < 1.2 or bb > 2.5 else 'tu_hao')
        if bb >= 2: bay_ = (22 + 2 * i + 1, 22 + 2 * i + 2)
    else:                                                                                         # tạo dáng, DJ tỉnh dậy
        k = ease((T - 28) / .16); e = math.exp(-(T - 28) * 5)
        for q, kd in (('G', 0), ('N', 1), ('M', 2), ('T', 3)): p = D.tao_dang(k, b, kd); p['sq'] -= .16 * e; p['dy'] += 10 * e; st[q].update(p=p, bc='tu_hao' if q in 'GT' else 'cuoi')
        if T < 29.2: C.update(p=D.P(dy=10, rot=.26))
        else:
            v = ease((T - 29.2) / .3); C.update(p=D.P(dy=6 - 8 * v - 3 * math.sin((T - 29.2) * 9) * math.exp(-(T - 29.2) * 3), rot=.2 * (1 - v), sq=1 + .08 * v * math.exp(-(T - 29.2) * 4), tay=((-46, 8), (lerp(46, 40, v), lerp(6, -44, v)))), chop=0.0 if T > 29.33 else 1.0, bc='ngai' if T < 29.7 else 'to_mo', look=(0, .8 if T > 29.5 else 0))
        if T > 29.75:                                                                             # cả nhóm từ từ quay lên nhìn DJ, đứng hình
            v = ease((T - 29.75) / .25)
            for q, lx in (('G', .5), ('N', -.3), ('M', -.6)): st[q].update(p=D.tron(D.tao_dang(1, b, 0 if q == 'G' else (1 if q == 'N' else 2)), D.P(), v), bc='to_mo', look=(lx, -1.3))
            R.update(p=D.tron(D.tao_dang(1, b, 3), D.P(), v), bc='to_mo', look=(0, -1.2))
        if T > 31:                                                                                # rồi cười, nhảy tiếp
            for q in 'GNM': st[q].update(p=D.nhun(b, 1.0, 1 if q == 'N' else 0), bc='cuoi' if T < 33.2 else 'hoang', look=(0, 0) if T < 32.4 else (1 if q == 'G' else -1, -.5))
            C.update(p=D.P(dy=4 * D.dap(b), rot=.05 * D.ben(b), tay=((-46, 8), (44, -40 + 8 * D.dap(b)))), bc='vui')
            R.update(p=D.nhun(b, .8), bc='cuoi', look=(0, 0))
            if T > 32.2: R.update(p=D.tron(D.nhun(b, .8), D.dam(b, 67, 2.7, 2.4), ease((T - 32.2) / .3)), bc='tu_hao')
    if 10.9 <= T < 20 or 28 <= T < 29.2: C.update(bc='to_mo', chop=1.0)                             # ngủ há miệng
    # phụ kiện: ai đang đội gì; đang bay thì vẽ rời
    roi = []; bang = CHU_PK[ph]
    if bay_:
        N['p']['sq'] = min(N['p']['sq'], .97)                                                         # giữ dáng tròn, khỏi lẫn với Hạt Gạo khi văng khăn
        i0 = [t for t, _ in BAY].index(bay_[0]); truoc = CHU_PK[i0 % 4 if i0 < 4 else 0]; sau = CHU_PK[(i0 + 1) % 4] if i0 < 3 else (CHU_PK[0] if i0 == 3 else CHU_PK[1]); tre = .06
        if T - bay_[0] < tre: bang = truoc
        else:
            bang = {}; u = (T - bay_[0] - tre) / (bay_[1] - bay_[0] - tre)
            for n_, ten in enumerate(('non', 'khan', 'kinh', 'chuong')):
                a, z = truoc[ten], sau[ten]; (pa, ka), (pz, kz) = D.cho_pk(LO[a], ten), D.cho_pk(LO[z], ten); A = st[a]; Z = st[z]; Xa, Ya, sa = VT[a]; Xz, Yz, sz = VT[z]; pd = D.P(sq=.8, dy=16)
                x0, y0 = D.diem(LO[a], Xa, Ya, sa, D.P(), pa); x1, y1 = D.diem(LO[z], Xz, Yz, sz, pd, pz); w = ease(u); cao = (590 if bay_[1] - bay_[0] > 1.5 else 480) + 60 * (n_ % 2)
                roi.append((ten, lerp(x0, x1, w) + 60 * math.sin(math.pi * u) * (-1) ** n_, lerp(y0, y1, w) - cao * 4 * u * (1 - u), lerp(ka * sa, kz * sz, w) / 100, 2 * math.pi * (1 if n_ % 2 else -1) * (1 if bay_[1] - bay_[0] < 1.5 else 2) * w))
    for ten, q in bang.items(): st[q]['pk'] += (ten,)
    if T >= 29.33 and T < 33.5 and 'kinh' in C['pk']: C['pk'] = ('kinh_tran',)
    return st, roi


# ---------------------------------------------------------------- đèn
def den(T):
    b = T / PH; o = int(T // 2); d = D.dap(b, 2.5); cap = [(HONG, XANH), (VANG_, LAM), (XANH, HONG), (LAM, VANG_)]; A, B = cap[(o * 3) % 4]
    def tia(m, rong=.10, q=1.0): return [(x, (.55 - .22 * i) * 1.0 + .20 * math.sin(b * math.pi / 2 + i * .9) * q, rong, A if (i + int(b)) % 2 else B, m * (.72 + .28 * d)) for i, x in enumerate((90, 270, 450, 630, 810, 990))]
    e = dict(nen=NEP, tia=tia(.95), vung=[(300 + 40 * math.sin(b), 1570, 330, 130, A, .55), (800, 1570, 330, 130, B, .55)], chop=.10 * d, vien=(A, B), led=A, bong=lambda n: 1.0 if (n + int(b * 2)) % 3 else .25)
    if T < 2: e['nen'] = (.8, .7, .85)
    if 4 <= T < 12:
        x = {2: 238, 3: 676, 4: 856, 5: 540}[o]; y = 1640 if o < 5 else 1100; e['vung'] = [(x, y, 260, 105, VANG_, 1.0), (x, y - 180, 260, 330, A, .28)]; e['nen'] = (.58, .46, .58)
        e['tia'] = [(q[0], math.atan2(x - q[0], y - 655), .085, q[3], q[4] * .8) if i % 2 == 0 else q for i, q in enumerate(e['tia'])]
    if 12 <= T < 16:
        k = ease((T - 12) / .35); m = (.30, .18, .19); e.update(nen=tuple(lerp(a, z, k) for a, z in zip(NEP, m)), tia=[(540, -.02, .21, (1, .93, .82), .85 * k)], vung=[(520, 1560, 240, 95, (1, .93, .85), 1.05 * k)], chop=0, vien=((.95, .55, .4), (1, .75, .45)), led=(.9, .4, .3), bong=lambda n: .3, am=(.92, .84, .84))
        if T > 14: v = ease((T - 14) / .3); e['tia'].append((270, -.04, .15, (.55, .85, 1), .75 * v)); e['vung'].append((238, 1656, 190, 80, (.6, .88, 1), 1.0 * v)); e['am'] = (.97, .93, .95)
    elif 16 <= T < 20:
        v = (T - 16) / 3.25
        if T < 19.25: e['nen'] = tuple(.34 + .34 * v * q for q in (1, .8, 1)); e['tia'] = tia(.35 + .6 * v, .10, 1 + v); e['vung'] = [(548, 1560, 300, 110, VANG_, .75), (400, 1650, 460, 110, HONG, .3)]; e['chop'] = .10 * v * d
        else: e.update(nen=(.26, .15, .17), tia=[(540, .01, .20, (.7, .85, 1), .9)], vung=[(520, 1580, 300, 105, (.6, .85, 1), 1.1)], chop=0, vien=((1, .4, .8), (.4, .7, 1)), bong=lambda n: .2)
    elif 20 <= T < 22 or T >= 33.5:
        k = T - (20 if T < 22 else 33.5); e['chop'] = .46 * math.exp(-k * 6); e['nen'] = (.9, .8, 1.0); e['vung'] = [(548, 1560, 520 + 300 * k, 170, VANG_, .7 * math.exp(-k * 1.2))]; e.update(vien=(HONG, XANH), led=VANG_, tia=tia(1.05, .11, 1.6)); e['mau_chop'] = (120, 190, 230)
    elif 22 <= T < 28:
        bb = (T - 22) % 2 / PH; f = math.exp(-abs(bb - 2) * 5) * (bb >= 2); e.update(nen=(.84, .72, .9), chop=.13 * d * (bb < 2) +   .30 * f, tia=tia(.92, .11, 1.8)); e['mau_chop'] = (110, 160, 210); e['vung'] += [(548, 1550, 420, 130, VANG_, .5 * f + .25)]
    elif 28 <= T: k = math.exp(-(T - 28) * 2.2); e.update(chop=.34 * math.exp(-(T - 28) * 6), nen=tuple(lerp(a, z, k) for a, z in zip((.55, .44, .56), (.9, .8, 1))), tia=tia(.55 + .5 * k, .10, .6)); e['vung'] = [(548, 1580, 520, 140, VANG_, .7)] if T < 29.2 else [(540, 1080, 300, 260, (.75, .9, 1), .9), (548, 1580, 420, 120, VANG_, .45)]
    return e


# ---------------------------------------------------------------- máy quay (cắt cảnh ở đầu ô nhịp)
R0 = [((540, 1240), (540, 1120), 1.13)]
def cam_(T):
    M = lambda *m: BC.may(T, list(m)); g, b = T / PH, None
    if T < 4: c = M((2.0, (540, 1225), (540, 1090), 1.06), (4.0, (530, 1300), (540, 1150), 1.20))
    elif T < 6: c = M((4, (300, 1475), (540, 1160), 1.72), (6, (290, 1465), (540, 1160), 1.88))
    elif T < 8: c = M((6, (690, 1470), (540, 1170), 1.72), (8, (690, 1462), (540, 1170), 1.86))
    elif T < 10: c = M((8, (820, 1455), (540, 1170), 1.74), (10, (825, 1448), (540, 1170), 1.90))
    elif T < 12: c = M((10, (540, 1000), (540, 1010), 1.72), (11.3, (540, 975), (540, 1010), 1.95), (12, (540, 965), (540, 1010), 2.15))
    elif T < 14: c = M((12, (530, 1320), (540, 1130), 1.16), (12.7, (500, 1290), (540, 1130), 1.46), (14, (495, 1285), (540, 1130), 1.54))
    elif T < 16: c = M((14, (395, 1400), (540, 1130), 1.46), (15, (385, 1405), (540, 1130), 1.56), (16, (385, 1405), (540, 1130), 1.58))
    elif T < 18: c = M((16, (540, 1330), (540, 1130), 1.16), (18, (535, 1315), (540, 1130), 1.24))
    elif T < 19.25: c = M((18, (535, 1315), (540, 1130), 1.24), (19.25, (490, 1320), (540, 1130), 1.55))
    elif T < 20: c = M((19.25, (375, 1385), (540, 1120), 1.72), (20, (372, 1380), (540, 1120), 1.86))
    elif T < 22 or T >= 33.5: k = T - (20 if T < 22 else 33.5); c = BC.may(k, [(0, (540, 1290), (540, 1150), 1.14), (.45, (540, 1130), (540, 1100), 1.07), (1.2, (540, 1110), (540, 1100), 1.10), (2, (540, 1260), (540, 1140), 1.12)])
    elif T < 24: c = M((22, (540, 1265), (540, 1140), 1.10), (24, (540, 1255), (540, 1140), 1.14))
    elif T < 26: c = M((24, (500, 1270), (540, 1140), 1.16), (26, (580, 1265), (540, 1140), 1.16))
    elif T < 28: c = M((26, (540, 1270), (540, 1140), 1.10), (28, (540, 1255), (540, 1140), 1.20))
    elif T < 31: c = M((28, (540, 1260), (540, 1140), 1.16), (29.1, (540, 1240), (540, 1140), 1.12), (29.4, (540, 1010), (540, 1050), 1.62), (31, (540, 1000), (540, 1050), 1.76))
    else: c = M((31, (540, 1250), (540, 1130), 1.10), (33.5, (535, 1290), (540, 1150), 1.20))
    c = dict(c); nhip = (2 <= T < 11.5) or (22 <= T < 28) or (31 <= T < 33.4); c['zoom'] = max(1.0, c['zoom'] * (1 + (.022 * D.dap(T / PH, 3) if nhip else 0)))
    r = (0.0, 0.0)
    for t0, m in ((20.0, 40), (23, 20), (25, 20), (27, 22), (33.5, 40), (15.5, 4)):
        q = BC.rung(T, t0, m, .75 if m > 30 else .4); r = (r[0] + q[0], r[1] + q[1])
    if 19.6 < T < 20: r = (2.5 * math.sin(T * 90), 2 * math.cos(T * 77))
    c['rung'] = (c['rung'][0] + r[0], c['rung'][1] + r[1]); Z, (cx, cy) = c['zoom'], c['tam_zoom']
    hut = H - ((H - cy) * Z + cy + c['rung'][1]); c['rung'] = (c['rung'][0], c['rung'][1] + max(0, hut))
    tr = -158 - ((-cx - c['rung'][0]) / Z + c['may_x'] + cx); ph = (W - cx - c['rung'][0]) / Z + c['may_x'] + cx - 1238; c['may_x'] += max(0, tr) - max(0, ph); return c


# ---------------------------------------------------------------- chữ (Việt + phụ đề Anh nhỏ)
def _hop(c, vi, en, size):
    c.select_font_face('Montserrat', 0, 1); c.set_font_size(size); ls = vi.split('\n'); w1 = [c.text_extents(l)[4] for l in ls]; e = size * .56; c.select_font_face('Montserrat', 0, 0); c.set_font_size(e); w2 = c.text_extents(en)[4] if en else 0; lh = size * 1.25
    return ls, w1, e, w2, lh, max(w1 + [w2]) + 76, lh * len(ls) + (e * 1.5 if en else 0) + 40
def _viet(c, ls, w1, en, e, w2, lh, size, h, a=1.0):
    y = -h / 2 + 20
    for l, w in zip(ls, w1): y += lh; c.select_font_face('Montserrat', 0, 1); c.set_font_size(size); c.move_to(-w / 2, y - size * .28); c.set_source_rgba(.27, .13, .09, a); c.show_text(l)
    if en: c.select_font_face('Montserrat', 0, 0); c.set_font_size(e); c.move_to(-w2 / 2, y + e * 1.05); c.set_source_rgba(.45, .27, .45, a); c.show_text(en)
def cap(c, vi, en, T, t0, t1, y=400, size=58):
    if not t0 <= T <= t1 + .2: return
    s = max(.02, back((T - t0) / .28, 1.7)); a = 1 - ease((T - t1) / .2); ls, w1, e, w2, lh, w, h = _hop(c, vi, en, size); c.save(); c.translate(510, y); c.scale(s, s); c.rotate(-.012)
    rrect(c, -w / 2 + 6, -h / 2 + 10, w, h, 34); c.set_source_rgba(.08, .02, .15, .35 * a); c.fill(); rrect(c, -w / 2, -h / 2, w, h, 34); c.set_source_rgba(1, .985, .94, .97 * a); c.fill_preserve(); c.set_source_rgba(*rgb('#ff8a3c', a)); c.set_line_width(6); c.stroke()
    if T - t0 > .28 and a > .5: ghi_hop_chu(c, -w / 2, -h / 2, w / 2, h / 2, vi, '#45211a', '#fffbf0', 'caption_pop')
    _viet(c, ls, w1, en, e, w2, lh, size, h, a); c.restore()
def thoai(c, vi, en, x, y, dx, dy, T, t0, t1, size=54):
    if not t0 <= T <= t1: return
    s = max(.02, back((T - t0) / .22, 1.6)); ls, w1, e, w2, lh, w, h = _hop(c, vi, en, size); c.save(); c.translate(x, y); c.scale(s, s); dx, dy = dx - x, dy - y; ax = max(-w / 2 + 70, min(w / 2 - 70, dx)); hy = h / 2 - 4; L = min(1.0, 120 / max(1.0, math.hypot(dx - ax, dy - hy))); tx, ty = ax + (dx - ax) * L, hy + (dy - hy) * L
    def duoi(): c.move_to(ax - 26, hy); c.curve_to(ax - 14, hy + 26, tx - 6, ty - 16, tx, ty); c.curve_to(tx + 4, ty - 22, ax + 22, hy + 22, ax + 28, hy)
    duoi(); c.set_source_rgba(.35, .12, .25, 1); c.set_line_width(10); c.set_line_join(1); c.stroke(); rrect(c, -w / 2, -h / 2, w, h, 34); c.set_source_rgba(1, .99, .95, 1); c.fill_preserve(); c.set_source_rgba(.35, .12, .25, 1); c.set_line_width(5); c.stroke(); duoi(); c.close_path(); c.set_source_rgba(1, .99, .95, 1); c.fill()
    if T - t0 > .22: ghi_hop_chu(c, -w / 2, -h / 2, w / 2, h / 2, vi, '#45211a', '#fffbf0', 'bong_thoai')
    _viet(c, ls, w1, en, e, w2, lh, size, h); c.restore()
BUOC = [('LẮC', 'SHAKE', '#d6247f', '#ffffff'), ('LẮC', 'SHAKE', '#0b6bcb', '#ffffff'), ('DẬM', 'STOMP', '#ffb020', '#3a1048'), ('BAY!', 'FLY!', '#7a35f0', '#ffffff')]
def the_buoc(c, moc, T, y=332, a=1.0):
    """Bốn thẻ bước nhảy; moc: [giây bật sáng của từng thẻ]. Thẻ đang tới thì phóng to, sáng màu.
    Cả bốn thẻ (kể cả lúc phóng to) nằm trong x 43..940: không lấn cột nút bên phải của Shorts."""
    hien = max([i for i, m in enumerate(moc) if T >= m], default=-1)
    for i in [q for q in range(4) if q != hien] + ([hien] if hien >= 0 else []):
        vi, en, m, mc = BUOC[i]; k = T - moc[i]; on = i == hien; s = 1 + (.15 + .12 * math.exp(-max(0, k) * 9)) * on; x = 160 + i * 215; c.save(); c.translate(x, y); c.scale(s, s); r_ = rgb(m) if on else rgb('#2a1a55'); mc = mc if on else '#ffffff'; al = a if on else .82 * a
        rrect(c, -92, -62, 184, 124, 28); c.set_source_rgba(*r_[:3], (1 if on else .88) * a); c.fill_preserve(); c.set_source_rgba(1, 1, 1, (1 if on else .45) * a); c.set_line_width(6 if on else 3.5); c.stroke()
        c.select_font_face('Montserrat', 0, 1); c.set_source_rgba(*rgb(mc)[:3], al)
        c.set_font_size(58); w = c.text_extents(vi)[4]; c.move_to(-w / 2, 8); c.show_text(vi); c.set_font_size(26); w = c.text_extents(en)[4]; c.move_to(-w / 2, 48); c.show_text(en)
        ghi_hop_chu(c, -92, -62, 92, 62, vi, mc, m if on else '#2a1a55', 'the_buoc'); c.restore()


# ---------------------------------------------------------------- vẽ khung
def ve(T, chu, cam=None):
    st, roi = S(T); cam = cam or cam_(T); de = den(T); sk = SK(); b = T / PH; fr = min(int(T * 30), len(EQ) - 1) if EQ is not None else 0; eq = EQ[fr] if EQ is not None else [.5 + .4 * math.sin(i + b * 6) for i in range(12)]
    nap = 0 if 12 <= T < 16 or 19.25 <= T < 20 else D.dap(b, 4)
    def mot(c, q, guong=False):
        s = st[q]
        if guong: c.save(); c.translate(0, 2 * s['y']); c.scale(1, -1)
        D.ve(c, LO[q], s['x'], s['y'], s['s'], s['p'], s['bc'], s['look'], s['chop'], s['pk'], T, s['ng'], mat=not guong)
        if guong: c.restore()
    def nv(c, guong):
        if 20 <= T < 21 or T >= 33.5 or (22 <= T < 28 and (T - 22) % 2 >= 1): _song_dam(c, T, guong)
        for q in 'TNMG': mot(c, q, guong)
        if not guong:
            if 8 <= T < 10: _bui_nuoc(c, T, st['M'])
            if st['T']['bc'] == 'lo':
                for i in range(2): u = (T * .9 + .5 * i) % 1; x, y = D.diem('trau', st['T']['x'], st['T']['y'], st['T']['s'], st['T']['p'], (-50 if i else 50, -112 + 52 * u)); mo_hoi(c, x, y, 13, min(1, 3 * (1 - u)))
            for ten, x, y, k, r in roi: D.ve_pk_roi(c, ten, x, y, k, r, T)
    def dong(c):
        pass
    def sau(c):
        mot(c, 'C'); sk.ban_dj(c, T, 0 if 12 <= T < 20 else T * .25)
        if T < 29.2 and not (20 <= T < 22): _bong_ngu(c, st['C'], T); zzz(c, st['C']['x'] + 74, st['C']['y'] - 190, T, .95)
    def truoc(c):
        for t0, n, sp, d in ((20.0, 46, 1000, 2.2), (33.5, 46, 1000, 2.2), (23, 26, 850, 1.5), (25, 26, 850, 1.5), (27, 26, 850, 1.5), (28.0, 44, 950, 2.6)):
            for j, x0 in enumerate((30, 1050)): confetti(c, T, t0, x0, 1330, n, sp, int(t0) * 2 + j, d)
        confetti(c, T, 28.05, 540, 470, 50, 700, 33, 2.6)
    bong = []
    for q in 'GNMT': s = st[q]; k = max(.25, 1 - s['p']['h'] / 330); r = (62 if q != 'T' else 92) * s['s'] / 100 * k; bong.append((s['x'] + s['p']['dx'], s['y'] + 3, r, r * .19, .75 * k))
    nay = 0 if 12 <= T < 14 or 19.25 <= T < 20 else 1; bb = (T - 22) % 2 / PH
    def nhay(i):
        if 22 <= T < 28 and bb >= 2: u = (bb - 2) / 2; return 74 * 4 * u * (1 - u)
        if 20 <= T < 22 or T >= 33.5: u = min(1, (T - (20 if T < 22 else 33.5)) / 2); return 120 * 4 * u * (1 - u)
        return 24 * abs(math.sin(math.pi * (b + .5 * (i % 2)))) * nay
    tay = 1.0 if not (12 <= T < 14) else .0
    return sk, cam, st, ve_chu_len(sk.ve(T, cam, nv, de, dong, truoc, eq, nap, bong, dict(nay=nhay, tay=tay), sau), lambda c: chu(c, cam, st))


def _song_dam(c, T, guong):
    """Vòng chấn động + bụi vàng toả trên sàn từ chân Trâu."""
    if guong: return
    t0 = max(t for t in T_DAM if t <= T); k = T - t0; X, Y, s = VT['T']; X -= 62
    for i in range(3):
        u = (k - .07 * i) / .8
        if 0 < u < 1: r = 60 + 640 * (1 - (1 - u) ** 2); _el(c, X + 20, Y + 18, r, r * .19); c.set_source_rgba(1, .92, .6, .9 * (1 - u) ** 1.4); c.set_line_width(16 * (1 - u) + 2); c.stroke()
    for i in range(18):
        a = i / 18 * 2 * math.pi; u = k / .75
        if u < 1: r = 60 + (330 + 60 * (i % 3)) * (1 - (1 - u) ** 2.4); q = 34 * (1 - .4 * u) * (.7 + .3 * math.sin(i * 2.1)); _el(c, X + r * math.cos(a), Y + 14 + r * .2 * math.sin(a) - 90 * u * (1 - u) * 2, q, q * .8); c.set_source_rgba(1, .87, .72, .55 * (1 - u)); c.fill()


def _bui_nuoc(c, T, s):
    """Giọt nước văng xoắn quanh Giọt Mưa đang xoay."""
    k = s['s'] / 100
    for i in range(26):
        u = ((T * 1.5 + i / 26) % 1); a = i * 2.4 + T * math.pi * 2; r = (44 + 118 * u) * k; x = s['x'] + r * math.cos(a); y = s['y'] - (92 + 26 * math.sin(i)) * k + r * .28 * math.sin(a) + 150 * u * u * k * .6
        _el(c, x, y, 7.5 * (1 - .6 * u) * k, 7.5 * (1 - .6 * u) * k); c.set_source_rgba(.62, .9, 1, .95 * (1 - u)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .9 * (1 - u)); c.set_line_width(2.5); c.stroke()


def _bong_ngu(c, s, T):
    """Bong bóng mũi phồng xẹp của DJ ngủ gật; vỡ lúc tỉnh (29,2 s)."""
    if T < 10.3: return
    u = .5 + .5 * math.sin(T * math.pi); k = s['s'] / 100; r = (9 + 17 * u) * k; x, y = D.diem('caphe', s['x'], s['y'], s['s'], s['p'], (7, 3)); x += r * .75; y += r * .62
    _el(c, x, y, r, r); c.set_source_rgba(.72, .93, 1, .62); c.fill_preserve(); c.set_source_rgba(.25, .45, .7, .95); c.set_line_width(3); c.stroke(); _el(c, x - r * .35, y - r * .38, r * .22, r * .28); c.set_source_rgba(1, 1, 1, .95); c.fill()


def _dau(cam, st, q, len_=0):
    p = {'G': (0, -112), 'N': (0, -52), 'M': (0, -80), 'T': (0, -150), 'C': (0, -80)}[q]; s = st[q]; x, y = D.diem(LO[q], s['x'], s['y'], s['s'], s['p'], p); x, y, _ = SKD.SanKhau.pr(cam, x, y); return x, y - len_


def chu(c, cam, st, T):
    cap(c, 'Tối nay cả nhóm\nđi tiệc âm nhạc!', 'Party night!', T, 2.12, 3.85)
    for t0, tx, en, x, bg in ((4.02, 'LẮC NÓN!', '', 510, '#ff9f43'), (6.02, 'DẺO QUẸO!', '', 625, '#ff5fa8'), (8.02, 'XOAY TÍT!', '', 510, '#3aa9ff')): pop_text(c, tx, x, 400 if x == 510 else 330, T, t0, .86 if t0 < 5 else 1.4, 84, stroke='#5a1f4a', bg=bg)
    pop_text(c, 'DJ…', 300, 400, T, 10.05, .62, 88, stroke='#5a1f4a', bg='#8a4dff'); pop_text(c, 'NGỦ GẬT?!', 510, 380, T, 10.95, .85, 86, stroke='#5a1f4a', bg='#8a4dff')
    x, y = _dau(cam, st, 'T', -150); thoai(c, 'Tui… đâu có\nbiết nhảy…', "I can't dance…", 285, 640, x - 120, y, T, 12.4, 13.95, 56)
    x, y = _dau(cam, st, 'G', 10); thoai(c, 'Để tui! Để tui!\nTui chỉ cho!', 'Let me show you!', 290, 770, x, y, T, 14.02, 14.97, 54)
    if 15.0 <= T < 16: the_buoc(c, [15.0, 15.25, 15.5, 99], T, y=236)
    if 16 <= T < 19.25: the_buoc(c, [16.0, 17.0, 20.0, 99], T)
    pop_text(c, 'Ủa…?', 215, 700, T, 19.34, .42, 88, stroke='#5a1f4a', bg='#9ad0ff')
    for t0 in (20.0, 33.5): pop_text(c, 'DẬM!!!', 510, 400, T, t0 + .02, .60, 158, stroke='#7a1c10', bg='#ffb52e')
    pop_text(c, 'TRỜI ĐẤT ƠI!', 510, 380, T, 20.72, .9, 104, stroke='#5a1f4a')
    if 22 <= T < 28:
        i = int((T - 22) // 2); t = 22 + 2 * i; the_buoc(c, [t, t + .5, t + 1.0, t + 1.5], T)
        s = max(.02, back((T - 22) / .3, 1.8)) * (1 + .03 * D.dap(T / PH, 3)); c.save(); c.translate(510, 226); c.scale(s, s); c.select_font_face('Montserrat', 0, 1); c.set_font_size(56); tx = 'ĐIỆU NHẢY TRÂU DẬM'; w = c.text_extents(tx)[4]; c.move_to(-w / 2, 0); c.text_path(tx); c.set_line_join(1); c.set_source_rgba(.28, .05, .3, 1); c.set_line_width(15); c.stroke_preserve(); c.set_source_rgba(1, .87, .32, 1); c.fill(); ghi_hop_chu(c, -w / 2 - 6, -58, w / 2 + 6, 16, tx, '#ffde52', '#470d4d', 'pop_text'); c.restore()
    cap(c, 'Không biết nhảy…\nmà nhảy hay nhất!', "Can't dance? Best dancer!", T, 28.05, 29.1)
    x, y = _dau(cam, st, 'C', 10); thoai(c, 'Ủa… tiệc bắt đầu\nchưa vậy?', 'Did the party start yet?', 480, 470, x, y, T, 29.45, 30.98, 58)
    cap(c, 'Nón lá hợp với ai nhất?\nTheo dõi để xem tập sau!', 'Who wore the hat best?', T, 31.05, 33.25, size=54)


def _vach_tua(c, t):
    c.set_source_rgba(1, 1, 1, .26)
    for i in range(10): c.rectangle(0, (i * 210 + t * 2900) % 1920, 1080, 5 + 7 * (i % 3)); c.fill()


def canh(c, t, dur):
    """Một cảnh liền 34 s, cắt máy theo ô nhịp."""
    if t < 1.36:                                                    # móc câu: nối thẳng khung cuối (0,5 s sau cú dậm)
        T = 20.5 + t * .62
        def ch(c, cam, st):
            cap(c, 'Một cú dậm…\ncả nhóm BAY?!', 'One stomp… we all FLY?!', t + 1, .6, 2.2, 390, 64)
        return ve(T, ch)[3]
    if t < 2.0:                                                     # tua lại: 3 cảnh, cân độ sáng gần nhau (tránh chớp dày)
        i = min(2, int((t - 1.36) / .2134)); q = (t - 1.36 - i * .2134) / .2134; T = (25.9, 9.4, 3.4)[i] - .35 * q
        def ch(c, cam, st): _vach_tua(c, t); pop_text(c, 'TUA LẠI…', 510, 330, t, 1.36, .5, 88, stroke='#12305a', bg='#2f7fd6')
        img = ve(T, ch)[3].astype(np.float32); img = np.clip(img * np.clip(96 / max(1.0, float(img[::8, ::8].mean())), .7, 1.25), 0, 255).astype(np.uint8)
        return np.dstack([np.roll(img[:, :, 0], 9, 1), img[:, :, 1], np.roll(img[:, :, 2], -9, 1)])
    return ve(t, lambda c, cam, st: chu(c, cam, st, t))[3]


SCENES = [(canh, 34.0)]
MOOD = 'vui'; BPM = 120
