"""Cắt 12 câu cửa miệng từ bản thu của anh Minh, làm bản giọng Hạt Gạo, ghép file nghe thử."""
import numpy as np, wave, json, subprocess, os, sys
SR = 44100
GOC = '/mnt/project-files/hatgao/giong/CuaMieng_ban1_2026-12-22.aac'
RA = '/mnt/project-files/hatgao/giong/cua_mieng'
TMP = '/tmp/cm/tam'
os.makedirs(RA + '/goc', exist_ok=True); os.makedirs(RA + '/hatgao', exist_ok=True); os.makedirs(TMP, exist_ok=True)
CAO_DO = 6  # bán cung, bản mặc định (anh Minh chọn +6 ngày 22/12)

# (tên file, câu, các cụm tiếng [giây], độ tin cậy, ghi chú)
CAU = [
 ('01_ua', 'Ủa?!', [(1.52, 2.08)], 'cao', 'nguyên âm u rõ (dải cao rất thấp), 1 cụm ngắn'),
 ('02_hat_gao_ne', 'Hạt Gạo nè!', [(2.20, 3.02)], 'cao', '3–4 đỉnh, liền ngay sau câu 1'),
 ('03_troi_dat_oi', 'Trời đất ơi!', [(3.36, 4.10)], 'cao', '3 đỉnh'),
 ('04_de_tui', 'Để tui! Để tui!', [(4.56, 5.72)], 'cao', '3 cụm sát nhau, dài 1,2 s'),
 ('05_lan_nay_chac_an', 'Lần này chắc ăn nè!', [(6.08, 7.10)], 'cao', '4–5 đỉnh, dài 1 s'),
 ('06_ui_da', 'Ui da!', [(7.58, 8.02)], 'cao', '2 đỉnh ngắn'),
 ('07_ha_sao_ky_vay', 'Hả?! Sao kỳ vậy?', [(8.40, 8.86), (9.38, 10.12)], 'vừa',
  'gồm 2 cụm cách nhau 0,5 s (Hả?! rồi Sao kỳ vậy?); nếu 2 cụm là 2 câu khác thì các câu sau lệch'),
 ('08_e_cua_tui', 'Ê, của tui mà!', [(10.80, 11.26), (11.34, 11.82), (11.90, 12.38)], 'vừa',
  'gồm 3 cụm: Ê (nguyên âm e) – của tui (u, dải cao rất thấp) – mà (a); khớp nguyên âm'),
 ('09_hihi', 'Hihi', [(12.98, 13.70)], 'vừa', '3–4 đỉnh nhỏ, kiểu cười'),
 ('10_ha_ha_ha', 'Há há há!', [(14.02, 14.66)], 'vừa', '4 đỉnh liền, kiểu cười lớn'),
 ('11_a_a_a', 'Á á á á!', [(15.02, 15.70)], 'cao', 'to nhất file, cao độ ~356 Hz (giọng nói thường ~105 Hz) – đúng tiếng la'),
 ('12_hum', 'Hừm…', [(16.10, 16.58)], 'cao', '1 đỉnh rồi tắt dần'),
]

def ff(*a):
    subprocess.check_call(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *a])

