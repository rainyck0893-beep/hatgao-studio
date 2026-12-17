# Buổi học 17/12 – Kiểm duyệt 2: cảnh báo "cảnh gần tĩnh" (tự viết)
# 1) Cắt cảnh bằng điểm scene của ffmpeg (select + showinfo).
# 2) Đếm khung "gần trùng" bằng mpdecimate (so khối 8x8: hi=768, lo=320, frac=0.33).
# 3) Cảnh có tỉ lệ khung gần trùng ≥ 60% và dài ≥ 1 s → cảnh báo gần tĩnh.
# Dùng: python3 canh_gan_tinh.py video.mp4
import subprocess, re, sys
V = sys.argv[1]; NGUONG_CANH = 0.3; NGUONG_GAN_TINH = 0.6
def chay(vf):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', V, '-an', '-vf', vf, '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', V],
                           capture_output=True, text=True).stdout)
# mốc cắt cảnh
cat = [float(m) for m in re.findall(r'pts_time:([\d.]+)', chay(f"select='gt(scene,{NGUONG_CANH})',showinfo"))]
moc = [0.0] + cat + [dur]
# thời điểm các khung mpdecimate GIỮ LẠI (khung khác biệt thật)
giu = [float(m) for m in re.findall(r'pts_time:([\d.]+)', chay('mpdecimate=hi=768:lo=320:frac=0.33,showinfo'))]
fps = 30.0
print(f'thời lượng {dur:.2f}s, cắt cảnh tại {cat}')
for a, b in zip(moc[:-1], moc[1:]):
    tong = max(1, round((b - a) * fps)); n_giu = sum(a <= t < b for t in giu)
    ti_le = 1 - n_giu / tong
    nhan = 'GẦN TĨNH' if ti_le >= NGUONG_GAN_TINH and b - a >= 1 else 'ổn'
    print(f'cảnh {a:5.2f}–{b:5.2f}s: khung gần trùng {ti_le*100:5.1f}% → {nhan}')
