"""Thử nghiệm buổi học 20/12 – biến thể Noel của chữ ký nhạc Hạt Gạo (không đổi giai điệu lõi).
Ý: giữ lõi 7 nốt Sol–Đô–Rê↗Sol–Mi–Rê–Sol (nhận diện), chỉ đổi "áo" theo dịp: chuông xe trượt lắc theo móc đơn
+ chuông ngân (glockenspiel) nhân đôi nốt đỉnh Sol6. Thêm 'chu_ky_hut': ở cú gag hát 3 nốt rồi đàn bầu trượt lên
và tắt cụt bằng tiếng chuông rơi lạch cạch (thay "tưng") – khoảnh khắc âm thanh đáng nhớ.
Chạy: python3 -I chu_ky_noel.py <thư_mục_có_nhac_hatgao.py> <ra.wav>"""
import sys, importlib.util, numpy as np, wave
spec = importlib.util.spec_from_file_location('NH', sys.argv[1] + '/nhac_hatgao.py'); NH = importlib.util.module_from_spec(spec); spec.loader.exec_module(NH)
SR = NH.SR; rng = np.random.default_rng(12)

def chuong_lac(d=0.12, amp=0.32):
    """Chuông xe trượt: nhiều quả chuông nhỏ lệch tần (4,2–7,8 kHz) va nhau, tắt nhanh."""
    t = NH._t(d); s = np.zeros_like(t)
    for f in rng.uniform(4200, 7800, 6):
        t0 = rng.uniform(0, 0.02); m = t >= t0
        s[m] += np.sin(2 * np.pi * f * (t[m] - t0)) * np.exp(-(t[m] - t0) * 45)
    return amp * s / 6

def chuong_ngan(m, d=0.9, amp=0.12):
    """Glockenspiel: hoạ âm không điều hoà 1 : 2,76 : 5,4, tắt chậm."""
    t = NH._t(d); f = NH.mf(m)
    return amp * (np.sin(2*np.pi*f*t) + 0.4*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*6) + 0.2*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*12)) * np.exp(-t*3.5) * (1-np.exp(-t*3000))

def chuong_roi():
    """Chuông rơi lạch cạch: 4 cú va thưa dần, nhỏ dần (như quả chuông rơi xuống sàn)."""
    o = np.zeros(int(0.9 * SR)); t = 0.0
    for k, gap in enumerate([0.0, 0.22, 0.16, 0.11]):
        t += gap; s = chuong_lac(0.15, 0.35 * 0.6 ** k); i = int(t * SR); o[i:i+len(s)] += s[:len(o)-i]
    return o

def chu_ky_noel(G, t0):
    G.them(NH.dan_bau(NH.CHU_KY, 0.36), t0); G.them(NH.bass(43, 1.9, 0.2), t0)
    for q in range(8): G.them(chuong_lac(), t0 + q * NH.D8)      # lắc theo móc đơn 0,25 s
    G.them(chuong_ngan(91), t0 + 0.7)                              # nhân đôi nốt đỉnh Sol6 lúc ngân
    G.them(NH.song_lang(0.4), t0 + 1.35)

def chu_ky_hut(G, t0):
    G.them(NH.dan_bau(NH.CHU_KY[:3] + [(79, 0.25, 'luyen_len')], 0.36), t0)   # hụt: vuốt lên nhưng không tới đỉnh trọn
    G.them(chuong_roi(), t0 + 0.95)

if __name__ == '__main__':
    dur = 8.0; G = NH._Ghep(dur)
    chu_ky_noel(G, 0.2); chu_ky_hut(G, 3.0); chu_ky_noel(G, 5.4)
    o = G.o / (np.max(np.abs(G.o)) + 1e-9) * 0.8
    with wave.open(sys.argv[2], 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype(np.int16).tobytes())
    print('ok', len(o) / SR)
