"""Tiếng cho so_ep12: chạy lại bai_banhmi của Tập 12 rồi cắt đúng hai đoạn. Có file giọng thật thì KHÔNG đưa file ra lên kho.
  python3 tieng_so_ep12.py 0|1 ra.wav        (1: giai điệu nổi, kèn dày, nền sân vườn có chim và gió)"""
import os, sys, runpy
import numpy as np, scipy.io.wavfile as wf
import nhac_nhay as N, nhac_nen_tap12 as E12
moi, ra = sys.argv[1] == '1', sys.argv[2]; SR = N.SR
if moi:
    ban, phoi = E12.ban, E12.phoi; E12.ban = lambda **k: ban(ro=True, **k); E12.phoi = lambda m, **k: phoi(m, canh='vuon', bao=True, **k)
sys.argv = ['bai_banhmi.py', ra]; runpy.run_path(next(p for p in (os.path.join(q or '.', 'bai_banhmi.py') for q in sys.path) if os.path.exists(p)), run_name='__main__')
x = wf.read(ra)[1]; k = int(.012 * SR); o = []
for a, b in ((0.0, 4.0), (20.0, 28.0)): y = x[int(a * SR):int(b * SR)].astype(float); y[:k] *= np.linspace(0, 1, k)[:, None]; y[-k:] *= np.linspace(1, 0, k)[:, None]; o.append(y)
wf.write(ra, SR, np.concatenate(o).astype(np.int16))
