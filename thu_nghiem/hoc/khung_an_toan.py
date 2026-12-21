"""Sản xuất – kiểm vật/nhân vật có nằm trong VÙNG AN TOÀN Shorts theo mốc máy BC.may, và đề xuất sửa mốc.
Công thức máy (boi_canh.may → khung_may): điểm màn hình = (điểm cảnh − F) × Z + S.
Vùng an toàn 1080×1920: lề trái 40, lề phải 40 (cột nút YouTube x > 930 khi y 1000–1700), trên 160, đáy 330.
Dùng như thư viện: loi(hop_man(F, S, Z, hop)) → danh sách lỗi; sua_moc(F, S, Z, [hop, ...]) → (F', Z') giữ các hộp trong vùng."""
W, H = 1080, 1920
TRAI, PHAI, TREN, DAY = 40, 1040, 160, H - 330
NUT_X, NUT_Y = 930, (1000, 1700)

def chieu(F, S, Z, x, y):
    return (x - F[0]) * Z + S[0], (y - F[1]) * Z + S[1]

def hop_man(F, S, Z, hop):
    x0, y0 = chieu(F, S, Z, hop[0], hop[1]); x1, y1 = chieu(F, S, Z, hop[2], hop[3]); return x0, y0, x1, y1

def loi(h):
    x0, y0, x1, y1 = h; ra = []
    phai = NUT_X if (y1 > NUT_Y[0] and y0 < NUT_Y[1]) else PHAI
    if x1 > phai: ra.append(f'lấn phải {x1 - phai:.0f}px')
    if x0 < TRAI: ra.append(f'lấn trái {TRAI - x0:.0f}px')
    if y0 < TREN: ra.append(f'lấn trên {TREN - y0:.0f}px')
    if y1 > DAY: ra.append(f'vào vùng đáy {y1 - DAY:.0f}px')
    return ra

def sua_moc(F, S, Z, hops, Zmin=1.2):
    """Dời F theo x (giữ S) rồi nếu vẫn không vừa thì giảm Z tới Zmin. Trả (F', Z')."""
    for z in [Z - 0.05 * i for i in range(int((Z - Zmin) / 0.05) + 1)]:
        hs = [hop_man(F, S, z, h) for h in hops]
        xa, xb = min(h[0] for h in hs), max(h[2] for h in hs)
        phai = NUT_X if any(h[3] > NUT_Y[0] and h[1] < NUT_Y[1] for h in hs) else PHAI
        if xb - xa <= phai - TRAI:
            d = 0.0
            if xb > phai: d = xb - phai
            if xa - d < TRAI: d = xa - TRAI
            return (F[0] + d / z, F[1]), round(z, 2)
    return None

def ty_le_cao(Z, cao_canh):
    return cao_canh * Z / H

if __name__ == '__main__':
    # Thử trên Tập 8 bản 30 s (số đọc từ engine/ep08_noel.py nhánh claude/project-thread-0zk4s7):
    NX, NY, GY = 575, 1245, 1480
    vo = (NX - 70, NY + 20, NX + 130, NY + 262 * 1.45)        # vớ khi giãn tối đa (keo 1 → ×1,45)
    gao_cao = 110 * 2.0                                         # gao2 s=110; giả định cao hình ≈ 2,0·s kể cả nón
    gao = lambda x: (x - 75, GY - 140, x + 75, GY + 80)
    moc = [(5.4, (330, 1420), (540, 1150), 1.95), (6.3, (330, 1420), (540, 1150), 1.95), (6.75, (420, 1380), (540, 1150), 1.5)]
    for t, F, S, Z in moc:
        h = hop_man(F, S, Z, vo)
        print(f'cảnh gag t={t} (tuyệt đối {9 + t:.1f}s) Z={Z}: vớ trên màn x {h[0]:.0f}–{h[2]:.0f} →', loi(h) or 'ĐẠT',
              f'| Hạt Gạo cao {ty_le_cao(Z, gao_cao):.0%} khung')
        s = sua_moc(F, S, Z, [vo, gao(250)])
        print('   đề xuất mốc:', s, '→ Hạt Gạo cao', f'{ty_le_cao(s[1], gao_cao):.0%}' if s else '-')
    print('s cần để Hạt Gạo ≥ 25% khung ở Z=1,45:', round(0.25 * H / 1.45 / 2.0), '(Hướng dẫn dòng 5 mục B: s ≈ 205)')
