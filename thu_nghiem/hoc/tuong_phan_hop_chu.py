# [Kiểm duyệt – 2] Đo tương phản chữ theo HỘP CHỮ KHAI BÁO (không dò chữ): file tập ghi (giây, x0,y0,x1,y1, 'chữ'),
# đo trong hộp: nét chữ = điểm giống màu chữ khai báo; viền = vành 4 px quanh nét; nền = trung vị vành 6–14 px ngoài hộp.
# Đạt khi chữ–viền ≥ 4,5 và quầng viền liền ≥ 60% (WCAG G18: viền/quầng quanh chữ), hoặc chữ–nền ≥ 4,5.
import numpy as np, cv2, sys, json
def L(bgr):  # độ chói tương đối WCAG
    c = bgr[..., ::-1].astype(np.float64) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
def ti_le_mang(a, b): return (np.maximum(a, b) + 0.05) / (np.minimum(a, b) + 0.05)
def ti_le(a, b): a, b = max(a, b), min(a, b); return (a + 0.05) / (b + 0.05)
def do(khung, hop, mau_chu, vanh=(6, 14)):
    x0, y0, x1, y1 = hop; h, w = khung.shape[:2]
    lum = L(khung)
    m = np.zeros((h, w), bool); a, b = vanh
    m[max(0, y0-b):min(h, y1+b), max(0, x0-b):min(w, x1+b)] = True
    m[max(0, y0-a):min(h, y1+a), max(0, x0-a):min(w, x1+a)] = False
    l_nen = float(np.median(lum[m]))
    o = lum[y0:y1, x0:x1]
    l_khai = float(L(np.array([[mau_chu]], np.uint8))[0, 0])   # màu chữ KHAI BÁO trong file tập
    mat_chu = (ti_le_mang(o, l_khai) < 1.15) & (ti_le_mang(o, l_nen) >= 1.1)   # giống màu khai báo, khác nền
    mat_chu = cv2.erode(mat_chu.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    if mat_chu.sum() < 50: return dict(chu_vien=1.0, vien_nen=1.0, chu_nen=round(ti_le(l_khai, l_nen), 2), quang_vien=0.0, dat=False, ghi_chu='chữ lẫn vào nền')
    l_chu = float(np.median(o[mat_chu]))
    vanh_chu = cv2.dilate(mat_chu.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & ~mat_chu
    v = o[vanh_chu]; l_vien = float(np.percentile(v, 10) if l_chu > l_nen else np.percentile(v, 90))
    phu = float(np.mean([ti_le(l_chu, x) >= 3 for x in v]))  # tỉ lệ quầng viền liền quanh chữ
    r1, r2, r3 = ti_le(l_chu, l_vien), ti_le(l_vien, l_nen), ti_le(l_chu, l_nen)
    dat = (r1 >= 4.5 and phu >= 0.6) or r3 >= 4.5
    return dict(chu_vien=round(r1, 2), vien_nen=round(r2, 2), chu_nen=round(r3, 2), quang_vien=round(phu, 2), dat=bool(dat))
if __name__ == '__main__':
    W, H = 1080, 1920; ket = {}
    def nen(mau_tren, mau_duoi):
        g = np.linspace(0, 1, H)[:, None, None]; return (np.array(mau_tren) * (1-g) + np.array(mau_duoi) * g).astype(np.uint8) * np.ones((1, W, 1), np.uint8)
    def chu(img, s, mau, vien, x=200, y=600):
        f = cv2.FONT_HERSHEY_DUPLEX; (tw, th), _ = cv2.getTextSize(s, f, 4, 10)
        m = np.zeros(img.shape[:2], np.uint8); cv2.putText(m, s, (x, y), f, 4, 255, 10, cv2.LINE_AA)
        if vien: img[cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 128] = vien  # viền 7 px (putText chặn độ dày nét)
        a = (m / 255.0)[..., None]; img[:] = (img * (1 - a) + np.array(mau) * a).astype(np.uint8)
        return (x-14, y-th-14, x+tw+14, y+18)
    NAU = (16, 52, 107)  # #6b3410 dạng BGR
    ca = {'trang_vien_nau_tren_troi_toi': (nen((90, 60, 40), (60, 40, 30)), (255, 255, 255), NAU),
          'trang_vien_nau_tren_troi_vang': (nen((150, 235, 255), (120, 220, 250)), (255, 255, 255), NAU),
          'vang_khong_vien_tren_troi_vang': (nen((150, 235, 255), (120, 220, 250)), (60, 215, 255), None),
          'trang_vien_vang_tren_troi_vang': (nen((150, 235, 255), (120, 220, 250)), (255, 255, 255), (80, 200, 240))}
    for ten, (img, mau, vien) in ca.items():
        img = img.copy(); hop = chu(img, 'HA?!', mau, vien); ket[ten] = do(img, hop, mau)
    print(json.dumps(ket, ensure_ascii=False, indent=1))
