# Buổi học 19/12 – Kiểm duyệt 2: đo đồng bộ hiệu ứng âm thanh với khoảnh khắc hình (tự viết)
# 1) Âm: khởi âm (onset) bằng spectral flux trên dải > 1,5 kHz (né trống kick của nhạc nền), khung 1024 mẫu, bước 256 (5,8 ms).
# 2) Hình: "khoảnh khắc va chạm" = đỉnh cục bộ của d(t) = % điểm ảnh đổi giữa 2 khung (ảnh xám 1/4):
#    vật nhanh nhất ngay lúc chạm/bẹp; chỉ lấy đỉnh cao hơn 1,5× trung bình d trong ±0,5 s.
# 3) Mỗi khởi âm ghép với đỉnh hình gần nhất trong ±300 ms. Lệch = âm − hình.
#    Chuẩn ITU-R BT.1359: phát hiện được khi âm SỚM hơn 45 ms hoặc TRỄ hơn 125 ms → ngoài [-45, +125] ms là "LỆCH".
# Dùng: python3 dong_bo_am_hinh.py video.mp4
import subprocess, sys, numpy as np, cv2
V = sys.argv[1]; SR = 22050
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
N, HOP = 1024, 256
win = np.hanning(N); fr = np.fft.rfftfreq(N, 1 / SR); band = fr > 1500
spec = np.array([np.abs(np.fft.rfft(x[i:i + N] * win))[band] for i in range(0, len(x) - N, HOP)])
flux = np.maximum(0, np.diff(np.log1p(spec * 10), axis=0)).sum(1)
thr = np.median(flux) + 4 * np.std(flux)
on = [i for i in range(1, len(flux) - 1) if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]]
t_am = []
for i in on:                                   # gộp khởi âm sát nhau (< 80 ms)
    t = (i + 1) * HOP / SR + N / 2 / SR        # bù tâm cửa sổ FFT (+23 ms)
    if not t_am or t - t_am[-1] > 0.08: t_am.append(t)
cap = cv2.VideoCapture(V); fps = cap.get(cv2.CAP_PROP_FPS) or 30; d = []; prev = None
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), None, fx=0.25, fy=0.25)
    d.append(0 if prev is None else float((cv2.absdiff(g, prev) > 12).mean() * 100)); prev = g
d = np.array(d); r = int(fps / 2)
dinh = [(k - 0.5) / fps for k in range(1, len(d) - 1) if d[k] >= d[k - 1] and d[k] > d[k + 1]
        and d[k] > max(1.5 * d[max(0, k - r):k + r + 1].mean(), 0.05)]
print(f'{len(t_am)} khởi âm, {len(dinh)} đỉnh hình')
lech_ds = []
for t in t_am:
    gan = [h for h in dinh if abs(h - t) <= 0.3]
    if not gan: print(f'  âm {t:6.3f}s: không có khoảnh khắc hình gần → kiểm tra bằng mắt'); continue
    h = min(gan, key=lambda h: abs(h - t)); ms = (t - h) * 1000; lech_ds.append(ms)
    nhan = 'ổn' if -45 <= ms <= 125 else ('LỆCH – âm sớm' if ms < -45 else 'LỆCH – âm trễ')
    print(f'  âm {t:6.3f}s ↔ hình {h:6.3f}s: {ms:+5.0f} ms → {nhan}')
if lech_ds:
    ok = sum(-45 <= m <= 125 for m in lech_ds)
    print(f'Đồng bộ đạt {ok}/{len(lech_ds)} ({ok/len(lech_ds)*100:.0f}%)')
