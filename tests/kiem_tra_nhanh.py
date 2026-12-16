"""Kiểm tra nhanh bộ công cụ trước khi gộp vào nhánh main.

Chạy: python3 tests/kiem_tra_nhanh.py
- Nạp mọi file tập trong engine/ (epNN_*.py), mỗi tập phải có SCENES.
- Vẽ 1 khung ở giữa mỗi cảnh của mọi tập (không render video) để bắt lỗi mã.
- Tạo thử nhạc nền 5 giây và trộn hiệu ứng âm thanh.
- In KẾT QUẢ: ĐẠT hoặc KHÔNG ĐẠT. Thoát mã 1 nếu có lỗi.
"""
import glob, importlib, os, sys, subprocess, tempfile, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, 'skill', 'kenh-zza-shorts', 'engine')
sys.path.insert(0, ENGINE)

loi = []
t0 = time.time()
try:
    from core import frame
except Exception:
    print('Không nạp được core.py'); traceback.print_exc(); sys.exit(1)

for f in sorted(glob.glob(os.path.join(ENGINE, 'ep*.py'))):
    ten = os.path.splitext(os.path.basename(f))[0]
    try:
        mod = importlib.import_module(ten)
        scenes = getattr(mod, 'SCENES')
        assert scenes, 'SCENES rỗng'
        for i, (fn, d) in enumerate(scenes):
            img = frame(fn, d * 0.5, d)
            assert img.shape == (1920, 1080, 3), f'cảnh {i + 1} sai kích thước {img.shape}'
        print(f'  OK  {ten}: {len(scenes)} cảnh')
    except Exception as e:
        loi.append(f'{ten}: {e}')
        print(f'  LỖI {ten}: {e}')
        traceback.print_exc()

with tempfile.TemporaryDirectory() as td:
    wav = os.path.join(td, 'nhac.wav')
    r = subprocess.run([sys.executable, os.path.join(ENGINE, 'music.py'), '5', '1', wav, 'vui'], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(wav):
        loi.append('music.py: ' + r.stderr[-300:])
    else:
        try:
            import sfx
            sfx.mix_into(wav, [(0.5, 'pop'), (1.5, 'boing'), (3.0, 'fanfare')])
            print('  OK  music.py + sfx.py')
        except Exception as e:
            loi.append(f'sfx.py: {e}')

print(f'Thời gian: {time.time() - t0:.1f} giây')
if loi:
    print('KẾT QUẢ: KHÔNG ĐẠT')
    for l in loi:
        print(' -', l)
    sys.exit(1)
print('KẾT QUẢ: ĐẠT')
