"""So các tập cũ giữa hai bản engine: vẽ ra và nghe ra phải GIỐNG HỆT (dùng trước khi gộp vào main).

    git worktree add /tmp/w_main origin/main
    python3 tests/so_tap_cu.py /tmp/w_main/skill/kenh-zza-shorts/engine skill/kenh-zza-shorts/engine [số tiến trình=4] [số khung mỗi cảnh=3]

- Hình: mọi file ep*.py có ở bản cũ, vẽ N khung rải đều mỗi cảnh, so từng điểm ảnh.
- Tiếng: bản trộn am_thanh2 + nhac_hatgao theo khai báo của tập (SU_KIEN, NHAC_CHU_DE…), nhạc nền music.py, và mọi bài bai_*.py có ở bản cũ.
Mỗi việc chạy trong tiến trình riêng nên trạng thái mô-đun không lẫn nhau. In KHÁC kèm sai khác lớn nhất; mã thoát 1 nếu có khác."""
import glob, os, subprocess, sys, tempfile, time
os.environ['OPENBLAS_NUM_THREADS'] = '1'      # nhiều tiến trình cùng dùng BLAS đa luồng thì np.convolve chậm hơn trăm lần


def con(eng, viec, ra, so_khung):
    """Tiến trình con: chạy trong một bản engine, ghi mảng ra file .npz."""
    sys.path.insert(0, eng); os.chdir(eng)
    import importlib, numpy as np
    kq = {}
    loai, ten = viec.split(':')
    m = importlib.import_module(ten) if loai in ('hinh', 'tieng') else None
    if loai == 'hinh':
        from core import frame
        for i, (fn, d) in enumerate(m.SCENES):
            for k in range(so_khung):
                t = d * (k + 0.5) / so_khung
                kq[f'cảnh {i + 1} giây {t:.2f}'] = frame(fn, t, d)
    elif loai == 'tieng':
        import am_thanh2 as A2, nhac_hatgao as NH
        dur = sum(d for _, d in m.SCENES)
        nhac = NH.tao(dur, m.NHAC_CHU_DE, ao=getattr(m, 'AO_NHAC', None)) if getattr(m, 'NHAC_CHU_DE', None) else None
        if nhac is not None:
            kq['nhạc chủ đề'] = nhac
        wav = ra + '.wav'
        A2.tron(wav, dur, getattr(m, 'SU_KIEN', []), lang=getattr(m, 'LANG', ()), nhac=getattr(m, 'NHAC', 0.55), nen=getattr(m, 'NEN', 0.7),
                nhac_mang=nhac, nen_kieu=getattr(m, 'NEN_KIEU', 'cho_noi'))
        kq['bản trộn'] = np.frombuffer(open(wav, 'rb').read()[44:], np.int16); os.remove(wav)
    elif loai == 'mood':
        subprocess.check_call([sys.executable, 'music.py', '20', '5', ra + '.wav', 'vui', '120'], stdout=subprocess.DEVNULL)
        kq['music.py'] = np.frombuffer(open(ra + '.wav', 'rb').read()[44:], np.int16); os.remove(ra + '.wav')
    else:                                    # bài nhạc của tập nhảy: bai_*.py ghi ra wav
        subprocess.check_call([sys.executable, ten + '.py', ra + '.wav'], stdout=subprocess.DEVNULL)
        kq['bài'] = np.frombuffer(open(ra + '.wav', 'rb').read()[44:], np.int16); os.remove(ra + '.wav')
    np.savez(ra, **kq)


def main():
    import ast, numpy as np
    cu, moi = (os.path.abspath(x) for x in sys.argv[1:3])
    P = int(sys.argv[3]) if len(sys.argv) > 3 else 4; so_khung = sys.argv[4] if len(sys.argv) > 4 else '3'
    viec = []
    for f in sorted(glob.glob(os.path.join(cu, 'ep*.py'))):
        ten = os.path.basename(f)[:-3]; viec.append('hinh:' + ten)
        if any(isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SU_KIEN' for n in ast.parse(open(f, encoding='utf-8').read()).body):
            viec.append('tieng:' + ten)
    viec += ['bai:' + os.path.basename(f)[:-3] for f in sorted(glob.glob(os.path.join(cu, 'bai_*.py')))] + ['mood:music']
    t0 = time.time(); khac = []; so = 0
    with tempfile.TemporaryDirectory() as td:
        cho = [(v, i, e) for v in viec for i, e in enumerate((cu, moi))]; chay = []; hong = {}
        while cho or chay:
            while cho and len(chay) < P:
                v, i, e = cho.pop(0); ra = os.path.join(td, f"{v.replace(':', '_')}_{i}")
                chay.append((v, i, subprocess.Popen([sys.executable, os.path.abspath(__file__), '--con', e, v, ra, so_khung], stderr=open(ra + '.loi', 'w'), stdout=subprocess.DEVNULL), ra))
            time.sleep(0.2)
            for x in [x for x in chay if x[2].poll() is not None]:
                chay.remove(x)
                if x[2].returncode:
                    hong[(x[0], x[1])] = open(x[3] + '.loi').read()[-300:]
        for v in viec:
            if (v, 0) in hong or (v, 1) in hong:
                khac.append(v); print(f"  LỖI  {v}: {hong.get((v, 1)) or hong.get((v, 0))}"); continue
            a, b = (np.load(os.path.join(td, f"{v.replace(':', '_')}_{i}.npz")) for i in (0, 1)); xau = []
            for k in a.files:
                so += 1; x, y = a[k], b[k] if k in b.files else None
                if y is None or x.shape != y.shape:
                    xau.append(f'{k}: khác kích thước')
                elif not np.array_equal(x, y):
                    d = np.abs(x.astype(float) - y.astype(float)); xau.append(f'{k}: lớn nhất {d.max():.4g}, {100 * (d > 0).mean():.3f}% số mẫu')
            print(f"  {'KHÁC' if xau else 'GIỐNG'}  {v} ({len(a.files)} mẫu)" + ''.join('\n        ' + q for q in xau))
            khac += [v] * bool(xau)
    print(f'So {so} mẫu trong {len(viec)} việc, {time.time() - t0:.0f} giây. ' + ('KẾT QUẢ: CÓ KHÁC BIỆT ' + ', '.join(khac) if khac else 'KẾT QUẢ: GIỐNG HỆT'))
    sys.exit(bool(khac))


if __name__ == '__main__':
    con(*sys.argv[2:5], int(sys.argv[5])) if sys.argv[1:2] == ['--con'] else main()
