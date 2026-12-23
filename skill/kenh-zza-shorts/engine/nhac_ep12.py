"""NHẠC TẬP 12 – BÀI 3 "Xe Đẩy Leng Keng" (anh Minh chọn 19:56 ngày 23/12), xếp sẵn theo bảng mốc giây của Tap12_kich_ban.md, dài 31 s.
    python3 nhac_ep12.py ra.wav                     # chỉ nhạc
Trong file tập: import nhac_ep12 as E12, nhac_nhay as NN; m = E12.ban(); m.them('sfx', …, giây); m.them('giong', …, giây); NN.ghi(E12.phoi(m), 'nhac.wav')
Lưới: 120 BPM, 1 phách = 15 khung = 0,5 s, phách 1 rơi đúng giây chẵn.
  0–1,3   trích câu chính, bị cắt ở TUA LẠI        2–10  A câu chính      10–18  B mỏng, chừa chỗ cho lời (Gạo nói ở 10,6)
  18–26   A2 đủ nhạc cụ (ổ bánh đã hiện, cả nhóm ăn)   26–30  K: chữ ký Hạt Gạo 26–28, hợp âm cuối 29,0 đúng lúc vụn bánh phồng lên
  IM: nhạc tắt hẳn 13,7–14,8 và 16,3–16,9 theo kịch bản. Đổi mốc thì sửa IM."""
import sys, numpy as np
import nhac_nhay as N, am_thanh2 as A2, nhac_tap12 as T
DAI, BAT_DAU = 31.0, 2.0; IM = ((13.7, 14.8), (16.3, 16.9)); DINH = 16.9      # DINH: cú vách đổ, cú to nhất


def ban(im=IM):
    A2.RL = np.random.default_rng(1203); g, _ = T.bai3(); SR = N.SR; m = N.Ban(DAI); s = int(BAT_DAU * SR); a = int(16 * SR); c = int(1.3 * SR)
    f = np.ones(c); f[-int(.03 * SR):] = np.linspace(1, 0, int(.03 * SR)); cua = np.ones(m.n); k = int(.03 * SR)
    for x, y in im: i, j = int(x * SR), int(y * SR); cua[i:j] = 0; cua[i - k:i] = np.linspace(1, 0, k)
    for d, x in [(m.k[q], g.k[q]) for q in g.KENH] + [(m.gui, g.gui)]:
        z = min(x.shape[1], m.n - s); d[:, s:s + z] += x[:, :z]; d[:, :c] += x[:, a:a + c] * f; d *= cua
    return m
def phoi(m, **k): return N.phoi_cuoi(m, **({'nin': (DINH,), 'bao': True} | T.PHOI[3] | k))


if __name__ == '__main__': N.ghi(phoi(ban()), sys.argv[1])
