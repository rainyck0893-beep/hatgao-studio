"""File nghe so sánh bản cũ – bản mới (Lớp âm thanh 23/12). python3 nghe_so_sanh.py <thư mục ra>
Đoạn 1: câu chính bài "Lắc Lư" (Tập 11), cùng nốt, cùng nhịp: nhạc cụ + phối cũ, rồi nhạc cụ + phối mới.
Đoạn 2: cú sóng "ẦM" theo đúng công thức Tập 11 (bum + rơi tõm + chũm chọe), rồi bản nhiều lớp + nhạc nhường chỗ.
Đứng trong engine/: PYTHONPATH=. python3 ../../../thu_nghiem/hoc/nghe_so_sanh.py <thư mục ra>. Không có giọng thật."""
import sys, numpy as np
import nhac_nhay as N, am_thanh2 as A2, nhac_tap11 as T
from bai_hocboi import tom_, song_
SR = N.SR; P = T.P3; CU = {k: getattr(T, k) for k in ('thep', 'day', 'tram', 'moc', 'choi', 'trong_mem')}
MOI = dict(thep=lambda m, d=.9, manh=1.0: N.thep2(m, d, .85 * manh), day=lambda m, d=1.2, toi=5200, tat=2.2, diem=.18, giu=.4985: N.day2(m, d, .6, diem, 'guitar', tat / 2.2) * .62, tram=lambda m, d=.6, tat=3.2: N.tram2(m, d, .7, tat / 2.6),
           moc=lambda m, d=.7: N.moc2(m, d, .75, .5), choi=lambda d=.16: N.choi2(.18, .7), trong_mem=lambda: N.kick2(.7))
def dat(b): [setattr(T, k, v) for k, v in b.items()]
def nhac(b, bc=('A2',)): dat(b); T.RR = np.random.default_rng(1123); N.lam_moi(11); m, _ = T.bai3(bc); dat(CU); return m
def cat(m, t0, t1, dai):
    r = N.Ban(dai); a, b = int(t0 * SR), int(t1 * SR)
    for q in m.k: r.k[q][:, :b - a] = m.k[q][:, a:b]; r.k[q][:, b - a - 900:b - a] *= np.linspace(1, 0, 900)
    r.gui[:, :b - a] = m.gui[:, a:b]; return r
def gag(moi):
    m = cat(nhac(MOI if moi else CU), 4 * P, 12 * P, 7.4); t = 8 * P
    m.them('sfx', song_(3 * P * .995), t - 3 * P, .95 if moi else .62, .3)
    if moi: A2.RL = np.random.default_rng(11); m.them('sfx', A2.l_am(), t, 1.35, 0, .3); m.them('sfx', A2.l_tom(), t + .02, 1.0, .15, .35); m.them('sfx', tom_(1.3, 9, .2), t + .05, .55, -.2, .35); m.them('sfx', N.chum(1.1), t, .30, 0, .3); return N.phoi_cuoi(m, muc=dict(sfx=1.1), phong='san', nin=(t,), bao=True)
    m.them('sfx', N.bum(), t, 1.35); m.them('sfx', tom_(1.3, 9, 1.4), t, 1.0, 0, .35); m.them('trong', N.chum(1.1), t, .30, 0, .3); return T.hoan(m, dict(trong=1, bass=1.0, nhac=1.0, giong=.62, sfx=.60))
def bang_nhau(o):
    import do_loa_dien_thoai as D
    return N.gioi_han(o * 10 ** ((-14 - D.lufs(o)) / 20), -2.2)
if __name__ == '__main__':
    r = sys.argv[1]; F = {'1_LacLu_cu': bang_nhau(T.hoan(nhac(CU), T.BAI[3][1])), '1_LacLu_moi': N.phoi_cuoi(nhac(MOI), phong='san', bao=True), '2_CuAm_cu': bang_nhau(gag(False)), '2_CuAm_moi': gag(True)}
    for k, v in F.items(): N.ghi(v, f'{r}/{k}.wav')
    bip = .10 * np.sin(2 * np.pi * 880 * N.T_(.12)) * np.hanning(int(.12 * SR)); im = np.zeros((2, int(.55 * SR))); kq = []
    for k, v in F.items():
        b = np.zeros((2, int(.8 * SR))); [b.__setitem__((slice(None), slice(int(.2 * i * SR), int(.2 * i * SR) + len(bip))), bip) for i in range(1 if 'cu' == k[-2:] else 2)]; kq += [b, v, im]
    N.ghi(np.concatenate(kq, 1), f'{r}/Nghe_Cu_roi_Moi.wav'); t = 0
    for k, v in zip(('1 cũ', '1 mới', '2 cũ', '2 mới'), F.values()): print(k, 'từ giây', round(t + .8, 1), 'đến', round(t + .8 + v.shape[1] / SR, 1)); t += .8 + v.shape[1] / SR + .55
