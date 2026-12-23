"""Âm thanh lớp (ĐX05; Duet viết 19/12, Xưởng chỉnh): python3 am_thanh_lop.py <module tập> <video_khong_tieng.mp4> <ra.mp4> <seed>
File tập khai báo SU_KIEN (âm am_thanh2, giọng riêng dạng 'hihi@nep'), LANG (đoạn tắt nhạc), NHAC_CHU_DE (các đoạn nhạc
chủ đề nhac_hatgao), AO_NHAC (áo nhạc theo dịp 'noel' | 'tet' | 'mua', ĐX12), NHAC (mặc định 0,55), NEN (0,7), PHOI_AM ('day' = bộ phối cuối
cân theo loa điện thoại, bỏ trống = như cũ), NEN_KIEU ('cho_noi' | 'dong_que' | 'mua' | 'bep' | None).
Chuỗi: nhạc (chủ đề, hoặc music.py 'vui' 120 BPM) → trộn nền + tiếng động + giọng → alimiter 0,5 → loudnorm 2 lượt
-14 LUFS → lọc 10 kHz → ghép vào video (giữ nguyên hình)."""
import sys, os, subprocess, json, importlib, shutil, tempfile
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')     # chạy cùng lúc với việc khác: BLAS đa luồng làm nhac_hatgao chậm hơn trăm lần (đo 23/12)
ENG = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ENG); os.chdir(ENG)
mod, vid, out, seed = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), sys.argv[4]
m = importlib.import_module(mod); dur = sum(d for _, d in m.SCENES)
import am_thanh2 as A2
w = tempfile.mkdtemp(prefix='_am_', dir=os.path.dirname(out)) + '/'     # thư mục tạm riêng, tự xoá cuối
nk = getattr(m, 'NEN_KIEU', 'cho_noi'); phoi = getattr(m, 'PHOI_AM', None)     # 'day' = bộ phối cuối cân theo loa điện thoại (23/12)
if getattr(m, 'NHAC_CHU_DE', None):     # nhạc chủ đề Hạt Gạo (nhac_hatgao.py) – dùng từ 20/12
    import nhac_hatgao as NH
    A2.tron(w + 'tron.wav', dur, m.SU_KIEN, lang=getattr(m, 'LANG', ()), nhac=getattr(m, 'NHAC', 0.55),
            nen=getattr(m, 'NEN', 0.7), nhac_mang=NH.tao(dur, m.NHAC_CHU_DE, ao=getattr(m, 'AO_NHAC', None)), nen_kieu=nk, phoi=phoi)
else:
    subprocess.check_call([sys.executable, 'music.py', str(dur), seed, w + 'nhac.wav', 'vui', str(getattr(m, 'BPM', 120))])
    A2.tron(w + 'tron.wav', dur, m.SU_KIEN, w + 'nhac.wav', lang=getattr(m, 'LANG', ()), nhac=getattr(m, 'NHAC', 0.3),
            nen=getattr(m, 'NEN', 1.5), nen_kieu=nk, phoi=phoi)
if phoi == 'day':     # đã đúng -14 LUFS và đỉnh -2,2 dBTP, chỉ ghép
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', w + 'tron.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out])
    shutil.rmtree(w, ignore_errors=True); print('ok', out); sys.exit(0)
# chuẩn hoá: alimiter trước, rồi loudnorm 2 lượt
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', w + 'tron.wav', '-af', 'alimiter=limit=0.5:level=false', w + 'tron_l.wav'])
r = subprocess.run(['ffmpeg', '-i', w + 'tron_l.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
J = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}:"
      f"measured_thresh={J['input_thresh']}:offset={J['target_offset']}:linear=true")
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', w + 'tron_l.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                       '-af', 'lowpass=f=10000,' + af + ',aresample=44100', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                       '-movflags', '+faststart', out])
shutil.rmtree(w, ignore_errors=True)     # dọn thư mục tạm _am_* do chính lần chạy này tạo (góp ý ĐX05)
print('ok', out)
