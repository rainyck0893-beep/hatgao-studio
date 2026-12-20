"""Render song song (Duet viết 19/12, Xưởng đưa vào kho 21/12): python3 render_song_song.py <module tập> <ra_khong_tieng.mp4> [số tiến trình=4]
Chia khung cho N tiến trình rồi nối lại: 13 giây 1080p mất khoảng 1,2 phút trên 4 lõi (một tiến trình: khoảng 5 phút).
Video ra KHÔNG có tiếng: ghép âm bằng am_thanh_lop.py. Ghi kèm <ra>_chu.json (ĐX11, hộp chữ) và <ra>_nhip.json (ĐX09)
như make.py để kiem_duyet_tu_dong.py đọc được. Tự xoá các file tạm (.pN.mp4, .pN.json, .txt) sau khi nối."""
import sys, os, subprocess, importlib, json
ENG = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ENG); os.chdir(ENG)
mod_name, out = sys.argv[1].replace('.py', ''), os.path.abspath(sys.argv[2]); P = int(sys.argv[3]) if len(sys.argv) > 3 else 4
if len(sys.argv) > 5:   # con: render khoảng khung [a, b)
    a, b = int(sys.argv[4]), int(sys.argv[5])
    import core
    from core import frame, W, H, FPS
    m = importlib.import_module(mod_name)
    lst = []            # trải mọi cảnh thành danh sách khung (hàm cảnh, giây trong cảnh, độ dài cảnh, giây toàn video)
    t_dau = 0.0
    for fn, d in m.SCENES:
        lst += [(fn, k / FPS, d, t_dau + k / FPS) for k in range(int(round(d * FPS)))]
        t_dau += d
    core.NHAT_KY_CHU = []      # ĐX11: ghi hộp chữ như make.py
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for fn, t, d, tg in lst[a:b]:
        core.T_HIEN_TAI = tg
        p.stdin.write(frame(fn, t, d).tobytes())
    p.stdin.close()
    with open(out + '.json', 'w', encoding='utf-8') as fp:
        json.dump(core.NHAT_KY_CHU, fp, ensure_ascii=False)
    sys.exit(p.wait())
os.makedirs(os.path.dirname(out), exist_ok=True)
if "'" in out:
    sys.exit("đường dẫn ra không được có dấu nháy đơn (danh sách nối của ffmpeg sẽ hỏng)")
m = importlib.import_module(mod_name); from core import FPS
n = sum(int(round(d * FPS)) for _, d in m.SCENES); P = max(1, min(P, n)); step = (n + P - 1) // P
parts = [f'{out}.p{i}.mp4' for i in range(P)]
procs = [subprocess.Popen([sys.executable, __file__, mod_name, parts[i], str(P), str(i * step), str(min(n, (i + 1) * step))]) for i in range(P)]
if not all(p.wait() == 0 for p in procs):
    sys.exit('render lỗi ở một tiến trình con')
open(out + '.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts))
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', out + '.txt', '-c', 'copy', out])
chu = []
for x in parts:
    if os.path.exists(x + '.json'):
        chu += json.load(open(x + '.json', encoding='utf-8'))
goc = os.path.splitext(out)[0]
with open(goc + '_chu.json', 'w', encoding='utf-8') as fp:
    json.dump(chu, fp, ensure_ascii=False)
MOOD_ = getattr(m, 'MOOD', 'em'); BPM = getattr(m, 'BPM', 120 if MOOD_ == 'vui' else None)
with open(goc + '_nhip.json', 'w', encoding='utf-8') as fp:     # ĐX09: cùng dạng make.py
    json.dump({'bpm': BPM, 'canh': [round(sum(d for _, d in m.SCENES[:i]), 3) for i in range(len(m.SCENES))],
               'sfx': [[ev[0], ev[1]] for ev in (getattr(m, 'SFX', None) or [])]}, fp, ensure_ascii=False)
for x in parts:          # dọn file tạm do chính lần chạy này tạo
    for f in (x, x + '.json'):
        if os.path.exists(f):
            os.remove(f)
os.remove(out + '.txt')
print('ok', out)