def doc(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768

def ghi(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())

def chuan(x, rms_db=-16.0, dinh_db=-1.0):
    """Chuẩn âm lượng: RMS của nửa khung to nhất về rms_db, đỉnh không quá dinh_db."""
    k = int(0.02 * SR); fr = x[:len(x) // k * k].reshape(-1, k); r = np.sqrt((fr ** 2).mean(1))
    r = np.sort(r)[len(r) // 2:]; rms = np.sqrt((r ** 2).mean()) + 1e-9
    g = 10 ** (rms_db / 20) / rms
    g = min(g, 10 ** (dinh_db / 20) / (np.abs(x).max() + 1e-9))
    return x * g

def lam_mem(x, vao=0.01, ra=0.04):
    a, b = int(vao * SR), int(ra * SR); x = x.copy()
    x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b) ** 2
    return x

# 1) giải mã mono 44,1 kHz, lọc ồn nhẹ cả bản (ước lượng nền ồn tốt hơn khi đủ dài)
ff('-i', GOC, '-ac', '1', '-ar', str(SR), TMP + '/goc.wav')
ff('-i', TMP + '/goc.wav', '-af', 'highpass=f=80,afftdn=nf=-45:nr=8:tn=1', TMP + '/sach.wav')
goc, sach = doc(TMP + '/goc.wav'), doc(TMP + '/sach.wav')
dur = len(goc) / SR

# 2) biên cắt: lùi 0,08 s trước, thêm 0,18 s sau, không vượt giữa khoảng lặng với câu kề
cat = []
for i, (ten, cau, cum, tc, gc) in enumerate(CAU):
    a, b = cum[0][0], cum[-1][1]
    tr = (CAU[i - 1][2][-1][1] + a) / 2 if i else 0
    sa = (b + CAU[i + 1][2][0][0]) / 2 if i < len(CAU) - 1 else dur
    cat.append((round(max(a - 0.08, tr), 3), round(min(b + 0.18, sa), 3)))

meta = {'nguon': 'CuaMieng_ban1_2026-12-22.aac', 'sr': SR, 'cao_do_mac_dinh_ban_cung': CAO_DO,
        'cach_cat': 'cắt theo năng lượng khung 20 ms (dưới -40 dB là lặng), gom cụm theo thứ tự anh Minh đọc; chưa ai nghe kiểm tra',
        'cau': []}
for (ten, cau, cum, tc, gc), (a, b) in zip(CAU, cat):
    x = lam_mem(sach[int(a * SR):int(b * SR)])
    ghi(f'{RA}/goc/{ten}.wav', chuan(x))
    # 3) bản giọng Hạt Gạo: nâng cao độ giữ tốc độ (rubberband), rồi chuẩn âm lượng
    ff('-i', f'{RA}/goc/{ten}.wav', '-af', f'rubberband=pitch={2 ** (CAO_DO / 12):.6f}:pitchq=quality', '-ar', str(SR), TMP + '/p.wav')
    y = chuan(lam_mem(doc(TMP + '/p.wav'), 0.005, 0.03))
    ghi(f'{RA}/hatgao/{ten}.wav', y)
    meta['cau'].append({'ten': ten, 'cau': cau, 'cat_tu': a, 'cat_den': b, 'dai_s': round(b - a, 2),
                        'cum_tieng': [list(c) for c in cum], 'tin_cay': tc, 'ghi_chu': gc})
    print(f'{ten:22s} {a:6.2f}–{b:6.2f}  {b-a:4.2f} s  {tc}')
json.dump(meta, open(RA + '/cat_cau.json', 'w'), ensure_ascii=False, indent=1)

# 4) file nghe thử: 12 câu gốc (cách 1 s) – tiếng "ting" – 12 câu giọng Hạt Gạo (cách 1 s)
def ting():
    t = np.arange(int(0.35 * SR)) / SR
    return 0.3 * np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 9)
lang = np.zeros(SR)
phan = [np.zeros(int(0.5 * SR))]
for ten, *_ in CAU:
    phan += [doc(f'{RA}/goc/{ten}.wav'), lang]
phan += [ting(), np.zeros(int(1.2 * SR))]
for ten, *_ in CAU:
    phan += [doc(f'{RA}/hatgao/{ten}.wav'), lang]
ghi(TMP + '/nghe_thu.wav', np.concatenate(phan))
ff('-i', TMP + '/nghe_thu.wav', '-c:a', 'aac', '-b:a', '160k', '/mnt/project-files/hatgao/giong/NgheThu_CuaMieng_Goc_va_HatGao.m4a')

# 5) so sánh cao độ cho câu 02: +4, +5, +6 (cách 1 s)
phan = [np.zeros(int(0.5 * SR))]
for st in (4, 5, 6):
    ff('-i', f'{RA}/goc/02_hat_gao_ne.wav', '-af', f'rubberband=pitch={2 ** (st / 12):.6f}:pitchq=quality', '-ar', str(SR), TMP + '/p.wav')
    phan += [chuan(lam_mem(doc(TMP + '/p.wav'), 0.005, 0.03)), lang]
ghi(TMP + '/ss.wav', np.concatenate(phan))
ff('-i', TMP + '/ss.wav', '-c:a', 'aac', '-b:a', '160k', '/mnt/project-files/hatgao/giong/NgheThu_CaoDo_4-5-6.m4a')
print('xong')
